# SPDX-License-Identifier: MIT
"""
SiliconClosure/runtime/manager.py — Automatic local EDA runtime manager.

Evaluates available backends in strict priority order:
  1. Native Windows EDA binaries (if installed on PATH)
  2. Managed WSL2 Linux runtime (if WSL2 + distro with EDA tools exists)
  3. Docker Desktop backend (preferred local image: siliconclosure-studio:1.1.0,
     fallback: openroad/orfs)

Also reports real host CPU/RAM/disk capacity, selects safe hardware profiles
(8/16/32/64+ GB), runs health checks, executes commands with live streaming
log callbacks and cancellation, and never fakes availability.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import threading
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

try:
    import psutil  # type: ignore
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


ORFS_PATH_PREFIX = (
    "/OpenROAD-flow-scripts/tools/install/OpenROAD/bin:"
    "/OpenROAD-flow-scripts/tools/install/yosys/bin:"
    "/opt/orfs-python/bin"
)
PREFERRED_IMAGES = [
    "siliconclosure-studio:2.1.0",
    "siliconclosure-studio:2.0.0",
    "siliconclosure-studio:1.1.0",
    "siliconclosure-studio:latest",
]


@dataclass
class SystemResources:
    os_name: str
    cpu_count: int
    ram_total_gb: float
    ram_avail_gb: float
    disk_free_gb: float
    profile_name: str
    recommended_threads: int
    max_recommended_design: str
    warnings: List[str] = field(default_factory=list)


@dataclass
class RuntimeHealth:
    backend: str  # "native", "wsl2", "docker", "none"
    available: bool
    docker_image: Optional[str] = None
    wsl_distro: Optional[str] = None
    openroad_version: str = "unavailable"
    yosys_version: str = "unavailable"
    klayout_py_available: bool = False
    kepler_formal_available: bool = False
    iverilog_available: bool = False
    verilator_available: bool = False
    gtkwave_available: bool = False
    magic_available: bool = False
    netgen_available: bool = False
    sky130_verilog_models_available: bool = False
    platforms: List[str] = field(default_factory=list)
    docker_mem_gb: Optional[float] = None
    diagnostics: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


def detect_system_resources(target_path: Optional[Path] = None) -> SystemResources:
    cpus = os.cpu_count() or 2
    ram_total = 0.0
    ram_avail = 0.0
    if HAS_PSUTIL:
        vm = psutil.virtual_memory()
        ram_total = vm.total / (1024 ** 3)
        ram_avail = vm.available / (1024 ** 3)
    elif os.name == "nt":
        import ctypes

        class _MS(ctypes.Structure):
            _fields_ = [
                ("l", ctypes.c_ulong), ("m", ctypes.c_ulong),
                ("t", ctypes.c_ulonglong), ("a", ctypes.c_ulonglong),
                ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong),
                ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong),
                ("ae", ctypes.c_ulonglong),
            ]

        ms = _MS()
        ms.l = ctypes.sizeof(_MS)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms)):
            ram_total = ms.t / (1024 ** 3)
            ram_avail = ms.a / (1024 ** 3)

    du = shutil.disk_usage(str(target_path or Path.cwd()))
    disk_free = du.free / (1024 ** 3)
    warnings: List[str] = []

    if ram_total < 12.0:
        profile = "8 GB RAM (Basic / Intermediate)"
        threads = max(1, min(2, cpus // 2))
        max_des = "Level 1–2 (< ~15k cells; e.g. alu8, fir4, gcd, spi, simd_mac)"
        warnings.append(f"Host RAM is {ram_total:.1f} GB; large SoC designs (Ibex/CVA6/BlackParrot) exceed safe memory limits.")
    elif ram_total < 24.0:
        profile = "16 GB RAM (Intermediate / Small RISC-V)"
        threads = max(2, min(4, cpus // 2))
        max_des = "Level 1–3 (< ~50k cells; e.g. picorv32, aes, simd_mac)"
    elif ram_total < 48.0:
        profile = "32 GB RAM (Advanced)"
        threads = max(4, min(8, cpus - 1))
        max_des = "Level 1–3 (e.g. ibex, jpeg, riscv32i)"
    else:
        profile = "64 GB+ RAM (Large Designs)"
        threads = max(4, cpus - 2)
        max_des = "Level 1–4 (macro-based / multi-module subsystems)"

    if ram_avail > 0 and ram_avail < 1.5:
        warnings.append(f"Available RAM is low ({ram_avail:.2f} GB); close heavy applications before running ORFS.")
    if disk_free < 5.0:
        warnings.append(f"Free disk space is low ({disk_free:.1f} GB); EDA builds need >= 5 GB free.")

    return SystemResources(
        os_name=f"{platform.system()} {platform.release()}",
        cpu_count=cpus,
        ram_total_gb=round(ram_total, 2),
        ram_avail_gb=round(ram_avail, 2),
        disk_free_gb=round(disk_free, 2),
        profile_name=profile,
        recommended_threads=threads,
        max_recommended_design=max_des,
        warnings=warnings,
    )


def estimate_design_requirements(cell_count_estimate: int) -> Dict[str, object]:
    """Conservative heuristic RAM/disk/time estimate before starting an EDA run."""
    if cell_count_estimate <= 2000:
        return {"ram_gb": 1.0, "disk_gb": 0.3, "est_minutes": 1.5, "tier": "small"}
    if cell_count_estimate <= 15000:
        return {"ram_gb": 2.0, "disk_gb": 0.8, "est_minutes": 5.0, "tier": "medium"}
    if cell_count_estimate <= 60000:
        return {"ram_gb": 6.0, "disk_gb": 2.5, "est_minutes": 20.0, "tier": "large"}
    return {"ram_gb": 16.0, "disk_gb": 8.0, "est_minutes": 60.0, "tier": "very_large"}


class RuntimeManager:
    """Detects and manages Native, WSL2, or Docker local EDA execution."""

    def __init__(self, preferred_image: Optional[str] = None) -> None:
        self.preferred_image = preferred_image
        self._last_health: Optional[RuntimeHealth] = None
        self._active_proc: Optional[subprocess.Popen] = None
        self._lock = threading.Lock()

    def _run_quick(self, cmd: List[str], timeout: int = 15) -> Tuple[int, str]:
        try:
            res = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                timeout=timeout,
            )
            return res.returncode, res.stdout.strip()
        except FileNotFoundError:
            return 127, "command_not_found"
        except subprocess.TimeoutExpired:
            return 124, "timeout"
        except Exception as exc:
            return 1, str(exc)

    def _check_native(self) -> Optional[RuntimeHealth]:
        or_bin = shutil.which("openroad")
        yo_bin = shutil.which("yosys")
        if not or_bin or not yo_bin:
            return None
        _, or_ver = self._run_quick([or_bin, "-version"])
        _, yo_ver = self._run_quick([yo_bin, "-V"])
        return RuntimeHealth(
            backend="native",
            available=True,
            openroad_version=or_ver.splitlines()[0] if or_ver else "detected",
            yosys_version=yo_ver.splitlines()[0] if yo_ver else "detected",
            iverilog_available=shutil.which("iverilog") is not None,
            magic_available=shutil.which("magic") is not None,
            netgen_available=shutil.which("netgen") is not None,
            diagnostics=[f"Using native OpenROAD ({or_bin}) and Yosys ({yo_bin})."],
        )

    def _check_wsl2(self) -> Optional[RuntimeHealth]:
        wsl = shutil.which("wsl")
        if not wsl:
            return None
        rc, out = self._run_quick([wsl, "--list", "--quiet"], timeout=8)
        if rc != 0 or not out or "not installed" in out.lower():
            return None
        distros = [ln.replace("\x00", "").strip() for ln in out.splitlines() if ln.replace("\x00", "").strip()]
        if not distros:
            return None
        distro = distros[0]
        rc2, check_out = self._run_quick(
            [wsl, "-d", distro, "--", "bash", "-c", "command -v openroad && command -v yosys"],
            timeout=10,
        )
        if rc2 != 0:
            return None
        return RuntimeHealth(
            backend="wsl2",
            available=True,
            wsl_distro=distro,
            diagnostics=[f"Detected WSL2 distro '{distro}' with OpenROAD and Yosys."],
        )

    def _check_docker(self) -> Optional[RuntimeHealth]:
        docker = shutil.which("docker")
        if not docker:
            return None
        rc, info = self._run_quick([docker, "info", "--format", "{{.ServerVersion}}|{{.MemTotal}}"], timeout=12)
        if rc != 0:
            return RuntimeHealth(
                backend="none",
                available=False,
                diagnostics=[
                    f"Docker CLI found ({docker}) but daemon is not reachable.",
                    f"Start Docker Desktop or inspect WSL2 setup. Detail: {info[:180]}",
                ],
            )
        docker_mem_gb = None
        if "|" in info:
            try:
                docker_mem_gb = round(int(info.split("|")[1].strip()) / (1024 ** 3), 2)
            except ValueError:
                pass

        rc_img, imgs_raw = self._run_quick([docker, "images", "--format", "{{.Repository}}:{{.Tag}}"], timeout=10)
        if rc_img != 0:
            return None
        imgs = [ln.strip() for ln in imgs_raw.splitlines() if ln.strip()]
        candidates = ([self.preferred_image] if self.preferred_image else []) + PREFERRED_IMAGES
        chosen = next((c for c in candidates if c and c in imgs), None)
        if not chosen:
            chosen = next((i for i in imgs if "openroad" in i.lower() and "<none>" not in i), None)
        if not chosen:
            return RuntimeHealth(
                backend="none",
                available=False,
                docker_mem_gb=docker_mem_gb,
                diagnostics=[
                    "Docker daemon is running, but no SiliconClosure/ORFS image was found locally.",
                    f"Available images: {', '.join(imgs[:8]) or 'none'}",
                ],
            )

        probe_cmd = (
            f"export PATH={ORFS_PATH_PREFIX}:$PATH; "
            "echo OR_VER=$(openroad -version 2>/dev/null | head -n 1); "
            "echo YO_VER=$(yosys -V 2>/dev/null | head -n 1); "
            "echo KL_PY=$(python3 -c 'import klayout.db; print(1)' 2>/dev/null || echo 0); "
            "echo KEPLER=$(test -d /OpenROAD-flow-scripts/tools/install/kepler-formal && echo 1 || echo 0); "
            "echo IV=$(command -v iverilog >/dev/null 2>&1 && echo 1 || echo 0); "
            "echo VERI=$(command -v verilator >/dev/null 2>&1 && echo 1 || echo 0); "
            "echo GTK=$(command -v gtkwave >/dev/null 2>&1 && echo 1 || echo 0); "
            "echo MAGIC=$(command -v magic >/dev/null 2>&1 && echo 1 || echo 0); "
            "echo MAGIC_TECH=$(test -s /opt/pdk_decks/sky130A.tech && echo 1 || echo 0); "
            "echo NETGEN=$( (command -v netgen >/dev/null 2>&1 && netgen -batch quit 2>&1 | grep -qiE 'netgen 1\\.|LVS') && echo 1 || echo 0 ); "
            "echo NETGEN_SETUP=$(test -s /opt/pdk_decks/sky130A_setup.tcl && echo 1 || echo 0); "
            "echo SKY130V=$( (test -f /opt/pdk_models/sky130_fd_sc_hd.v && test -f /opt/pdk_models/primitives.v) && echo 1 || echo 0 ); "
            "echo PLATS=$(ls /OpenROAD-flow-scripts/flow/platforms/ 2>/dev/null | tr '\\n' ',')"
        )
        rc_p, probe_out = self._run_quick(
            [docker, "run", "--rm", "--entrypoint", "bash", chosen, "-c", probe_cmd],
            timeout=25,
        )
        kv: Dict[str, str] = {}
        if rc_p == 0:
            for ln in probe_out.splitlines():
                if "=" in ln:
                    k, v = ln.split("=", 1)
                    kv[k.strip()] = v.strip()

        plats = [
            p for p in kv.get("PLATS", "").split(",")
            if p and p not in ("common", "sky130io", "sky130ram")
        ]
        diags = [f"Docker runtime ready using image '{chosen}' (Docker VM RAM: {docker_mem_gb or 'unknown'} GB)."]
        if docker_mem_gb is not None and docker_mem_gb < 2.5:
            diags.append(
                f"Docker VM memory is {docker_mem_gb:.2f} GB — recommended for Level 1–2 designs; "
                "increase Docker Desktop memory to >= 6 GB for larger RISC-V designs."
            )
        if kv.get("IV") != "1":
            diags.append("Icarus Verilog (iverilog) is not bundled in this container image.")
        if kv.get("MAGIC") != "1" or kv.get("NETGEN") != "1":
            diags.append("Magic/Netgen LVS binaries are not bundled in this container image.")

        return RuntimeHealth(
            backend="docker",
            available=True,
            docker_image=chosen,
            openroad_version=kv.get("OR_VER") or "unavailable",
            yosys_version=kv.get("YO_VER") or "unavailable",
            klayout_py_available=kv.get("KL_PY") == "1",
            kepler_formal_available=kv.get("KEPLER") == "1",
            iverilog_available=kv.get("IV") == "1",
            verilator_available=kv.get("VERI") == "1",
            gtkwave_available=kv.get("GTK") == "1",
            magic_available=kv.get("MAGIC") == "1",
            netgen_available=kv.get("NETGEN") == "1",
            sky130_verilog_models_available=kv.get("SKY130V") == "1",
            platforms=plats,
            docker_mem_gb=docker_mem_gb,
            diagnostics=diags,
        )

    def probe(self, *, deep: bool = True) -> RuntimeHealth:
        """Detect best available local EDA backend honestly."""
        native = self._check_native()
        if native and native.available:
            self._last_health = native
            return native

        wsl = self._check_wsl2()
        if wsl and wsl.available:
            self._last_health = wsl
            return wsl

        if deep:
            dock = self._check_docker()
            if dock:
                self._last_health = dock
                return dock

        res = RuntimeHealth(
            backend="none",
            available=False,
            diagnostics=[
                "No local EDA runtime detected (checked Native PATH, WSL2, and Docker).",
                "Offline project browsing, STA report analysis, charts, and layout viewing remain available.",
            ],
        )
        self._last_health = res
        return res

    @property
    def last_health(self) -> Optional[RuntimeHealth]:
        return self._last_health

    def cancel_active(self) -> bool:
        """Cancel currently running EDA subprocess if any."""
        with self._lock:
            proc = self._active_proc
        if proc is None or proc.poll() is not None:
            return False
        try:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            return True
        except Exception:
            return False

    def run_container_bash(
        self,
        bash_script: str,
        *,
        mounts: Dict[Path, str],
        image: Optional[str] = None,
        on_line: Optional[Callable[[str], None]] = None,
        env: Optional[Dict[str, str]] = None,
        timeout_s: int = 1800,
    ) -> Tuple[int, str]:
        """
        Execute a bash script inside the Docker ORFS runtime with live log streaming,
        safe path mounting (handles spaces & Windows paths), and cancellation support.
        """
        docker = shutil.which("docker")
        if not docker:
            return 127, "Docker CLI not found on PATH."
        img = image or (self._last_health.docker_image if self._last_health else None) or PREFERRED_IMAGES[0]

        cmd: List[str] = [docker, "run", "--rm", "--entrypoint", "bash"]
        # Deduplicate identical resolved host directories so Docker Desktop on
        # Windows/WSL2 never shadows or invalidates the first bind mount (errno=2 fix!).
        seen_mounts: Dict[Path, str] = {}
        mount_remap: Dict[str, str] = {}
        for host_path, container_path in mounts.items():
            resolved = host_path.resolve()
            if resolved in seen_mounts:
                mount_remap[container_path] = seen_mounts[resolved]
                continue
            resolved.mkdir(parents=True, exist_ok=True)
            seen_mounts[resolved] = container_path
            cmd.extend(["-v", f"{str(resolved)}:{container_path}"])
        if env:
            for k, v in env.items():
                cmd.extend(["-e", f"{k}={v}"])
        # Remap any deduplicated container path references inside bash_script if used
        for old_c, new_c in mount_remap.items():
            bash_script = bash_script.replace(old_c, new_c)
        full_script = f"set -euo pipefail; export PATH={ORFS_PATH_PREFIX}:$PATH; {bash_script}"
        cmd.extend([img, "-c", full_script])

        lines: List[str] = []
        t0 = time.time()
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        with self._lock:
            self._active_proc = proc

        try:
            assert proc.stdout is not None
            for line in proc.stdout:
                ln = line.rstrip("\r\n")
                lines.append(ln)
                if on_line:
                    on_line(ln)
                if time.time() - t0 > timeout_s:
                    proc.kill()
                    lines.append(f"[runtime] ERROR: timed out after {timeout_s}s")
                    return 124, "\n".join(lines)
            rc = proc.wait()
            if rc == 137:
                lines.append("[runtime] ERROR: Container killed by OOM (exit 137). Reduce design size or increase Docker VM memory.")
            return rc, "\n".join(lines)
        finally:
            with self._lock:
                self._active_proc = None
