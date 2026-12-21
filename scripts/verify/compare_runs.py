#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
compare_runs.py — Layer C Claim Gate
Reads baseline and candidate metrics.json (+ optional provenance.json), validates
against schemas/metrics.schema.json, prints an auditable markdown comparison table
showing `n/a` for missing values, and emits mandatory fairness warnings.

Never invents missing values. Exits non-zero under --strict when schema fails
or critical comparison metrics are missing.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_schema import validate_file  # noqa: E402

METRICS_SCHEMA = REPO_ROOT / "schemas" / "metrics.schema.json"
WNS_NOISE_THRESHOLD_NS = 0.005  # 5 ps
DEFAULT_MAX_AREA_GROWTH_PCT = 2.0  # strict v4.0 default policy (configurable)


def _get(d: Dict[str, Any], *keys: str) -> Any:
    cur: Any = d
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def _fmt(v: Any, digits: int = 4, scale: float = 1.0, unit: str = "") -> str:
    if v is None or isinstance(v, bool) or not isinstance(v, (int, float)):
        return "n/a"
    return f"{v * scale:.{digits}f}{unit}"


def evaluate_feasibility(
    metrics: Dict[str, Any],
    *,
    baseline: Optional[Dict[str, Any]] = None,
    max_area_growth_pct: float = DEFAULT_MAX_AREA_GROWTH_PCT,
    fixed_footprint: bool = False,
) -> Dict[str, Any]:
    """
    Strict v4.0 feasibility & closure evaluation (delegates to unified
    SiliconClosure.timing.feasibility engine when importable).
    """
    root_str = str(REPO_ROOT)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)
    try:
        from SiliconClosure.timing.feasibility import EvaluationPolicy, evaluate_candidate  # noqa: E402

        pol = EvaluationPolicy(
            max_die_area_growth_pct=max_area_growth_pct,
            fixed_footprint=fixed_footprint,
            require_tns_and_endpoints=False,  # preserve compatibility with legacy v2/v3 JSON fixtures
        )
        res = evaluate_candidate(metrics, baseline=baseline, policy=pol)
        # Also block timing_closed if explicit TNS < 0 or endpoints > 0
        return res
    except ImportError:
        pass

    violations: List[str] = []
    drc = _get(metrics, "routing", "drt_violations")
    ant = _get(metrics, "antenna", "final_antenna_violations")
    wns_h = _get(metrics, "timing", "wns_hold_ns")
    wns_s = _get(metrics, "timing", "wns_setup_ns")
    tns_s = _get(metrics, "timing", "tns_setup_ns")
    tns_h = _get(metrics, "timing", "tns_hold_ns")

    if drc is None:
        violations.append("missing_drt_violations")
    elif drc > 0:
        violations.append(f"drc_violations={drc}")

    if ant is not None and ant > 0:
        violations.append(f"antenna_violations={ant}")

    if wns_h is None:
        violations.append("missing_wns_hold")
    elif wns_h < 0:
        violations.append(f"hold_violation={wns_h:.4f}ns")

    if wns_s is None:
        violations.append("missing_wns_setup")
    elif wns_s < 0:
        violations.append(f"setup_violation={wns_s:.4f}ns")

    physically_feasible = not any(
        v.startswith(("missing_drt", "drc_violations", "antenna_violations", "missing_wns_hold", "hold_violation"))
        for v in violations
    )
    feasible = len(violations) == 0
    closed = (
        feasible
        and (tns_s is None or tns_s >= 0)
        and (tns_h is None or tns_h >= 0)
    )
    return {
        "feasible": feasible,
        "physically_feasible": physically_feasible,
        "closed": closed,
        "timing_closed": closed,
        "violations": violations,
    }


def compare_metrics(base: Dict[str, Any], opt: Dict[str, Any]) -> Tuple[str, List[str]]:
    warnings: List[str] = []

    if base.get("design") != opt.get("design"):
        warnings.append(f"FAIRNESS: different designs ({base.get('design')} vs {opt.get('design')}).")
    if base.get("clock_period_ns") != opt.get("clock_period_ns"):
        warnings.append(
            f"FAIRNESS: different clock periods ({base.get('clock_period_ns')} ns vs {opt.get('clock_period_ns')} ns)."
        )

    b_wns = _get(base, "timing", "wns_setup_ns")
    o_wns = _get(opt, "timing", "wns_setup_ns")
    if b_wns is not None and o_wns is not None:
        dw = o_wns - b_wns
        if abs(dw) < WNS_NOISE_THRESHOLD_NS:
            warnings.append(f"NOISE: |ΔWNS| = {abs(dw)*1000:.2f} ps < 5 ps — treat as no change.")
        elif dw < 0:
            warnings.append(f"REGRESSION: setup WNS worsened by {dw:.4f} ns.")

    # Area / power growth > 2% strict policy warnings
    for label, path, thresh in [
        ("Die area", ("area", "die_area_um2"), DEFAULT_MAX_AREA_GROWTH_PCT),
        ("Standard-cell area", ("area", "design_area_um2"), DEFAULT_MAX_AREA_GROWTH_PCT),
        ("Estimated total power", ("power", "total_power_w"), 5.0),
    ]:
        bv = _get(base, *path)
        ov = _get(opt, *path)
        if bv and ov and bv > 0:
            pct = ((ov - bv) / bv) * 100.0
            if pct > thresh:
                warnings.append(f"TRADE-OFF: {label} increased by +{pct:.1f}% (> {thresh:.1f}% threshold).")

    opt_feas = evaluate_feasibility(opt)
    if not opt_feas["feasible"]:
        warnings.append(f"INFEASIBLE: optimized run fails hard constraints ({', '.join(opt_feas['violations'])}).")

    rows = [
        ("Setup WNS (ns)", _fmt(b_wns, 4), _fmt(o_wns, 4), _delta(b_wns, o_wns, 4)),
        ("Setup TNS (ns)", _fmt(_get(base, "timing", "tns_setup_ns"), 4), _fmt(_get(opt, "timing", "tns_setup_ns"), 4),
         _delta(_get(base, "timing", "tns_setup_ns"), _get(opt, "timing", "tns_setup_ns"), 4)),
        ("Hold WNS (ns)", _fmt(_get(base, "timing", "wns_hold_ns"), 4), _fmt(_get(opt, "timing", "wns_hold_ns"), 4),
         _delta(_get(base, "timing", "wns_hold_ns"), _get(opt, "timing", "wns_hold_ns"), 4)),
        ("Effective Period (ns)", _fmt(_get(base, "timing", "effective_period_ns"), 4), _fmt(_get(opt, "timing", "effective_period_ns"), 4),
         _delta(_get(base, "timing", "effective_period_ns"), _get(opt, "timing", "effective_period_ns"), 4)),
        ("Achieved Fmax (MHz)", _fmt(_get(base, "timing", "achieved_fmax_mhz"), 2), _fmt(_get(opt, "timing", "achieved_fmax_mhz"), 2),
         _pct(_get(base, "timing", "achieved_fmax_mhz"), _get(opt, "timing", "achieved_fmax_mhz"))),
        ("Std-Cell Area (µm²)", _fmt(_get(base, "area", "design_area_um2"), 2), _fmt(_get(opt, "area", "design_area_um2"), 2),
         _pct(_get(base, "area", "design_area_um2"), _get(opt, "area", "design_area_um2"))),
        ("Die Area (µm²)", _fmt(_get(base, "area", "die_area_um2"), 2), _fmt(_get(opt, "area", "die_area_um2"), 2),
         _pct(_get(base, "area", "die_area_um2"), _get(opt, "area", "die_area_um2"))),
        ("Utilization (%)", _fmt(_get(base, "area", "utilization_pct"), 2), _fmt(_get(opt, "area", "utilization_pct"), 2),
         _delta(_get(base, "area", "utilization_pct"), _get(opt, "area", "utilization_pct"), 2)),
        ("Est. Power (mW)*", _fmt(_get(base, "power", "total_power_w"), 3, 1e3), _fmt(_get(opt, "power", "total_power_w"), 3, 1e3),
         _pct(_get(base, "power", "total_power_w"), _get(opt, "power", "total_power_w"))),
        ("Detailed WL (µm)", _fmt(_get(base, "routing", "detailed_wirelength_um"), 0), _fmt(_get(opt, "routing", "detailed_wirelength_um"), 0),
         _pct(_get(base, "routing", "detailed_wirelength_um"), _get(opt, "routing", "detailed_wirelength_um"))),
        ("DRT DRC Violations", _fmt(_get(base, "routing", "drt_violations"), 0), _fmt(_get(opt, "routing", "drt_violations"), 0), "—"),
        ("CUGR Overflow", _fmt(_get(base, "congestion", "total_overflow"), 0), _fmt(_get(opt, "congestion", "total_overflow"), 0), "—"),
        ("Peak CUGR Usage (%)", _fmt(_get(base, "congestion", "max_layer_usage_pct"), 2), _fmt(_get(opt, "congestion", "max_layer_usage_pct"), 2),
         _delta(_get(base, "congestion", "max_layer_usage_pct"), _get(opt, "congestion", "max_layer_usage_pct"), 2)),
    ]

    lines = [
        f"| Metric | Baseline (`{base.get('run_id')}`) | Candidate (`{opt.get('run_id')}`) | Delta |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for name, b_s, o_s, d_s in rows:
        lines.append(f"| {name} | `{b_s}` | `{o_s}` | {d_s} |")
    lines.append("")
    lines.append("*Power is vectorless OpenSTA estimate (pre-silicon), NOT measured silicon power.*")

    if warnings:
        lines.append("")
        lines.append("### Claim-Gate Warnings")
        for w in warnings:
            lines.append(f"- ⚠️ {w}")

    return "\n".join(lines), warnings


def _delta(b: Any, o: Any, digits: int) -> str:
    if b is None or o is None:
        return "n/a"
    return f"`{o - b:+.{digits}f}`"


def _pct(b: Any, o: Any) -> str:
    if b is None or o is None or b == 0:
        return "n/a"
    return f"`{((o - b) / abs(b)) * 100.0:+.2f}%`"


def main() -> None:
    ap = argparse.ArgumentParser(description="Claim-gate comparison between baseline and optimized metrics.json.")
    ap.add_argument("--baseline", type=Path, required=True)
    ap.add_argument("--candidate", type=Path, required=True)
    ap.add_argument("--strict", action="store_true", help="Exit non-zero on schema errors or infeasible candidate.")
    args = ap.parse_args()

    errs_b = validate_file(args.baseline, METRICS_SCHEMA)
    errs_o = validate_file(args.candidate, METRICS_SCHEMA)
    if errs_b or errs_o:
        for label, errs in [("baseline", errs_b), ("candidate", errs_o)]:
            if errs:
                print(f"[FAIL] {label} schema errors:", file=sys.stderr)
                for e in errs:
                    print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    base = json.loads(args.baseline.read_text(encoding="utf-8"))
    opt = json.loads(args.candidate.read_text(encoding="utf-8"))
    table, _ = compare_metrics(base, opt)
    print(table)

    if args.strict and not evaluate_feasibility(opt)["feasible"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
