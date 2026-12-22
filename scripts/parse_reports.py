#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
parse_reports.py
Parses REAL OpenROAD-flow-scripts (ORFS), OpenSTA, and Yosys reports/logs
into a structured JSON metrics bundle. Never fabricates missing numbers:
unavailable fields remain null.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


PARSER_VERSION = "2.1.0"
SCHEMA_VERSION = "1.1"
FLOAT_RE = r"[-+]?(?:\d+\.\d+|\d+)(?:[eE][-+]?\d+)?"


def read_text(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def first_float(pattern: str, text: str) -> Optional[float]:
    m = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def first_int(pattern: str, text: str) -> Optional[int]:
    m = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    if not m:
        return None
    try:
        return int(m.group(1).replace(",", ""))
    except ValueError:
        return None


def parse_sta_summary(text: str) -> Dict[str, Optional[float]]:
    mapping = {
        "WNS_MAX": "wns_setup_ns",
        "WNS_MIN": "wns_hold_ns",
        "TNS_MAX": "tns_setup_ns",
        "TNS_MIN": "tns_hold_ns",
        "DIE_AREA_UM2": "die_area_um2",
        "CORE_AREA_UM2": "core_area_um2",
        "STD_CELL_AREA_UM2": "design_area_um2",
        "UTILIZATION_PCT": "utilization_pct",
        "LOGIC_CELL_COUNT": "logic_cell_count",
        "FLIP_FLOP_COUNT": "flip_flop_count",
        "TOTAL_INST_COUNT": "total_inst_count",
    }
    out: Dict[str, Optional[float]] = {}
    for sec, key in mapping.items():
        m = re.search(rf"===\s*{sec}\s*===\s*\n\s*({FLOAT_RE})", text)
        if m:
            val = float(m.group(1))
            if key.endswith("_count"):
                out[key] = int(round(val))
            else:
                out[key] = val
    return out


def parse_power_report(text: str) -> Dict[str, Optional[float]]:
    result: Dict[str, Optional[float]] = {
        "internal_power_w": None,
        "switching_power_w": None,
        "leakage_power_w": None,
        "total_power_w": None,
        "power_source": "OpenSTA estimated (default activity, pre-silicon)",
    }
    m = re.search(
        rf"^Total\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})",
        text,
        flags=re.MULTILINE,
    )
    if m:
        result["internal_power_w"] = float(m.group(1))
        result["switching_power_w"] = float(m.group(2))
        result["leakage_power_w"] = float(m.group(3))
        result["total_power_w"] = float(m.group(4))
    return result


def parse_area_report(text: str) -> Dict[str, Optional[float]]:
    out: Dict[str, Optional[float]] = {
        "design_area_um2": None,
        "utilization_pct": None,
    }
    m = re.search(
        rf"Design\s+area\s+({FLOAT_RE})\s+u\^2\s+({FLOAT_RE})%\s+utilization",
        text,
        flags=re.IGNORECASE,
    )
    if m:
        out["design_area_um2"] = float(m.group(1))
        out["utilization_pct"] = float(m.group(2))
    return out


def parse_critical_paths(text: str, max_paths: int = 20) -> List[Dict[str, Any]]:
    """
    Parses ALL timing paths from OpenSTA `report_checks`, prioritizing
    synchronous clock-group paths (`clk`) before asynchronous recovery/removal
    paths (`asynchronous`), sorted by worst slack first.
    """
    all_paths: List[Dict[str, Any]] = []
    blocks = re.split(r"(?=^Startpoint:\s*)", text, flags=re.MULTILINE)
    for blk in blocks:
        if not blk.strip().startswith("Startpoint:"):
            continue
        sp = re.search(r"Startpoint:\s*(\S+)", blk)
        ep = re.search(r"Endpoint:\s*(\S+)", blk)
        pg = re.search(r"Path Group:\s*(\S+)", blk)
        pt = re.search(r"Path Type:\s*(\S+)", blk)
        sl = re.search(rf"({FLOAT_RE})\s+slack\s+\((MET|VIOLATED)\)", blk, re.IGNORECASE)
        arr = re.search(rf"({FLOAT_RE})\s+data arrival time", blk, re.IGNORECASE)
        req = re.search(rf"({FLOAT_RE})\s+data required time", blk, re.IGNORECASE)
        # Deduplicate input/output pin lines for the same instance across any PDK
        unique_insts = {
            m.group(1)
            for m in re.finditer(r"^\s*(\S+)/\S+\s+\((?!net\)|input|output)[^)]+\)", blk, flags=re.MULTILINE)
        }
        stages = len(unique_insts)
        if not stages:
            stages = max(0, len(re.findall(r"\s+\^|\s+v\s", blk)) // 2)
        all_paths.append({
            "startpoint": sp.group(1) if sp else "unknown",
            "endpoint": ep.group(1) if ep else "unknown",
            "path_group": pg.group(1) if pg else "unknown",
            "path_type": pt.group(1) if pt else "unknown",
            "slack_ns": float(sl.group(1)) if sl else None,
            "status": sl.group(2).upper() if sl else "UNKNOWN",
            "arrival_ns": float(arr.group(1)) if arr else None,
            "required_ns": float(req.group(1)) if req else None,
            "logic_stages": stages,
        })

    # Prioritize synchronous non-async paths first, then async, each sorted worst-slack-first
    sync_paths = [p for p in all_paths if p["path_group"].lower() != "asynchronous"]
    async_paths = [p for p in all_paths if p["path_group"].lower() == "asynchronous"]
    sync_paths.sort(key=lambda p: p["slack_ns"] if p["slack_ns"] is not None else 1e9)
    async_paths.sort(key=lambda p: p["slack_ns"] if p["slack_ns"] is not None else 1e9)
    return (sync_paths[:max_paths] + async_paths[:max_paths])


def parse_antenna_repairs(log_text: str) -> Dict[str, Optional[int]]:
    init_m = re.search(r"Found\s+(\d+)\s+antenna\s+violations", log_text, flags=re.IGNORECASE)
    final_m = re.findall(r"Found\s+(\d+)\s+antenna\s+violations", log_text, flags=re.IGNORECASE)
    jump_m = re.search(r"Inserted\s+(\d+)\s+jumpers", log_text, flags=re.IGNORECASE)
    diode_m = re.search(r"Inserted\s+(\d+)\s+diodes", log_text, flags=re.IGNORECASE)
    return {
        "initial_antenna_violations": int(init_m.group(1)) if init_m else None,
        "final_antenna_violations": int(final_m[-1]) if final_m else None,
        "antenna_jumpers_inserted": int(jump_m.group(1)) if jump_m else None,
        "antenna_diodes_inserted": int(diode_m.group(1)) if diode_m else None,
    }


def parse_endpoint_slacks(text: str, max_items: int = 80) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("Startpoint") or line.startswith("-") or line.startswith("["):
            continue
        # Handles: "sp_pin (cell) ep_pin (cell) slack" or "sp ep slack (MET)"
        m = re.match(
            rf"^(\S+)(?:\s+\([^)]*\))?\s+(\S+)(?:\s+\([^)]*\))?\s+({FLOAT_RE})(?:\s+\((MET|VIOLATED)\))?$",
            line,
            re.IGNORECASE,
        )
        if m:
            slack = float(m.group(3))
            status = m.group(4).upper() if m.group(4) else ("MET" if slack >= 0 else "VIOLATED")
            items.append({
                "startpoint": m.group(1),
                "endpoint": m.group(2),
                "slack_ns": slack,
                "status": status,
            })
        if len(items) >= max_items:
            break
    return items


def parse_grt_congestion(log_text: str) -> Dict[str, Any]:
    """
    Parses BOTH OpenROAD CUGR congestion reports ([INFO GRT-0130]) and classic
    FastRoute GRT congestion reports ([INFO GRT-0096]).
    """
    layers: List[Dict[str, Any]] = []
    total_overflow: Optional[int] = None

    # 1. Try CUGR format first (OpenROAD 26Q4 default)
    cugr_idx = log_text.rfind("CUGR congestion report")
    if cugr_idx != -1:
        section = log_text[cugr_idx:]
        cugr_re = re.compile(
            r"^\s*(li1|met\d+|metal\d+|M\d+)\s+([HV])\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$",
            flags=re.MULTILINE | re.IGNORECASE,
        )
        for m in cugr_re.finditer(section):
            res = float(m.group(3))
            wire_dmd = float(m.group(4))
            via_dmd = float(m.group(5))
            tot_dmd = float(m.group(6))
            layers.append({
                "layer": m.group(1),
                "dir": m.group(2),
                "resource": round(res, 2),
                "wire_demand": round(wire_dmd, 2),
                "via_demand": round(via_dmd, 2),
                "demand": round(tot_dmd, 2),
                "usage_pct": float(m.group(7)),
                # CUGR does not emit separate H/V overflow columns — report None (N/A), never fake 0!
                "overflow_h": None,
                "overflow_v": None,
                "overflow_total": max(0, int(round(tot_dmd - res))) if res > 0 else 0,
            })
        m_tot_cong = re.search(rf"Total congestion:\s*({FLOAT_RE})", log_text, flags=re.IGNORECASE)
        if m_tot_cong:
            total_overflow = int(round(float(m_tot_cong.group(1))))
        elif layers:
            total_overflow = sum(l["overflow_total"] for l in layers)

    # 2. Fallback to classic FastRoute GRT-0096 format
    if not layers:
        idx = log_text.rfind("Final congestion report")
        section = log_text[idx:] if idx != -1 else log_text
        row_re = re.compile(
            r"^\s*(li1|met\d+|metal\d+|M\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)%\s+(\d+)\s*/\s*(\d+)\s*/\s*(\d+)",
            flags=re.MULTILINE | re.IGNORECASE,
        )
        for m in row_re.finditer(section):
            layers.append({
                "layer": m.group(1),
                "resource": int(m.group(2)),
                "demand": int(m.group(3)),
                "usage_pct": float(m.group(4)),
                "overflow_h": int(m.group(5)),
                "overflow_v": int(m.group(6)),
                "overflow_total": int(m.group(7)),
            })
        m_tot = re.search(
            r"^\s*Total\s+(\d+)\s+(\d+)\s+([\d.]+)%\s+(\d+)\s*/\s*(\d+)\s*/\s*(\d+)",
            section,
            flags=re.MULTILINE | re.IGNORECASE,
        )
        if m_tot:
            total_overflow = int(m_tot.group(6))
        else:
            m_ovf = re.search(r"Total\s+overflow:\s*(\d+)", section, flags=re.IGNORECASE)
            if m_ovf:
                total_overflow = int(m_ovf.group(1))
            elif layers:
                total_overflow = sum(l["overflow_total"] for l in layers)

    m_wl = re.search(rf"Total\s+wirelength:\s*({FLOAT_RE})\s*um", log_text, flags=re.IGNORECASE)
    total_wirelength_um = float(m_wl.group(1)) if m_wl else None

    max_usage = max((l["usage_pct"] for l in layers), default=None)
    return {
        "total_overflow": total_overflow,
        "global_wirelength_um": total_wirelength_um,
        "max_layer_usage_pct": max_usage,
        "layers": layers,
    }


def parse_orfs_metrics_json(path: Path, *, strict: bool = False) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        if not isinstance(data, dict):
            raise ValueError(f"Expected JSON object in {path}")
        return data
    except (json.JSONDecodeError, ValueError) as exc:
        if strict:
            raise ValueError(f"Corrupted ORFS JSON report {path}: {exc}") from exc
        return {"__parse_error__": f"Corrupted JSON in {path.name}: {exc}"}


def parse_drt_log(log_text: str) -> Dict[str, Any]:
    drc_count = None
    matches = re.findall(r"Number of violations\s*=\s*(\d+)", log_text, flags=re.IGNORECASE)
    if matches:
        drc_count = int(matches[-1])
    wl_matches = re.findall(rf"Total wire length\s*=\s*({FLOAT_RE})\s*um", log_text, flags=re.IGNORECASE)
    detailed_wl = float(wl_matches[-1]) if wl_matches else None
    via_matches = re.findall(r"Total number of vias\s*=\s*(\d+)", log_text, flags=re.IGNORECASE)
    vias = int(via_matches[-1]) if via_matches else None
    return {
        "drt_violations": drc_count,
        "detailed_wirelength_um": detailed_wl,
        "total_vias": vias,
    }


def parse_clock_skew(text: str) -> Optional[float]:
    return first_float(rf"({FLOAT_RE})\s+skew", text)


def parse_yosys_stat(log_text: str) -> Dict[str, Optional[float]]:
    """
    Parses BOTH classic Yosys stat output (`Number of cells: N`) AND Yosys 0.68+
    tabular `synth_stat.txt` format (`33  306.544  33  306.544 cells`).
    Never invents missing values — returns None when absent.
    """
    out: Dict[str, Optional[float]] = {
        "cell_count": None,
        "flip_flop_count": None,
        "chip_area_um2": None,
        "io_count": None,
        "net_count": None,
    }
    cells = first_int(r"Number of cells:\s*(\d+)", log_text)
    if cells is None:
        m_tab_cells = re.search(rf"^\s*(\d+)\s+(?:{FLOAT_RE}|-)\s+\d+\s+(?:{FLOAT_RE}|-)\s+cells\s*$", log_text, flags=re.MULTILINE)
        if m_tab_cells:
            cells = int(m_tab_cells.group(1))
    if cells is not None:
        out["cell_count"] = cells

    chip_area = first_float(rf"Chip area for module.*:\s*({FLOAT_RE})", log_text)
    if chip_area is not None:
        out["chip_area_um2"] = chip_area

    port_bits = first_int(r"^\s*(\d+)\s+(?:[\d.\-]+)\s+\d+\s+(?:[\d.\-]+)\s+port bits\s*$", log_text)
    if port_bits is not None:
        out["io_count"] = port_bits
    wire_bits = first_int(r"^\s*(\d+)\s+(?:[\d.\-]+)\s+\d+\s+(?:[\d.\-]+)\s+wire bits\s*$", log_text)
    if wire_bits is not None:
        out["net_count"] = wire_bits

    # Match both classic (`cell_name  count`) and Yosys 0.68 tabular (`count  area  count  area  cell_name`)
    ff_after = re.findall(r"(?:sky130_fd_sc_\w+__df\w+|DFF\w*)\s+(\d+)", log_text, flags=re.IGNORECASE)
    ff_before = re.findall(
        rf"^\s*(\d+)\s+{FLOAT_RE}\s+\d+\s+{FLOAT_RE}\s+(?:sky130_fd_sc_\w+__df\w+|DFF\w*)\b",
        log_text,
        flags=re.MULTILINE | re.IGNORECASE,
    )
    if ff_before:
        out["flip_flop_count"] = sum(int(x) for x in ff_before)
    elif ff_after:
        out["flip_flop_count"] = sum(int(x) for x in ff_after)
    return out


def parse_yosys_check(text: str) -> Optional[int]:
    m = re.search(r"Found and reported\s+(\d+)\s+problems?", text, flags=re.IGNORECASE)
    return int(m.group(1)) if m else None


def parse_drv_breakdown(text: str) -> Dict[str, Optional[int]]:
    """
    Parses OpenSTA `report_check_types -max_slew -max_capacitance -max_fanout -violators`
    into separate counts. Returns None for sections not present? No: if file is empty,
    returns None; if file exists and has content, counts explicit VIOLATED lines per section.
    """
    if not text or not text.strip():
        return {
            "drv_violator_lines": None,
            "max_slew_violations": None,
            "max_cap_violations": None,
            "max_fanout_violations": None,
        }
    slew = cap = fanout = total = 0
    section = "unknown"
    for raw in text.splitlines():
        ln = raw.strip().lower()
        if ln.startswith("max slew"):
            section = "slew"
        elif ln.startswith("max capacitance") or ln.startswith("max cap"):
            section = "cap"
        elif ln.startswith("max fanout"):
            section = "fanout"
        if "violated" in ln:
            total += 1
            if section == "slew":
                slew += 1
            elif section == "cap":
                cap += 1
            elif section == "fanout":
                fanout += 1
    return {
        "drv_violator_lines": total,
        "max_slew_violations": slew,
        "max_cap_violations": cap,
        "max_fanout_violations": fanout,
    }


def parse_unconstrained_endpoints(text: str) -> Dict[str, Optional[int]]:
    """Parses OpenSTA `check_setup -verbose` output for unconstrained endpoint categories."""
    if not text or not text.strip():
        return {
            "unconstrained_endpoint_count": None,
            "no_input_delay_count": None,
            "no_output_delay_count": None,
            "unclocked_count": None,
            "combinational_loops_count": None,
        }
    def _cnt(pat: str) -> int:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if not m:
            return 0
        for g in m.groups():
            if g is not None:
                return int(g)
        return 0

    no_in = _cnt(r"(\d+)\s+input\s+port\(s\)\s+without\s+input\s+delay|no_input_delay\s*[:=]\s*(\d+)")
    # Handle alternate pattern cleanly
    m_in = re.search(r"Found\s+(\d+)\s+input\s+port", text, flags=re.IGNORECASE)
    if m_in:
        no_in = int(m_in.group(1))
    m_out = re.search(r"Found\s+(\d+)\s+output\s+port", text, flags=re.IGNORECASE)
    no_out = int(m_out.group(1)) if m_out else 0
    m_unc = re.search(r"Found\s+(\d+)\s+unclocked", text, flags=re.IGNORECASE)
    unclk = int(m_unc.group(1)) if m_unc else 0
    m_loop = re.search(r"Found\s+(\d+)\s+.*loop", text, flags=re.IGNORECASE)
    loops = int(m_loop.group(1)) if m_loop else 0

    m_tot = re.search(r"(\d+)\s+unconstrained", text, flags=re.IGNORECASE)
    if m_tot:
        total = int(m_tot.group(1))
    else:
        total = no_in + no_out + unclk
    return {
        "unconstrained_endpoint_count": total,
        "no_input_delay_count": no_in,
        "no_output_delay_count": no_out,
        "unclocked_count": unclk,
        "combinational_loops_count": loops,
    }


def parse_netgen_lvs_report(text: str) -> Dict[str, Any]:
    """
    Defensively parses Tim Edwards VLSI Netgen LVS reports.
    Never returns PASS on empty, missing, or ambiguous logs!
    """
    if not text or not text.strip():
        return {"status": "NOT_EXECUTED", "detail": "Empty or missing Netgen LVS report."}
    low = text.lower()
    if "circuits match uniquely" in low or "netlists match uniquely" in low:
        return {"status": "PASS", "detail": "Netgen LVS: Circuits match uniquely."}
    if "netlists do not match" in low or "circuits do not match" in low or "property errors" in low or "pin mismatches" in low:
        return {"status": "FAIL", "detail": "Netgen LVS: Netlists/circuits do not match."}
    if "error" in low and "no error" not in low:
        return {"status": "ERROR", "detail": "Netgen LVS encountered an error without a match verdict."}
    return {"status": "ERROR", "detail": "Ambiguous Netgen LVS report (missing explicit match/mismatch verdict)."}


def _contains_nonfinite(obj: Any, path: str = "$") -> List[str]:
    errs: List[str] = []
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        errs.append(f"{path}: non-finite float ({obj!r})")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            errs.extend(_contains_nonfinite(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            errs.extend(_contains_nonfinite(v, f"{path}[{i}]"))
    return errs


def validate_metrics_defensive(
    metrics: Dict[str, Any],
    schema_path: Optional[Path] = None,
    *,
    stage: str = "finish",
) -> Tuple[bool, List[str]]:
    """
    Defensively validates parsed metrics against JSON schema and physical sanity checks.
    Preserves intentional null values while catching NaN/Inf, negative areas/DRCs,
    and missing required keys at finish stage.
    """
    errors: List[str] = _contains_nonfinite(metrics)
    if not isinstance(metrics, dict):
        return False, ["$: metrics must be a JSON object"]

    if schema_path is None:
        default_schema = Path(__file__).resolve().parents[1] / "schemas" / (
            "metrics.schema.json" if stage == "finish" else "stage_metrics.schema.json"
        )
        if default_schema.is_file():
            schema_path = default_schema

    if schema_path and schema_path.is_file():
        try:
            from verify.validate_schema import validate_object
        except ImportError:
            try:
                from scripts.verify.validate_schema import validate_object
            except ImportError:
                validate_object = None  # type: ignore
        if validate_object is not None:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            errors.extend(validate_object(metrics, schema))

    # Extra defensive numeric sanity checks (non-null only — never reject honest nulls)
    area = metrics.get("area") or {}
    for ak in ("design_area_um2", "die_area_um2", "core_area_um2"):
        val = area.get(ak)
        if val is not None and (not isinstance(val, (int, float)) or val < 0):
            errors.append(f"$.area.{ak}: expected non-negative number or null, got {val!r}")
    util = area.get("utilization_pct")
    if util is not None and (not isinstance(util, (int, float)) or util < 0 or util > 100):
        errors.append(f"$.area.utilization_pct: out of range [0, 100]: {util!r}")

    pwr = (metrics.get("power") or {}).get("total_power_w")
    if pwr is not None and (not isinstance(pwr, (int, float)) or pwr < 0):
        errors.append(f"$.power.total_power_w: negative power {pwr!r}")

    drc = (metrics.get("routing") or {}).get("drt_violations")
    if drc is not None and (not isinstance(drc, int) or isinstance(drc, bool) or drc < 0):
        errors.append(f"$.routing.drt_violations: expected non-negative int or null, got {drc!r}")

    return len(errors) == 0, errors


def parse_run(
    run_dir: Path,
    orfs_logs_dir: Optional[Path],
    orfs_reports_dir: Optional[Path],
    sta_dir: Optional[Path],
    design: str,
    run_id: str,
    params: Optional[Dict[str, Any]] = None,
    clock_period_ns: Optional[float] = None,
    stage: str = "finish",
) -> Dict[str, Any]:
    metrics: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "parser_version": PARSER_VERSION,
        "analysis_corner": "sky130_fd_sc_hd__tt_025C_1v80",
        "corner_mode": "single_corner",
        "design": design,
        "run_id": run_id,
        "stage": stage,
        "params": params or {},
        "clock_period_ns": clock_period_ns,
        "timing": {},
        "power": {},
        "area": {},
        "congestion": {},
        "routing": {},
        "synthesis": {},
        "critical_paths_setup": [],
        "critical_paths_hold": [],
        "setup_endpoints": [],
        "hold_endpoints": [],
        "diagnostics": [],
        "raw_sources": [],
    }

    # 1. ORFS logs & native JSON metrics
    if orfs_logs_dir and orfs_logs_dir.is_dir():
        for json_file in sorted(orfs_logs_dir.glob("*.json")):
            meta = parse_orfs_metrics_json(json_file)
            if not meta:
                continue
            if "__parse_error__" in meta:
                metrics["diagnostics"].append(f"ERROR: {meta['__parse_error__']}")
                continue
            metrics["raw_sources"].append(str(json_file))
            # Stage-aware ORFS JSON metric extraction (never invents missing values!)
            for pfx in ("synth", "floorplan", "placeopt", "detailedplace", "cts", "globalroute", "detailedroute", "finish"):
                k_area = f"{pfx}__design__instance__area"
                if k_area in meta and meta[k_area] is not None and float(meta[k_area]) > 0:
                    metrics["area"]["design_area_um2"] = float(meta[k_area])
                    if pfx == "synth" and metrics["synthesis"].get("chip_area_um2") is None:
                        metrics["synthesis"]["chip_area_um2"] = float(meta[k_area])
                k_util = f"{pfx}__design__instance__utilization"
                if k_util in meta and meta[k_util] is not None and float(meta[k_util]) > 0:
                    u = float(meta[k_util])
                    # At synthesis before floorplan, ORFS reports 1.0 (no die exists) — skip!
                    if pfx != "synth":
                        metrics["area"]["utilization_pct"] = round(u * 100.0 if u <= 1.0 else u, 2)
                k_die = f"{pfx}__design__die__area"
                if k_die in meta and meta[k_die] is not None and float(meta[k_die]) > 0:
                    metrics["area"]["die_area_um2"] = float(meta[k_die])
                k_core = f"{pfx}__design__core__area"
                if k_core in meta and meta[k_core] is not None and float(meta[k_core]) > 0:
                    metrics["area"]["core_area_um2"] = float(meta[k_core])
                k_cnt = f"{pfx}__design__instance__count__stdcell"
                if k_cnt in meta and meta[k_cnt] is not None and int(meta[k_cnt]) > 0:
                    metrics["synthesis"]["cell_count"] = int(meta[k_cnt])
                k_io = f"{pfx}__design__io"
                if k_io in meta and meta[k_io] is not None:
                    metrics["synthesis"]["io_count"] = int(meta[k_io])
                k_nets = f"{pfx}__design__nets"
                if k_nets in meta and meta[k_nets] is not None:
                    metrics["synthesis"]["net_count"] = int(meta[k_nets])
                k_s_cnt = f"{pfx}__timing__drv__setup_violation_count"
                if k_s_cnt in meta and meta[k_s_cnt] is not None:
                    metrics["timing"]["setup_violation_count"] = int(meta[k_s_cnt])
                k_h_cnt = f"{pfx}__timing__drv__hold_violation_count"
                if k_h_cnt in meta and meta[k_h_cnt] is not None:
                    metrics["timing"]["hold_violation_count"] = int(meta[k_h_cnt])
                if pfx in ("placeopt", "cts", "globalroute", "finish"):
                    k_ws = f"{pfx}__timing__setup__ws"
                    k_ts = f"{pfx}__timing__setup__tns"
                    k_wh = f"{pfx}__timing__hold__ws"
                    k_th = f"{pfx}__timing__hold__tns"
                    if k_ws in meta and meta[k_ws] is not None:
                        metrics["timing"]["wns_setup_ns"] = float(meta[k_ws])
                    if k_ts in meta and meta[k_ts] is not None:
                        metrics["timing"]["tns_setup_ns"] = float(meta[k_ts])
                    if k_wh in meta and meta[k_wh] is not None:
                        metrics["timing"]["wns_hold_ns"] = float(meta[k_wh])
                    if k_th in meta and meta[k_th] is not None:
                        metrics["timing"]["tns_hold_ns"] = float(meta[k_th])
                if pfx == "cts":
                    if "cts__clock__skew__setup" in meta:
                        metrics["timing"]["clock_skew_setup_ns"] = float(meta["cts__clock__skew__setup"])
                    if "cts__clock__skew__hold" in meta:
                        metrics["timing"]["clock_skew_hold_ns"] = float(meta["cts__clock__skew__hold"])
                if pfx == "detailedplace" and "detailedplace__route__wirelength__estimated" in meta:
                    metrics.setdefault("placement", {})["estimated_wl_um"] = float(meta["detailedplace__route__wirelength__estimated"])
                if pfx == "detailedroute":
                    if "detailedroute__route__drc_errors" in meta:
                        metrics["routing"]["drt_violations"] = int(meta["detailedroute__route__drc_errors"])
                    if "detailedroute__route__wirelength" in meta:
                        metrics["routing"]["detailed_wirelength_um"] = float(meta["detailedroute__route__wirelength"])
                    if "detailedroute__route__vias" in meta:
                        metrics["routing"]["total_vias"] = int(meta["detailedroute__route__vias"])
            if "finish__timing__drv__setup_violation_count" in meta:
                metrics["timing"]["setup_violation_count"] = int(meta["finish__timing__drv__setup_violation_count"])
            if "finish__timing__drv__hold_violation_count" in meta:
                metrics["timing"]["hold_violation_count"] = int(meta["finish__timing__drv__hold_violation_count"])

        # Synthesis log (check ALL 1_*_yosys*.log, prefer the one that has "Number of cells:")
        for p in sorted(orfs_logs_dir.glob("1_*_yosys*.log")):
            parsed_syn = parse_yosys_stat(read_text(p))
            if parsed_syn.get("cell_count") is not None:
                metrics["raw_sources"].append(str(p))
                for k, v in parsed_syn.items():
                    if v is not None:
                        metrics["synthesis"][k] = v

        # Global route congestion & antenna repairs
        for p in sorted(orfs_logs_dir.glob("5_1_grt*.log")):
            metrics["raw_sources"].append(str(p))
            grt_txt = read_text(p)
            metrics["congestion"] = parse_grt_congestion(grt_txt)
            metrics["antenna"] = parse_antenna_repairs(grt_txt)

        # Detailed route DRC/wirelength/vias
        for p in sorted(orfs_logs_dir.glob("5_2_route*.log")):
            metrics["raw_sources"].append(str(p))
            metrics["routing"] = parse_drt_log(read_text(p))

        # Final finish log fallback
        finish_log = orfs_logs_dir / "6_report.log"
        if finish_log.is_file():
            ftxt = read_text(finish_log)
            metrics["raw_sources"].append(str(finish_log))
            if metrics["timing"].get("wns_setup_ns") is None:
                metrics["timing"]["wns_setup_ns"] = first_float(rf"wns\s+({FLOAT_RE})", ftxt)
            if metrics["timing"].get("tns_setup_ns") is None:
                metrics["timing"]["tns_setup_ns"] = first_float(rf"tns\s+({FLOAT_RE})", ftxt)
            if not metrics["power"].get("total_power_w"):
                p_fb = parse_power_report(ftxt)
                if p_fb.get("total_power_w") is not None:
                    metrics["power"] = p_fb
            if not metrics["area"].get("design_area_um2"):
                a_fb = parse_area_report(ftxt)
                if a_fb.get("design_area_um2") is not None:
                    metrics["area"].update(a_fb)

    # 2. Custom OpenSTA signoff reports (preferred source of truth)
    if sta_dir and sta_dir.is_dir():
        sta_sum = sta_dir / "sta_summary.rpt"
        if sta_sum.is_file():
            metrics["raw_sources"].append(str(sta_sum))
            parsed = parse_sta_summary(read_text(sta_sum))
            for k in ["wns_setup_ns", "wns_hold_ns", "tns_setup_ns", "tns_hold_ns"]:
                if parsed.get(k) is not None:
                    metrics["timing"][k] = parsed[k]
            for k in ["design_area_um2", "utilization_pct", "die_area_um2", "core_area_um2"]:
                if parsed.get(k) is not None:
                    metrics["area"][k] = parsed[k]
            if parsed.get("logic_cell_count") is not None:
                metrics["synthesis"]["cell_count"] = parsed["logic_cell_count"]
            if parsed.get("flip_flop_count") is not None:
                metrics["synthesis"]["flip_flop_count"] = parsed["flip_flop_count"]
            if parsed.get("total_inst_count") is not None:
                metrics["synthesis"]["total_inst_count"] = parsed["total_inst_count"]

        for fname, key in [
            ("wns_max.rpt", "wns_setup_ns"),
            ("wns_min.rpt", "wns_hold_ns"),
            ("tns_max.rpt", "tns_setup_ns"),
            ("tns_min.rpt", "tns_hold_ns"),
        ]:
            fp = sta_dir / fname
            if fp.is_file() and metrics["timing"].get(key) is None:
                val = first_float(rf"({FLOAT_RE})", read_text(fp))
                if val is not None:
                    metrics["timing"][key] = val

        skew_s = sta_dir / "clock_skew_setup.rpt"
        skew_h = sta_dir / "clock_skew_hold.rpt"
        if skew_s.is_file():
            v = parse_clock_skew(read_text(skew_s))
            if v is not None:
                metrics["timing"]["clock_skew_setup_ns"] = v
        if skew_h.is_file():
            v = parse_clock_skew(read_text(skew_h))
            if v is not None:
                metrics["timing"]["clock_skew_hold_ns"] = v

        pwr = sta_dir / "power.rpt"
        if pwr.is_file():
            p_parsed = parse_power_report(read_text(pwr))
            if p_parsed.get("total_power_w") is not None:
                metrics["raw_sources"].append(str(pwr))
                metrics["power"] = p_parsed

        area = sta_dir / "area.rpt"
        if area.is_file() and metrics["area"].get("design_area_um2") is None:
            a_parsed = parse_area_report(read_text(area))
            if a_parsed.get("design_area_um2") is not None:
                metrics["raw_sources"].append(str(area))
                metrics["area"].update(a_parsed)

        sp = sta_dir / "setup_paths.rpt"
        if sp.is_file():
            metrics["critical_paths_setup"] = parse_critical_paths(read_text(sp), max_paths=20)

        hp = sta_dir / "hold_paths.rpt"
        if hp.is_file():
            metrics["critical_paths_hold"] = parse_critical_paths(read_text(hp), max_paths=20)

        se = sta_dir / "setup_endpoints.rpt"
        if se.is_file():
            metrics["setup_endpoints"] = parse_endpoint_slacks(read_text(se), max_items=80)

        he = sta_dir / "hold_endpoints.rpt"
        if he.is_file():
            metrics["hold_endpoints"] = parse_endpoint_slacks(read_text(he), max_items=80)

        drv = sta_dir / "drv_violators.rpt"
        if drv.is_file():
            dtxt = read_text(drv)
            drv_b = parse_drv_breakdown(dtxt)
            for k, v in drv_b.items():
                if v is not None:
                    metrics["timing"][k] = v

        # Optional per-type DRV reports generated by hardened post_route_sta.tcl
        for rname, key in [
            ("max_slew_violators.rpt", "max_slew_violations"),
            ("max_cap_violators.rpt", "max_cap_violations"),
            ("max_fanout_violators.rpt", "max_fanout_violations"),
        ]:
            rfp = sta_dir / rname
            if rfp.is_file():
                metrics["raw_sources"].append(str(rfp))
                rtxt = read_text(rfp)
                metrics["timing"][key] = sum(1 for ln in rtxt.splitlines() if "VIOLATED" in ln.upper())

        cs_rpt = sta_dir / "check_setup.rpt"
        if cs_rpt.is_file():
            cs_parsed = parse_unconstrained_endpoints(read_text(cs_rpt))
            if cs_parsed.get("unconstrained_endpoint_count") is not None:
                metrics["timing"]["unconstrained_endpoint_count"] = cs_parsed["unconstrained_endpoint_count"]
                metrics["timing"]["unconstrained_breakdown"] = cs_parsed

    # 3. ORFS report dir fallbacks (incl. synth_stat.txt & synth_check.txt!)
    if orfs_reports_dir and orfs_reports_dir.is_dir():
        synth_stat = orfs_reports_dir / "synth_stat.txt"
        if synth_stat.is_file():
            parsed_stat = parse_yosys_stat(read_text(synth_stat))
            if parsed_stat.get("cell_count") is not None:
                metrics["raw_sources"].append(str(synth_stat))
                for k, v in parsed_stat.items():
                    if v is not None and metrics["synthesis"].get(k) is None:
                        metrics["synthesis"][k] = v
                if metrics["area"].get("design_area_um2") is None and parsed_stat.get("chip_area_um2") is not None:
                    metrics["area"]["design_area_um2"] = parsed_stat["chip_area_um2"]

        synth_chk = orfs_reports_dir / "synth_check.txt"
        if synth_chk.is_file():
            probs = parse_yosys_check(read_text(synth_chk))
            if probs is not None:
                metrics["raw_sources"].append(str(synth_chk))
                metrics["synthesis"]["check_problems"] = probs

        finish_rpt = orfs_reports_dir / "6_finish.rpt"
        if finish_rpt.is_file():
            ftxt = read_text(finish_rpt)
            metrics["raw_sources"].append(str(finish_rpt))
            if metrics["power"].get("total_power_w") is None:
                p_parsed = parse_power_report(ftxt)
                if p_parsed.get("total_power_w") is not None:
                    metrics["power"] = p_parsed
            if metrics["area"].get("design_area_um2") is None:
                a_parsed = parse_area_report(ftxt)
                if a_parsed.get("design_area_um2") is not None:
                    metrics["area"].update(a_parsed)

    # 4. Derived Fmax (explicitly labeled as single-corner linear estimate, NOT clock-sweep validated!)
    wns = metrics["timing"].get("wns_setup_ns")
    if clock_period_ns is not None and wns is not None:
        eff_period = clock_period_ns - wns
        if eff_period > 0:
            metrics["timing"]["effective_period_ns"] = round(eff_period, 4)
            metrics["timing"]["achieved_fmax_mhz"] = round(1000.0 / eff_period, 2)
            metrics["timing"]["fmax_is_estimated"] = True
            metrics["timing"]["fmax_basis"] = "est_from_wns_all_paths (not clock-sweep validated)"
    cps = metrics.get("critical_paths_setup") or []
    reg2reg = [p for p in cps if p.get("slack_ns") is not None and "/" in str(p.get("startpoint", "")) or "_reg" in str(p.get("startpoint", "")).lower() or "SDFF" in str(p.get("startpoint", "")) or "df" in str(p.get("startpoint", "")).lower()]
    if reg2reg and clock_period_ns is not None:
        # Exclude paths ending at plain top-level output ports (no '/')
        r2r_only = [p for p in reg2reg if "/" in str(p.get("endpoint", "")) or "SDFF" in str(p.get("endpoint", "")) or "_reg" in str(p.get("endpoint", "")).lower()]
        if r2r_only:
            r2r_wns = min(float(p["slack_ns"]) for p in r2r_only)
            metrics["timing"]["reg2reg_wns_ns"] = round(r2r_wns, 4)

    # 5. Automated Engineering Diagnostics
    wns_s = metrics["timing"].get("wns_setup_ns")
    wns_h = metrics["timing"].get("wns_hold_ns")
    tns_s = metrics["timing"].get("tns_setup_ns")
    ovf = metrics["congestion"].get("total_overflow")
    max_use = metrics["congestion"].get("max_layer_usage_pct")
    drc = metrics["routing"].get("drt_violations")

    if wns_s is not None and wns_s < 0:
        metrics["diagnostics"].append(
            f"Setup violation detected (WNS={wns_s:.4f} ns, TNS={tns_s:.4f} ns). "
            "Recommend enabling ABC_AREA optimization, lowering CORE_UTILIZATION for buffering headroom, or increasing TNS_END_PERCENT."
        )
    if wns_h is not None and wns_h < 0:
        metrics["diagnostics"].append(
            f"Hold violation detected (WNS_hold={wns_h:.4f} ns). "
            "Recommend raising HOLD_SLACK_MARGIN so resizer inserts delay buffers on short paths."
        )
    if ovf is not None and ovf > 0:
        metrics["diagnostics"].append(
            f"Global routing overflow detected ({ovf} GCells). "
            "Recommend lowering CORE_UTILIZATION/PLACE_DENSITY and increasing global placement cell padding."
        )
    if max_use is not None and max_use > 75.0:
        metrics["diagnostics"].append(
            f"High average metal layer usage observed ({max_use:.1f}% max avg layer usage; check localized GCell map)."
        )
    if drc is not None and drc > 0:
        metrics["diagnostics"].append(
            f"Detailed routing reports {drc} DRC violations. Review congestion hotspots and relax placement density."
        )
    # Parse optional extraction mode & report error flags from v4.0 STA summary
    if sta_dir and sta_dir.is_dir():
        sta_sum = sta_dir / "sta_summary.rpt"
        if sta_sum.is_file():
            stxt = read_text(sta_sum)
            m_ext = re.search(r"===\s*EXTRACTION_MODE\s*===\s*\n\s*(\S+)", stxt)
            if m_ext:
                metrics["timing"]["extraction_mode"] = m_ext.group(1)
            m_aper = re.search(rf"===\s*ACTUAL_CLOCK_PERIOD_NS\s*===\s*\n\s*({FLOAT_RE})", stxt)
            if m_aper:
                actual_p = float(m_aper.group(1))
                metrics["timing"]["actual_clock_period_ns"] = actual_p
                if clock_period_ns is not None and abs(actual_p - clock_period_ns) > 1e-3:
                    metrics["diagnostics"].append(
                        f"ERROR: CLOCK PERIOD MISMATCH — requested {clock_period_ns} ns, SDC actually constrained {actual_p} ns! Fmax recomputed from actual SDC period."
                    )
                    eff_p = actual_p - (wns_s or 0.0)
                    if eff_p > 0 and wns_s is not None:
                        metrics["timing"]["effective_period_ns"] = round(eff_p, 4)
                        metrics["timing"]["achieved_fmax_mhz"] = round(1000.0 / eff_p, 2)
            m_uncon = re.search(r"===\s*UNCONSTRAINED_ENDPOINTS\s*===\s*\n\s*(\d+)", stxt)
            if m_uncon:
                metrics["timing"]["unconstrained_endpoint_count"] = int(m_uncon.group(1))
            m_rep_err = re.search(r"===\s*REPORT_ERRORS\s*===\s*\n(.*)", stxt, flags=re.DOTALL)
            if m_rep_err:
                for el in m_rep_err.group(1).splitlines():
                    el = el.strip()
                    if el and not el.startswith("===") and el.upper() != "NONE":
                        metrics["diagnostics"].append(f"STA REPORT ERROR: {el}")

    # Note: only emit INCOMPLETE CHECKS for final-stage runs! Intermediate stages
    # genuinely do not produce downstream routing/power/post-route timing reports.
    if stage != "finish":
        metrics["diagnostics"].append(
            f"Stage '{stage}' completed. Downstream metrics not yet generated at this stage are N/A (not fabricated)."
        )
    else:
        missing_checks: List[str] = []
        if wns_s is None:
            missing_checks.append("wns_setup_ns")
        if tns_s is None:
            missing_checks.append("tns_setup_ns")
        if wns_h is None:
            missing_checks.append("wns_hold_ns")
        if metrics["timing"].get("tns_hold_ns") is None:
            missing_checks.append("tns_hold_ns")
        if drc is None:
            missing_checks.append("drt_violations")

        if missing_checks:
            metrics["diagnostics"].append(
                f"INCOMPLETE CHECKS: missing required metrics ({', '.join(missing_checks)}). Cannot declare timing closure or clean DRC."
            )
        elif (
            wns_s >= 0
            and tns_s >= 0
            and wns_h >= 0
            and metrics["timing"]["tns_hold_ns"] >= 0
            and drc == 0
        ):
            metrics["diagnostics"].append(
                "Timing (setup/hold WNS>=0, TNS=0) and detailed routing (0 DRC) are clean at the evaluated corner."
            )

    return metrics


def main() -> None:
    ap = argparse.ArgumentParser(description="Parse OpenROAD/OpenSTA/Yosys reports into JSON.")
    ap.add_argument("--design", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--orfs-logs", type=Path, default=None)
    ap.add_argument("--orfs-reports", type=Path, default=None)
    ap.add_argument("--sta-dir", type=Path, default=None)
    ap.add_argument("--params-json", type=str, default="{}")
    ap.add_argument("--clock-period", type=float, default=None)
    ap.add_argument("--stage", default="finish")
    ap.add_argument("--strict-schema", action="store_true", help="Exit non-zero if metrics fail schema/sanity validation")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    params = json.loads(args.params_json) if args.params_json else {}
    data = parse_run(
        run_dir=args.out.parent,
        orfs_logs_dir=args.orfs_logs,
        orfs_reports_dir=args.orfs_reports,
        sta_dir=args.sta_dir,
        design=args.design,
        run_id=args.run_id,
        params=params,
        clock_period_ns=args.clock_period,
        stage=args.stage,
    )
    ok, errs = validate_metrics_defensive(data, stage=args.stage)
    if not ok:
        data.setdefault("diagnostics", []).extend([f"SCHEMA ERROR: {e}" for e in errs])
        if args.strict_schema:
            print(f"[parse_reports] SCHEMA VALIDATION FAILED ({len(errs)} error(s)):", flush=True)
            for e in errs:
                print(f"  - {e}", flush=True)
            raise SystemExit(4)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"[parse_reports] Wrote {args.out} (parser v{PARSER_VERSION}, schema v{SCHEMA_VERSION})")


if __name__ == "__main__":
    main()
