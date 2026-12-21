# SPDX-License-Identifier: MIT
"""
SiliconClosure/timing/stage_validation.py — Stage-specific metrics validation.

Validates ONLY metrics that genuinely exist at the requested physical design
stage so intermediate stages (`synth`, `floorplan`, `place`, `cts`, `grt`,
`route`) never fail due to downstream post-route fields, while the final stage
(`finish`) preserves full strict verification against `schemas/metrics.schema.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from verify.validate_schema import validate_file, validate_object  # noqa: E402

STAGE_SCHEMA_PATH = REPO_ROOT / "schemas" / "stage_metrics.schema.json"
FINAL_SCHEMA_PATH = REPO_ROOT / "schemas" / "metrics.schema.json"

VALID_STAGES = ("synth", "floorplan", "place", "cts", "grt", "route", "finish")

STAGE_ALIASES: Dict[str, str] = {
    "synth": "synth",
    "synthesis": "synth",
    "floorplan": "floorplan",
    "fp": "floorplan",
    "place": "place",
    "placement": "place",
    "cts": "cts",
    "clock": "cts",
    "grt": "grt",
    "global_route": "grt",
    "globalroute": "grt",
    "route": "route",
    "detailed_route": "route",
    "detailedroute": "route",
    "drt": "route",
    "finish": "finish",
    "full": "finish",
    "gds": "finish",
}

# Required non-null numeric fields per stage (real physical data expected from ORFS)
STAGE_REQUIRED_FIELDS: Dict[str, List[Tuple[str, str, str]]] = {
    # (section, key, constraint: "gt0" | "ge0" | "any_num" | "str")
    "synth": [
        ("synthesis", "cell_count", "gt0"),
        ("synthesis", "chip_area_um2", "gt0"),
    ],
    "floorplan": [
        ("synthesis", "cell_count", "gt0"),
        ("area", "die_area_um2", "gt0"),
        ("area", "core_area_um2", "gt0"),
    ],
    "place": [
        ("synthesis", "cell_count", "gt0"),
        ("area", "die_area_um2", "gt0"),
        ("area", "core_area_um2", "gt0"),
        ("area", "design_area_um2", "gt0"),
    ],
    "cts": [
        ("synthesis", "cell_count", "gt0"),
        ("area", "die_area_um2", "gt0"),
        ("area", "core_area_um2", "gt0"),
        ("area", "design_area_um2", "gt0"),
    ],
    "grt": [
        ("area", "die_area_um2", "gt0"),
        ("area", "core_area_um2", "gt0"),
        ("area", "design_area_um2", "gt0"),
        ("congestion", "total_overflow", "ge0"),
    ],
    "route": [
        ("area", "die_area_um2", "gt0"),
        ("area", "core_area_um2", "gt0"),
        ("area", "design_area_um2", "gt0"),
        ("congestion", "total_overflow", "ge0"),
        ("routing", "drt_violations", "ge0"),
        ("routing", "detailed_wirelength_um", "gt0"),
        ("routing", "total_vias", "ge0"),
    ],
    "finish": [
        ("area", "design_area_um2", "gt0"),
        ("area", "die_area_um2", "gt0"),
        ("timing", "wns_setup_ns", "any_num"),
        ("timing", "tns_setup_ns", "any_num"),
        ("timing", "wns_hold_ns", "any_num"),
        ("timing", "tns_hold_ns", "any_num"),
        ("power", "total_power_w", "ge0"),
        ("power", "power_source", "str"),
        ("routing", "drt_violations", "ge0"),
    ],
}

# Expected key artifacts copied from ORFS results/ for each stage
STAGE_REQUIRED_ARTIFACTS: Dict[str, List[str]] = {
    "synth": ["1_synth.odb", "1_2_yosys.v", "1_synth.sdc"],
    "floorplan": ["2_floorplan.odb", "2_floorplan.sdc"],
    "place": ["3_place.odb", "3_place.sdc"],
    "cts": ["4_cts.odb", "4_cts.sdc"],
    "grt": ["5_1_grt.odb", "5_1_grt.sdc"],
    "route": ["5_route.odb", "5_route.sdc"],
    "finish": ["6_final.gds", "6_final.odb", "6_final.v", "6_final.sdc", "6_final.spef"],
}


def normalize_stage(stage: Optional[str]) -> str:
    if not stage:
        return "finish"
    key = stage.strip().lower()
    if key not in STAGE_ALIASES:
        raise ValueError(f"Unsupported stage '{stage}'. Valid stages: {', '.join(VALID_STAGES)}")
    return STAGE_ALIASES[key]


def _check_constraint(val: Any, kind: str) -> Optional[str]:
    if val is None:
        return "is null/missing"
    if kind == "str":
        if not isinstance(val, str) or len(val.strip()) < 3:
            return f"must be non-empty string, got {val!r}"
        return None
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return f"must be numeric, got {type(val).__name__} ({val!r})"
    if kind == "gt0" and val <= 0:
        return f"must be > 0, got {val}"
    if kind == "ge0" and val < 0:
        return f"must be >= 0, got {val}"
    return None


def validate_stage_metrics_data(
    metrics: Dict[str, Any],
    stage: Optional[str] = None,
    *,
    output_dir: Optional[Path] = None,
    check_artifacts: bool = False,
) -> List[str]:
    """Validate an in-memory metrics dictionary for the given physical design stage."""
    st = normalize_stage(stage or metrics.get("stage"))
    errors: List[str] = []

    if metrics.get("stage") and normalize_stage(str(metrics.get("stage"))) != st:
        errors.append(f"stage mismatch: metrics.stage='{metrics.get('stage')}' != expected '{st}'")

    if STAGE_SCHEMA_PATH.is_file():
        schema = json.loads(STAGE_SCHEMA_PATH.read_text(encoding="utf-8"))
        errors.extend(validate_object(metrics, schema))

    if not metrics.get("raw_sources"):
        errors.append("raw_sources is empty — metrics must be traceable to real EDA reports/logs.")

    for sec, key, kind in STAGE_REQUIRED_FIELDS[st]:
        sec_obj = metrics.get(sec)
        val = sec_obj.get(key) if isinstance(sec_obj, dict) else None
        issue = _check_constraint(val, kind)
        if issue is not None:
            errors.append(f"[{st}] required metric '{sec}.{key}' {issue}")

    # Strict final-stage schema enforcement (unchanged v2/v3 contract)
    if st == "finish" and FINAL_SCHEMA_PATH.is_file():
        final_schema = json.loads(FINAL_SCHEMA_PATH.read_text(encoding="utf-8"))
        for err in validate_object(metrics, final_schema):
            if err not in errors:
                errors.append(err)

    if check_artifacts and output_dir is not None:
        for rel in STAGE_REQUIRED_ARTIFACTS[st]:
            fp = output_dir / rel
            if not fp.is_file() or fp.stat().st_size == 0:
                errors.append(f"[{st}] missing or empty stage artifact: {rel}")

    return errors


def validate_stage_metrics_file(
    metrics_path: Path,
    stage: Optional[str] = None,
    *,
    check_artifacts: bool = False,
) -> List[str]:
    try:
        data = json.loads(metrics_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{metrics_path}: invalid JSON ({exc})"]
    if not isinstance(data, dict):
        return [f"{metrics_path}: root JSON value must be an object"]
    return validate_stage_metrics_data(
        data,
        stage=stage,
        output_dir=metrics_path.parent,
        check_artifacts=check_artifacts,
    )
