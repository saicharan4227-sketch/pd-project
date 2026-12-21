# SPDX-License-Identifier: MIT
"""
SiliconClosure/settings/manager.py — Persistent validated workstation settings.

Optimized defaults for ASUS VivoBook (Intel Core i3-1215U, 8 GB RAM, Windows,
Docker-based ORFS runtime): 2 CPU threads, sequential heavy jobs, 2 GB Docker
memory warning threshold.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from SiliconClosure.database.store import default_workspace_root


def default_settings_path() -> Path:
    return default_workspace_root() / "settings.json"


@dataclass
class StudioSettings:
    # UI & Display
    theme: str = "dark"  # "dark" | "light"
    font_size_pt: int = 9
    display_scaling_pct: int = 100
    operating_mode: str = "beginner"  # "beginner" | "advanced"

    # Compute & Docker (8 GB RAM laptop-friendly defaults)
    preferred_backend: str = "auto"  # "auto" | "native" | "wsl2" | "docker"
    cpu_threads: int = 2
    memory_limit_gb: float = 2.0
    sequential_jobs: bool = True
    docker_image: str = "siliconclosure-studio:2.1.0"
    openroad_path: str = ""
    yosys_path: str = ""
    klayout_path: str = ""
    iverilog_path: str = ""
    magic_path: str = ""
    netgen_path: str = ""
    gtkwave_path: str = ""

    # PDK & Implementation Defaults
    default_pdk: str = "sky130hd"
    default_clock_period_ns: float = 10.0
    default_clock_uncertainty_ns: float = 0.10
    default_core_utilization: int = 45
    default_place_density: float = 0.65
    routing_min_layer: str = "met1"
    routing_max_layer: str = "met5"

    # Optimization & Verification
    opt_objective: str = "balanced_ppa"
    opt_max_iterations: int = 4
    max_die_area_growth_pct: float = 2.0
    max_stdcell_area_growth_pct: float = 2.0
    max_power_growth_pct: float = 5.0
    require_spef: bool = True
    require_zero_drc: bool = True
    require_zero_unconstrained: bool = True

    # Storage & Logging
    project_storage_dir: str = field(default_factory=lambda: str(default_workspace_root()))
    report_export_dir: str = field(default_factory=lambda: str(default_workspace_root() / "exports"))
    auto_backup: bool = True
    log_retention_days: int = 30
    recent_projects: List[str] = field(default_factory=list)

    def validate(self) -> List[str]:
        errs: List[str] = []
        if self.theme not in ("dark", "light"):
            errs.append(f"Invalid theme '{self.theme}' (expected dark/light).")
        if not (7 <= self.font_size_pt <= 18):
            errs.append(f"font_size_pt={self.font_size_pt} must be in [7, 18].")
        if not (75 <= self.display_scaling_pct <= 200):
            errs.append(f"display_scaling_pct={self.display_scaling_pct} must be in [75, 200].")
        if self.operating_mode not in ("beginner", "advanced"):
            errs.append(f"Invalid operating_mode '{self.operating_mode}'.")
        if not (1 <= self.cpu_threads <= 32):
            errs.append(f"cpu_threads={self.cpu_threads} must be in [1, 32].")
        if not (0.5 <= self.memory_limit_gb <= 128.0):
            errs.append(f"memory_limit_gb={self.memory_limit_gb} must be in [0.5, 128].")
        if self.default_clock_period_ns <= 0:
            errs.append("default_clock_period_ns must be > 0.")
        if self.default_clock_uncertainty_ns < 0:
            errs.append("default_clock_uncertainty_ns must be >= 0.")
        if not (10 <= self.default_core_utilization <= 85):
            errs.append("default_core_utilization must be in [10, 85].")
        if not (0.20 <= self.default_place_density <= 0.95):
            errs.append("default_place_density must be in [0.20, 0.95].")
        if self.opt_objective not in ("timing", "power", "area", "balanced_ppa", "min_runtime", "min_disturbance"):
            errs.append(f"Invalid opt_objective '{self.opt_objective}'.")
        if not (1 <= self.opt_max_iterations <= 20):
            errs.append("opt_max_iterations must be in [1, 20].")
        if self.preferred_backend not in ("auto", "native", "wsl2", "docker"):
            errs.append(f"Invalid preferred_backend '{self.preferred_backend}'.")
        if self.max_die_area_growth_pct < 0:
            errs.append("max_die_area_growth_pct must be >= 0.")
        if self.max_stdcell_area_growth_pct < 0:
            errs.append("max_stdcell_area_growth_pct must be >= 0.")
        if self.max_power_growth_pct < 0:
            errs.append("max_power_growth_pct must be >= 0.")
        if self.log_retention_days < 1:
            errs.append("log_retention_days must be >= 1.")
        return errs

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_flow_params(self) -> Dict[str, Any]:
        """Return validated backend parameters actually forwarded to ORFS."""
        return {
            "CORE_UTILIZATION": int(self.default_core_utilization),
            "PLACE_DENSITY": float(self.default_place_density),
            "NUM_CORES": int(self.cpu_threads),
            "TNS_END_PERCENT": 100,
            "ABC_AREA": 0,
        }


class SettingsManager:
    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = path or default_settings_path()
        self.settings = self.load()

    def load(self) -> StudioSettings:
        if not self.path.is_file():
            return StudioSettings()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                return StudioSettings()
            valid_keys = set(StudioSettings.__dataclass_fields__.keys())
            filtered = {k: v for k, v in raw.items() if k in valid_keys}
            s = StudioSettings(**filtered)
            if s.validate():
                return StudioSettings()
            # Auto-upgrade legacy pinned default image so new verification tools activate
            if s.docker_image in ("siliconclosure-studio:1.1.0", "siliconclosure-studio:2.0.0"):
                s.docker_image = "siliconclosure-studio:2.1.0"
            return s
        except Exception:
            return StudioSettings()

    def save(self, settings: Optional[StudioSettings] = None) -> List[str]:
        s = settings or self.settings
        errs = s.validate()
        if errs:
            return errs
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(s.to_dict(), indent=2), encoding="utf-8")
        self.settings = s
        return []

    def restore_defaults(self) -> StudioSettings:
        self.settings = StudioSettings()
        self.save(self.settings)
        return self.settings

    def add_recent_project(self, project_id: str, max_items: int = 10) -> None:
        rec = [p for p in self.settings.recent_projects if p != project_id]
        rec.insert(0, project_id)
        self.settings.recent_projects = rec[:max_items]
        self.save(self.settings)
