# SPDX-License-Identifier: MIT
"""
SiliconClosure/verification/checker.py — Verification status aggregator and
optional commercial EDA report correlation importer.

Commercial correlation supports genuine user-supplied summary reports from:
  - Cadence Innovus / Tempus
  - Synopsys ICC2 / Fusion Compiler / PrimeTime
  - Siemens Calibre

Never fabricates commercial reference results and never claims parity without
validated user-imported correlation data.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional


FLOAT_RE = r"[-+]?(?:\d+\.\d+|\d+)(?:[eE][-+]?\d+)?"


def summarize_verification(metrics: Dict[str, Any], *, runtime_health: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    r = metrics.get("routing") or {}
    a = metrics.get("antenna") or {}
    t = metrics.get("timing") or {}
    p = metrics.get("power") or {}
    v = metrics.get("verification") or {}

    stage = metrics.get("stage") or "finish"
    na_reason = f"N/A (not run at stage '{stage}')" if stage != "finish" else "UNAVAILABLE"

    def _status_int(val: Any, name: str) -> Dict[str, Any]:
        if val is None:
            return {"check": name, "status": na_reason, "value": None}
        return {"check": name, "status": "PASS" if val == 0 else "FAIL", "value": int(val)}

    checks: List[Dict[str, Any]] = [
        _status_int(r.get("drt_violations"), "Routing DRC (OpenROAD DRT)"),
        _status_int(a.get("final_antenna_violations"), "Antenna Violations"),
        _status_int(t.get("drv_violator_lines"), "Electrical DRV (slew/cap/fanout)"),
        {
            "check": "Setup Timing (WNS>=0, TNS=0)",
            "status": (
                na_reason
                if t.get("wns_setup_ns") is None
                else ("PASS" if t["wns_setup_ns"] >= 0 and (t.get("tns_setup_ns") is None or t["tns_setup_ns"] >= 0) else "FAIL")
            ),
            "value": t.get("wns_setup_ns"),
        },
        {
            "check": "Hold Timing (WNS>=0, TNS=0)",
            "status": (
                na_reason
                if t.get("wns_hold_ns") is None
                else ("PASS" if t["wns_hold_ns"] >= 0 and (t.get("tns_hold_ns") is None or t["tns_hold_ns"] >= 0) else "FAIL")
            ),
            "value": t.get("wns_hold_ns"),
        },
        {
            "check": "Logical Equivalence",
            "status": v.get("equivalence_status") or ("PASS" if v.get("equivalence_ok") is True else ("FAIL" if v.get("equivalence_ok") is False else "NOT RUN")),
            "value": v.get("equivalence_tool"),
        },
        {
            "check": "LVS (Magic / Netgen)",
            "status": v.get("lvs_status") or "UNAVAILABLE",
            "value": "VLSI netgen-lvs not bundled" if not v.get("lvs_status") else None,
        },
        {
            "check": "Foundry Signoff Qualification",
            "status": "UNSUPPORTED",
            "value": "Open-source pre-silicon flow (not foundry-certified)",
        },
    ]

    pwr_src = p.get("power_source")
    if pwr_src:
        pwr_class = "activity_based_estimate" if ("vcd" in pwr_src.lower() or "saif" in pwr_src.lower()) else "vectorless_estimate"
        pwr_disc = f"Power values are '{pwr_class}' ({pwr_src}) — NOT measured silicon power."
    else:
        pwr_class = "unavailable"
        pwr_disc = f"Power analysis: N/A (not computed at stage '{stage}')."
    return {
        "checks": checks,
        "power_classification": pwr_class,
        "power_disclaimer": pwr_disc,
        "extraction_mode": t.get("extraction_mode") or "N/A",
        "available_runtime_tools": runtime_health or {},
    }


def import_commercial_report(path: Path, tool_name: str) -> Dict[str, Any]:
    """
    Parse a genuine user-provided commercial report (JSON or PrimeTime/Tempus
    plain-text timing summary). Returns explicit None for unparsed fields.
    """
    if not path.is_file():
        raise FileNotFoundError(f"Commercial report not found: {path}")

    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return {"tool": tool_name, "source": str(path), **data}

    txt = path.read_text(encoding="utf-8", errors="replace")

    def _find(pat: str) -> Optional[float]:
        m = re.search(pat, txt, flags=re.IGNORECASE)
        return float(m.group(1)) if m else None

    return {
        "tool": tool_name,
        "source": str(path),
        "wns_setup_ns": _find(rf"(?:setup\s+wns|worst\s+slack\s*\(max\)|wns\s*\(setup\))\s*[:=]?\s*({FLOAT_RE})"),
        "tns_setup_ns": _find(rf"(?:setup\s+tns|tns\s*\(setup\))\s*[:=]?\s*({FLOAT_RE})"),
        "wns_hold_ns": _find(rf"(?:hold\s+wns|worst\s+slack\s*\(min\)|wns\s*\(hold\))\s*[:=]?\s*({FLOAT_RE})"),
        "tns_hold_ns": _find(rf"(?:hold\s+tns|tns\s*\(hold\))\s*[:=]?\s*({FLOAT_RE})"),
        "cell_area_um2": _find(rf"(?:total\s+cell\s+area|design\s+area)\s*[:=]?\s*({FLOAT_RE})"),
        "total_power_w": _find(rf"(?:total\s+power)\s*[:=]?\s*({FLOAT_RE})"),
        "wirelength_um": _find(rf"(?:total\s+wire\s*length|wirelength)\s*[:=]?\s*({FLOAT_RE})"),
        "drc_violations": _find(r"(?:total\s+drc|number\s+of\s+violations)\s*[:=]?\s*(\d+)"),
    }


def correlate_with_commercial(open_metrics: Dict[str, Any], commercial: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Compute exact absolute and relative differences between OpenROAD and imported commercial report."""
    t = open_metrics.get("timing") or {}
    a = open_metrics.get("area") or {}
    p = open_metrics.get("power") or {}
    r = open_metrics.get("routing") or {}

    pairs = [
        ("Setup WNS (ns)", t.get("wns_setup_ns"), commercial.get("wns_setup_ns")),
        ("Setup TNS (ns)", t.get("tns_setup_ns"), commercial.get("tns_setup_ns")),
        ("Hold WNS (ns)", t.get("wns_hold_ns"), commercial.get("wns_hold_ns")),
        ("Hold TNS (ns)", t.get("tns_hold_ns"), commercial.get("tns_hold_ns")),
        ("Std-Cell Area (um2)", a.get("design_area_um2"), commercial.get("cell_area_um2")),
        ("Est. Total Power (W)", p.get("total_power_w"), commercial.get("total_power_w")),
        ("Detailed WL (um)", r.get("detailed_wirelength_um"), commercial.get("wirelength_um")),
        ("DRC Violations", r.get("drt_violations"), commercial.get("drc_violations")),
    ]
    rows: List[Dict[str, Any]] = []
    for name, ov, cv in pairs:
        abs_diff = (float(ov) - float(cv)) if (ov is not None and cv is not None) else None
        rel_pct = ((float(ov) - float(cv)) / abs(float(cv)) * 100.0) if (ov is not None and cv is not None and float(cv) != 0) else None
        rows.append({
            "metric": name,
            "open_source": ov,
            "commercial": cv,
            "abs_diff": round(abs_diff, 6) if abs_diff is not None else None,
            "rel_diff_pct": round(rel_pct, 2) if rel_pct is not None else None,
        })
    return rows
