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
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional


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
    out: Dict[str, Optional[float]] = {
        "wns_setup_ns": None,
        "wns_hold_ns": None,
        "tns_setup_ns": None,
        "tns_hold_ns": None,
    }
    sections = {
        "WNS_MAX": "wns_setup_ns",
        "WNS_MIN": "wns_hold_ns",
        "TNS_MAX": "tns_setup_ns",
        "TNS_MIN": "tns_hold_ns",
    }
    for sec, key in sections.items():
        m = re.search(rf"===\s*{sec}\s*===\s*\n\s*({FLOAT_RE})", text)
        if m:
            out[key] = float(m.group(1))
    return out


def parse_power_report(text: str) -> Dict[str, Optional[float]]:
    """
    Parses OpenSTA `report_power` table.
    IMPORTANT: Values are pre-silicon ESTIMATED power from Liberty models
    and default/propagated switching activity — NOT measured silicon power.
    """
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


def parse_critical_paths(text: str, max_paths: int = 15) -> List[Dict[str, Any]]:
    paths: List[Dict[str, Any]] = []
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
        # Approximate logic stages by counting cell lines containing '(' and ')'
        stages = len(re.findall(r"\([^)]*sky130_[^)]*\)", blk))
        if not stages:
            stages = max(0, len(re.findall(r"\s+\^|\s+v\s", blk)) // 2)
        paths.append({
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
        if len(paths) >= max_paths:
            break
    return paths


def parse_endpoint_slacks(text: str, max_items: int = 50) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("Startpoint") or line.startswith("-"):
            continue
        m = re.match(rf"^(\S+)\s+(\S+)\s+({FLOAT_RE})\s+\((MET|VIOLATED)\)$", line, re.IGNORECASE)
        if m:
            items.append({
                "startpoint": m.group(1),
                "endpoint": m.group(2),
                "slack_ns": float(m.group(3)),
                "status": m.group(4).upper(),
            })
        if len(items) >= max_items:
            break
    return items


def parse_grt_congestion(log_text: str) -> Dict[str, Any]:
    """Parses OpenROAD global_route congestion table & overflow summary."""
    layers: List[Dict[str, Any]] = []
    total_overflow: Optional[int] = None
    total_wirelength_um: Optional[float] = None

    m_ovf = re.search(r"Total\s+overflow:\s*(\d+)", log_text, flags=re.IGNORECASE)
    if m_ovf:
        total_overflow = int(m_ovf.group(1))

    m_wl = re.search(rf"Total\s+wirelength:\s*({FLOAT_RE})\s*um", log_text, flags=re.IGNORECASE)
    if m_wl:
        total_wirelength_um = float(m_wl.group(1))

    # Match ORFS GRT layer table rows:
    # met1       1234     5678     21.70%    0 / 0 / 0
    row_re = re.compile(
        r"^(li1|met\d|metal\d|M\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)%\s+(\d+)\s*/\s*(\d+)\s*/\s*(\d+)",
        flags=re.MULTILINE | re.IGNORECASE,
    )
    for m in row_re.finditer(log_text):
        layers.append({
            "layer": m.group(1),
            "resource": int(m.group(2)),
            "demand": int(m.group(3)),
            "usage_pct": float(m.group(4)),
            "overflow_total": int(m.group(5)),
            "overflow_h": int(m.group(6)),
            "overflow_v": int(m.group(7)),
        })

    if total_overflow is None and layers:
        total_overflow = sum(l["overflow_total"] for l in layers)

    max_usage = max((l["usage_pct"] for l in layers), default=None)
    return {
        "total_overflow": total_overflow,
        "global_wirelength_um": total_wirelength_um,
        "max_layer_usage_pct": max_usage,
        "layers": layers,
    }


def parse_orfs_metrics_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError:
        return {}


def parse_drt_log(log_text: str) -> Dict[str, Any]:
    drc_count = None
    # OpenROAD detailed route prints: "Number of violations = N"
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
    out: Dict[str, Optional[float]] = {
        "cell_count": None,
        "flip_flop_count": None,
        "chip_area_um2": None,
    }
    cells = first_int(r"Number of cells:\s*(\d+)", log_text)
    if cells is not None:
        out["cell_count"] = cells
    chip_area = first_float(rf"Chip area for module.*:\s*({FLOAT_RE})", log_text)
    if chip_area is not None:
        out["chip_area_um2"] = chip_area
    ff_matches = re.findall(r"sky130_fd_sc_hd__df\w+\s+(\d+)", log_text)
    if ff_matches:
        out["flip_flop_count"] = sum(int(x) for x in ff_matches)
    return out


def parse_run(
    run_dir: Path,
    orfs_logs_dir: Optional[Path],
    orfs_reports_dir: Optional[Path],
    sta_dir: Optional[Path],
    design: str,
    run_id: str,
    params: Optional[Dict[str, Any]] = None,
    clock_period_ns: Optional[float] = None,
) -> Dict[str, Any]:
    metrics: Dict[str, Any] = {
        "design": design,
        "run_id": run_id,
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

    # 1. ORFS metadata json if available
    if orfs_logs_dir and orfs_logs_dir.is_dir():
        for cand in ["6_finish.json", "metadata-base-ok.json"]:
            p = orfs_logs_dir / cand
            if p.is_file():
                metrics["raw_sources"].append(str(p))
                meta = parse_orfs_metrics_json(p)
                if meta:
                    metrics["orfs_metadata"] = meta

        # Synthesis log
        for p in sorted(orfs_logs_dir.glob("1_1_yosys*.log")):
            metrics["raw_sources"].append(str(p))
            metrics["synthesis"] = parse_yosys_stat(read_text(p))

        # Global route congestion
        for p in sorted(orfs_logs_dir.glob("5_1_grt*.log")):
            metrics["raw_sources"].append(str(p))
            metrics["congestion"] = parse_grt_congestion(read_text(p))

        # Detailed route DRC/wirelength/vias
        for p in sorted(orfs_logs_dir.glob("5_2_route*.log")):
            metrics["raw_sources"].append(str(p))
            metrics["routing"] = parse_drt_log(read_text(p))

        # Final finish log fallback for WNS/TNS/Power/Area
        finish_log = orfs_logs_dir / "6_report.log"
        if finish_log.is_file():
            ftxt = read_text(finish_log)
            metrics["raw_sources"].append(str(finish_log))
            metrics["timing"]["wns_setup_ns"] = first_float(rf"wns\s+({FLOAT_RE})", ftxt)
            metrics["timing"]["tns_setup_ns"] = first_float(rf"tns\s+({FLOAT_RE})", ftxt)
            if not metrics["power"]:
                metrics["power"] = parse_power_report(ftxt)
            if not metrics["area"]:
                metrics["area"] = parse_area_report(ftxt)

    # 2. Custom OpenSTA signoff reports (preferred source of truth)
    if sta_dir and sta_dir.is_dir():
        sta_sum = sta_dir / "sta_summary.rpt"
        if sta_sum.is_file():
            metrics["raw_sources"].append(str(sta_sum))
            parsed = parse_sta_summary(read_text(sta_sum))
            for k, v in parsed.items():
                if v is not None:
                    metrics["timing"][k] = v

        # Direct WNS/TNS fallback files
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
            metrics["timing"]["clock_skew_setup_ns"] = parse_clock_skew(read_text(skew_s))
        if skew_h.is_file():
            metrics["timing"]["clock_skew_hold_ns"] = parse_clock_skew(read_text(skew_h))

        pwr = sta_dir / "power.rpt"
        if pwr.is_file():
            metrics["raw_sources"].append(str(pwr))
            metrics["power"] = parse_power_report(read_text(pwr))

        area = sta_dir / "area.rpt"
        if area.is_file():
            metrics["raw_sources"].append(str(area))
            metrics["area"] = parse_area_report(read_text(area))

        sp = sta_dir / "setup_paths.rpt"
        if sp.is_file():
            metrics["critical_paths_setup"] = parse_critical_paths(read_text(sp), max_paths=15)

        hp = sta_dir / "hold_paths.rpt"
        if hp.is_file():
            metrics["critical_paths_hold"] = parse_critical_paths(read_text(hp), max_paths=15)

        se = sta_dir / "setup_endpoints.rpt"
        if se.is_file():
            metrics["setup_endpoints"] = parse_endpoint_slacks(read_text(se), max_items=50)

        he = sta_dir / "hold_endpoints.rpt"
        if he.is_file():
            metrics["hold_endpoints"] = parse_endpoint_slacks(read_text(he), max_items=50)

        drv = sta_dir / "drv_violators.rpt"
        if drv.is_file():
            dtxt = read_text(drv)
            metrics["timing"]["drv_violator_lines"] = sum(
                1 for ln in dtxt.splitlines() if "VIOLATED" in ln.upper()
            )

    # 3. ORFS report dir fallbacks
    if orfs_reports_dir and orfs_reports_dir.is_dir():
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
                    metrics["area"] = a_parsed

    # 4. Derived Fmax from real clock period and real WNS
    wns = metrics["timing"].get("wns_setup_ns")
    if clock_period_ns is not None and wns is not None:
        eff_period = clock_period_ns - wns
        if eff_period > 0:
            metrics["timing"]["effective_period_ns"] = round(eff_period, 4)
            metrics["timing"]["achieved_fmax_mhz"] = round(1000.0 / eff_period, 2)

    # 5. Automated Engineering Diagnostics (strictly derived from parsed data)
    wns_s = metrics["timing"].get("wns_setup_ns")
    wns_h = metrics["timing"].get("wns_hold_ns")
    tns_s = metrics["timing"].get("tns_setup_ns")
    ovf = metrics["congestion"].get("total_overflow")
    max_use = metrics["congestion"].get("max_layer_usage_pct")
    drc = metrics["routing"].get("drt_violations")

    if wns_s is not None and wns_s < 0:
        metrics["diagnostics"].append(
            f"Setup violation detected (WNS={wns_s:.4f} ns, TNS={tns_s:.4f} ns). "
            "Recommend increasing TNS_END_PERCENT, adding setup slack margin, tuning PLACE_DENSITY, or adjusting CTS clustering."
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
            f"High metal layer congestion observed ({max_use:.1f}% peak usage). "
            "Consider tuning ROUTING_LAYER_ADJUSTMENT or spreading dense multiplier logic."
        )
    if drc is not None and drc > 0:
        metrics["diagnostics"].append(
            f"Detailed routing reports {drc} DRC violations. "
            "Review congestion hotspots and relax placement density."
        )
    if wns_s is not None and wns_s >= 0 and (wns_h is None or wns_h >= 0) and (drc is None or drc == 0):
        metrics["diagnostics"].append(
            "Timing and detailed routing checks are clean at the evaluated corner."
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
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"[parse_reports] Wrote {args.out}")


if __name__ == "__main__":
    main()
