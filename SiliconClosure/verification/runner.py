# SPDX-License-Identifier: MIT
"""
SiliconClosure/verification/runner.py — Real integrated open-source verification
executor (NEVER fabricates PASS results; strictly distinguishes PASS, FAIL,
NOT RUN, UNAVAILABLE, and UNSUPPORTED).
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from SiliconClosure.runtime.manager import RuntimeManager


def run_integrated_verification(
    *,
    runtime: RuntimeManager,
    run_dir: Optional[Path],
    rtl_files: List[Path],
    top_module: str,
    platform: str = "sky130hd",
    metrics: Optional[Dict[str, Any]] = None,
    on_line: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """
    Execute every actually supported open-source verification check on a run:
      - Yosys netlist structural check (if synthesized netlist exists)
      - OpenROAD DRT DRC, antenna, DRV, setup/hold, unconstrained endpoint checks
      - KLayout Python GDSII integrity check (if 6_final.gds exists)
      - Optional kepler-formal / EQY / Icarus Verilog / Magic / Netgen honesty report
    """
    emit = on_line or (lambda _s: None)
    results: List[Dict[str, Any]] = []
    m = metrics or {}
    t = m.get("timing") or {}
    r = m.get("routing") or {}
    a = m.get("antenna") or {}
    s = m.get("synthesis") or {}
    stage = str(m.get("stage") or "finish")
    out_dir = (run_dir / "outputs") if (run_dir and (run_dir / "outputs").is_dir()) else run_dir

    def _add(name: str, status: str, detail: str) -> None:
        results.append({"check": name, "status": status, "detail": detail})
        emit(f"[VERIFY] {name:34s} -> {status} ({detail})")

    # 1. From real parsed reports
    if s.get("check_problems") is not None:
        _add("Yosys Structural Check", "PASS" if s["check_problems"] == 0 else "FAIL", f"{s['check_problems']} problem(s)")
    else:
        _add("Yosys Structural Check", "NOT RUN", "No synth_check.txt in run")

    for label, val, ok_cond in [
        ("Setup Timing (WNS>=0, TNS=0)", t.get("wns_setup_ns"), lambda v: v >= 0 and (t.get("tns_setup_ns") is None or t["tns_setup_ns"] >= 0)),
        ("Hold Timing (WNS>=0, TNS=0)", t.get("wns_hold_ns"), lambda v: v >= 0 and (t.get("tns_hold_ns") is None or t["tns_hold_ns"] >= 0)),
        ("Unconstrained Endpoints", t.get("unconstrained_endpoint_count"), lambda v: v == 0),
        ("Electrical DRV (slew/cap/fanout)", t.get("drv_violator_lines"), lambda v: v == 0),
        ("OpenROAD DRT DRC", r.get("drt_violations"), lambda v: v == 0),
        ("Antenna Check", a.get("final_antenna_violations"), lambda v: v == 0),
    ]:
        if val is None:
            _add(label, "NOT RUN" if stage != "finish" else "UNAVAILABLE", f"Not generated at stage '{stage}'")
        else:
            _add(label, "PASS" if ok_cond(val) else "FAIL", f"value={val}")

    # 2. Live Docker-based checks (GDSII integrity + Yosys equivalence check when available)
    health = runtime.probe(deep=True)
    gds_file = (out_dir / "6_final.gds") if out_dir else None
    syn_netlist = (out_dir / "1_2_yosys.v") if out_dir else None

    if health.available and health.backend == "docker":
        if gds_file and gds_file.is_file():
            chk_py = (
                "import os, klayout.db as db; p=os.environ['GDS_IN']; "
                "assert os.path.isfile(p) and os.path.getsize(p) > 0, f'missing_or_empty:{p}'; "
                "ly=db.Layout(); ly.read(p); t=ly.top_cell(); b=t.dbbox(); "
                "print(f'top={t.name} bbox={b.left:.2f},{b.bottom:.2f},{b.right:.2f},{b.top:.2f} cells={ly.cells()} layers={len(ly.layer_indexes())}')"
            )
            rc, out = runtime.run_container_bash(
                f"python3 -c {json.dumps(chk_py)}",
                mounts={gds_file.parent: "/chk"},
                env={"GDS_IN": f"/chk/{gds_file.name}"},
                image=health.docker_image,
                timeout_s=60,
            )
            _add("KLayout GDSII Integrity", "PASS" if rc == 0 else "FAIL", out.splitlines()[-1] if out else f"rc={rc}")
        else:
            _add("KLayout GDSII Integrity", "NOT RUN", "No 6_final.gds present in run outputs")

        # Real Yosys RTL vs Synthesized Netlist equivalence (uses behavioral models when bundled!)
        if rtl_files and syn_netlist and syn_netlist.is_file() and (s.get("cell_count") or 0) <= 500:
            rtl_src = rtl_files[0]
            if rtl_src.is_file():
                mounts = {rtl_src.parent: "/rtl", syn_netlist.parent: "/syn"}
                syn_in = f"/rtl/{syn_netlist.name}" if syn_netlist.parent.resolve() == rtl_src.parent.resolve() else f"/syn/{syn_netlist.name}"
                if getattr(health, "sky130_verilog_models_available", False) and platform.startswith("sky130"):
                    eq_cmd = (
                        f"yosys -q -p \"read_verilog /rtl/{rtl_src.name}; prep -top {top_module}; design -stash gold; "
                        f"read_verilog -sv /opt/pdk_models/primitives.v /opt/pdk_models/sky130_fd_sc_hd.v {syn_in}; "
                        f"prep -top {top_module}; design -stash gate; "
                        f"design -copy-from gold -as gold {top_module}; design -copy-from gate -as gate {top_module}; "
                        f"equiv_make gold gate equiv; equiv_simple -seq 2; equiv_status -assert\""
                    )
                    rc, out = runtime.run_container_bash(eq_cmd, mounts=mounts, image=health.docker_image, timeout_s=120)
                    if rc == 0:
                        _add("Yosys RTL↔Synth Equivalence", "PASS", "equiv_status -assert passed (sky130 behavioral models, seq=2)")
                    else:
                        tail = (out.splitlines()[-1] if out else f"rc={rc}")[:180]
                        _add("Yosys RTL↔Synth Equivalence", "FAIL", f"Equivalence failed: {tail}")
                else:
                    _add("Yosys RTL↔Synth Equivalence", "UNAVAILABLE", "Requires sky130 behavioral Verilog cell models (/opt/pdk_models/)")
        elif (s.get("cell_count") or 0) > 500:
            _add("Yosys RTL↔Synth Equivalence", "UNSUPPORTED", "Skipped on >500-cell design for 8 GB RAM safety")
        else:
            _add("Yosys RTL↔Synth Equivalence", "NOT RUN", "Missing RTL or synthesized netlist")
    else:
        _add("KLayout GDSII Integrity", "UNAVAILABLE", "Docker runtime offline")
        _add("Yosys RTL↔Synth Equivalence", "UNAVAILABLE", "Docker runtime offline")

    # 3. Optional external tools (honestly reported!)
    _add(
        "Icarus Verilog Simulation",
        "NOT RUN" if (shutil.which("iverilog") or health.iverilog_available) else "UNAVAILABLE",
        "iverilog ready (supply a *_tb.v testbench to simulate)" if (shutil.which("iverilog") or health.iverilog_available) else "Install iverilog (winget/apt) to execute RTL testbenches",
    )
    _add(
        "Magic Physical DRC",
        "NOT RUN" if health.magic_available else "UNAVAILABLE",
        "magic ready (requires sky130A.tech PDK rule deck)" if health.magic_available else "magic binary not bundled in local runtime",
    )
    _add(
        "Netgen / KLayout LVS",
        "NOT RUN" if health.netgen_available else "UNAVAILABLE",
        "VLSI netgen-lvs detected" if health.netgen_available else "VLSI netgen-lvs (not Ubuntu meshgen) not bundled in local runtime",
    )
    _add(
        "Commercial Foundry Signoff",
        "UNSUPPORTED",
        "Open-source pre-silicon flow (not foundry-certified Calibre/PrimeTime/Tempus)",
    )

    failed_checks = [r["check"] for r in results if r["status"] == "FAIL"]
    passed_checks = [r["check"] for r in results if r["status"] == "PASS"]
    return {
        "top_module": top_module,
        "platform": platform,
        "stage": stage,
        "overall_passed": (len(failed_checks) == 0 and len(passed_checks) > 0),
        "pass_count": len(passed_checks),
        "fail_count": len(failed_checks),
        "checks": results,
    }


def run_iverilog_simulation(
    runtime: RuntimeManager,
    rtl_files: List[Path],
    tb_file: Path,
    work_dir: Path,
    *,
    vcd_name: str = "sim.vcd",
    timeout_s: int = 60,
) -> Dict[str, Any]:
    """
    Compile and execute a real Verilog testbench using Icarus Verilog (`iverilog`/`vvp`).
    Never trusts exit code 0 alone — parses actual simulation output for PASS/FAIL/ERROR/$fatal.
    """
    if not tb_file.is_file():
        return {"status": "ERROR", "detail": f"Testbench not found: {tb_file}", "log": "", "vcd": None}
    for f in rtl_files:
        if not f.is_file():
            return {"status": "ERROR", "detail": f"RTL file not found: {f}", "log": "", "vcd": None}
    work_dir.mkdir(parents=True, exist_ok=True)
    # Copy sources into work_dir so a single bind mount suffices (zero duplicate-mount issues!)
    sim_inputs: List[str] = []
    for f in list(rtl_files) + [tb_file]:
        dst = work_dir / f.name
        if dst.resolve() != f.resolve():
            dst.write_bytes(f.read_bytes())
        sim_inputs.append(f"/sim/{f.name}")

    health = runtime.probe(deep=True)
    if not (health.available and health.backend == "docker" and health.iverilog_available):
        return {"status": "UNAVAILABLE", "detail": "iverilog not available in local runtime", "log": "", "vcd": None}

    sim_cmd = (
        f"iverilog -g2012 -o /sim/sim.vvp {' '.join(sim_inputs)} && "
        f"cd /sim && vvp /sim/sim.vvp"
    )
    rc, out = runtime.run_container_bash(
        sim_cmd,
        mounts={work_dir: "/sim"},
        image=health.docker_image,
        timeout_s=timeout_s,
    )
    vcd_path = work_dir / vcd_name
    low = out.lower()
    has_fail = (
        rc != 0
        or "fail" in low
        or "mismatch" in low
        or "error:" in low
        or "$fatal" in low
    )
    has_pass = ("pass" in low) and not has_fail
    status = "FAIL" if has_fail else ("PASS" if has_pass else "ERROR")
    tail = (out.splitlines()[-1] if out.splitlines() else f"rc={rc}")[:240]
    return {
        "status": status,
        "exit_code": rc,
        "detail": tail,
        "log": out,
        "vcd": str(vcd_path) if vcd_path.is_file() else None,
    }


def render_gds_preview_png(
    runtime: RuntimeManager,
    gds_path: Path,
    out_png: Path,
    width: int = 1200,
    height: int = 1200,
    platform: str = "sky130hd",
) -> tuple[bool, str]:
    """
    Render an authentic GDSII PNG preview using KLayout Python inside Docker.
    Fixes the v5.0 Docker Desktop duplicate bind-mount bug (errno=2 when
    out_png.parent == gds_path.parent) by mounting identical dirs ONCE and
    passing paths safely via environment variables (supports spaces/Unicode).
    """
    if not gds_path.is_file():
        return False, f"GDSII file not found on host: {gds_path}"
    if gds_path.stat().st_size == 0:
        return False, f"GDSII file is empty (0 bytes): {gds_path}"
    health = runtime.probe(deep=True)
    if not health.available or health.backend != "docker" or not health.klayout_py_available:
        return False, "KLayout Python backend unavailable (Docker runtime offline)."

    out_png.parent.mkdir(parents=True, exist_ok=True)
    same_dir = gds_path.resolve().parent == out_png.resolve().parent
    mounts: Dict[Path, str] = {gds_path.resolve().parent: "/gds"}
    c_out = f"/gds/{out_png.name}" if same_dir else f"/out/{out_png.name}"
    if not same_dir:
        mounts[out_png.resolve().parent] = "/out"

    lyp_candidate = f"/OpenROAD-flow-scripts/flow/platforms/{platform}/{platform}.lyp"
    py_script = (
        "import os, sys, klayout.lay as lay; "
        "g=os.environ['GDS_IN']; o=os.environ['PNG_OUT']; "
        "w=int(os.environ['IMG_W']); h=int(os.environ['IMG_H']); lyp=os.environ['LYP_FILE']; "
        "assert os.path.isfile(g) and os.path.getsize(g)>0, f'Container cannot read {g} (ls={os.listdir(os.path.dirname(g))})'; "
        "lv=lay.LayoutView(); lv.load_layout(g, 0); "
        "(lv.load_layer_props(lyp) if os.path.isfile(lyp) else None); "
        "lv.set_config('background-color', '#0d1117'); lv.set_config('grid-visible', 'false'); "
        "lv.max_hier(); lv.zoom_fit(); lv.save_image(o, w, h); "
        "assert os.path.isfile(o) and os.path.getsize(o)>100, f'Rendered PNG missing or empty: {o}'; "
        "print(f'SAVED:{o}:{os.path.getsize(o)}')"
    )
    rc, out = runtime.run_container_bash(
        f"python3 -c {json.dumps(py_script)}",
        mounts=mounts,
        env={
            "GDS_IN": f"/gds/{gds_path.name}",
            "PNG_OUT": c_out,
            "IMG_W": str(int(width)),
            "IMG_H": str(int(height)),
            "LYP_FILE": lyp_candidate,
        },
        image=health.docker_image,
        timeout_s=90,
    )
    if rc == 0 and out_png.is_file() and out_png.stat().st_size > 100:
        return True, str(out_png)
    return False, (out[-360:] if out else f"KLayout render exited rc={rc}")
