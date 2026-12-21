# SPDX-License-Identifier: MIT
"""
SiliconClosure/timing/feasibility.py — Unified hard acceptance, feasibility,
and multi-status evaluation engine (v4.0).

Enforces separate engineering statuses so no partial run can masquerade as
a timing-closed or fully verified result:
  - execution_completed
  - timing_improved
  - physically_feasible
  - timing_closed
  - verification_completed
  - all_configured_checks_passed
  - signoff_qualification_unavailable

A timing-closed candidate MUST satisfy:
  - Setup WNS >= 0
  - Setup TNS == 0 (when reported; missing TNS blocks closure in strict mode)
  - Hold WNS  >= 0
  - Hold TNS  == 0 (when reported; missing TNS blocks closure in strict mode)
  - Setup violating endpoints == 0
  - Hold violating endpoints  == 0
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


DEFAULT_MAX_AREA_GROWTH_PCT = 2.0


def _get(d: Dict[str, Any], *keys: str) -> Any:
    cur: Any = d
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


@dataclass
class EvaluationPolicy:
    max_die_area_growth_pct: float = DEFAULT_MAX_AREA_GROWTH_PCT
    max_stdcell_area_growth_pct: Optional[float] = DEFAULT_MAX_AREA_GROWTH_PCT
    max_power_growth_pct: Optional[float] = None
    fixed_footprint: bool = False
    require_spef: bool = False
    require_lvs: bool = False
    require_equivalence: bool = False
    require_zero_unconstrained: bool = False
    require_tns_and_endpoints: bool = True
    tolerance_ns: float = 1e-9


def evaluate_candidate(
    metrics: Dict[str, Any],
    *,
    baseline: Optional[Dict[str, Any]] = None,
    policy: Optional[EvaluationPolicy] = None,
) -> Dict[str, Any]:
    """Evaluate a candidate run against strict v4.0 engineering rules."""
    pol = policy or EvaluationPolicy()
    violations: List[str] = []
    closure_blockers: List[str] = []
    verification_blockers: List[str] = []
    warnings: List[str] = []

    wns_s = _get(metrics, "timing", "wns_setup_ns")
    tns_s = _get(metrics, "timing", "tns_setup_ns")
    wns_h = _get(metrics, "timing", "wns_hold_ns")
    tns_h = _get(metrics, "timing", "tns_hold_ns")
    sv_ep = _get(metrics, "timing", "setup_violation_count")
    hv_ep = _get(metrics, "timing", "hold_violation_count")
    uncon_ep = _get(metrics, "timing", "unconstrained_endpoint_count")
    drc = _get(metrics, "routing", "drt_violations")
    ant = _get(metrics, "antenna", "final_antenna_violations")
    extraction_mode = _get(metrics, "extraction", "mode") or _get(metrics, "timing", "extraction_mode")
    lvs_status = _get(metrics, "verification", "lvs_status")
    eq_status = _get(metrics, "verification", "equivalence_status")
    equiv_ok = _get(metrics, "verification", "equivalence_ok")
    legal = _get(metrics, "placement", "legal")

    # Execution completeness
    execution_completed = wns_s is not None and wns_h is not None and drc is not None

    # Physical feasibility (DRC, antenna, hold, placement legality, area policy)
    if drc is None:
        violations.append("missing_drt_violations")
        verification_blockers.append("missing_drt_violations")
    elif drc > 0:
        violations.append(f"drc_violations={drc}")
        verification_blockers.append(f"drc_violations={drc}")

    if ant is not None and ant > 0:
        violations.append(f"antenna_violations={ant}")
        verification_blockers.append(f"antenna_violations={ant}")

    if legal is False:
        violations.append("illegal_placement")

    if wns_h is None:
        violations.append("missing_wns_hold")
        closure_blockers.append("missing_wns_hold")
    elif wns_h < -pol.tolerance_ns:
        violations.append(f"hold_violation={wns_h:.4f}ns")
        closure_blockers.append(f"hold_violation={wns_h:.4f}ns")

    # Setup timing checks — MUST gate closure AND strict feasibility
    if wns_s is None:
        violations.append("missing_wns_setup")
        closure_blockers.append("missing_wns_setup")
    elif wns_s < -pol.tolerance_ns:
        closure_blockers.append(f"setup_violation={wns_s:.4f}ns")

    if tns_s is None:
        if pol.require_tns_and_endpoints:
            closure_blockers.append("missing_tns_setup")
    elif tns_s < -pol.tolerance_ns:
        closure_blockers.append(f"setup_tns={tns_s:.4f}ns")

    if tns_h is None:
        if pol.require_tns_and_endpoints:
            closure_blockers.append("missing_tns_hold")
    elif tns_h < -pol.tolerance_ns:
        closure_blockers.append(f"hold_tns={tns_h:.4f}ns")

    if sv_ep is not None and sv_ep > 0:
        closure_blockers.append(f"setup_violating_endpoints={sv_ep}")
    if hv_ep is not None and hv_ep > 0:
        closure_blockers.append(f"hold_violating_endpoints={hv_ep}")

    # Baseline policy checks (die area, std-cell area, fixed footprint, power, regression)
    timing_improved = False
    die_area_growth_pct: Optional[float] = None
    stdcell_area_growth_pct: Optional[float] = None
    power_growth_pct: Optional[float] = None
    if baseline is not None:
        b_wns_s = _get(baseline, "timing", "wns_setup_ns")
        b_wns_h = _get(baseline, "timing", "wns_hold_ns")
        if b_wns_s is not None and wns_s is not None:
            timing_improved = (wns_s - b_wns_s) > 0.005  # > 5 ps above noise floor
        if b_wns_h is not None and b_wns_h >= 0 and wns_h is not None and wns_h < 0:
            violations.append("introduced_hold_violation")
        if b_wns_s is not None and b_wns_s >= 0 and wns_s is not None and wns_s < 0:
            violations.append("introduced_setup_violation")

        b_die = _get(baseline, "area", "die_area_um2")
        c_die = _get(metrics, "area", "die_area_um2")
        if b_die and c_die and b_die > 0:
            die_area_growth_pct = round(((c_die - b_die) / b_die) * 100.0, 3)
            if pol.fixed_footprint and abs(c_die - b_die) > 1e-3:
                violations.append(f"fixed_footprint_violated ({c_die:.2f} vs {b_die:.2f} um2)")
            elif die_area_growth_pct > pol.max_die_area_growth_pct:
                warnings.append(
                    f"die_area_growth=+{die_area_growth_pct:.2f}% exceeds {pol.max_die_area_growth_pct:.2f}% policy"
                )

        # Independent standard-cell area growth policy (critical when die area is fixed!)
        b_std = _get(baseline, "area", "design_area_um2")
        c_std = _get(metrics, "area", "design_area_um2")
        if b_std and c_std and b_std > 0:
            stdcell_area_growth_pct = round(((c_std - b_std) / b_std) * 100.0, 3)
            if pol.max_stdcell_area_growth_pct is not None and stdcell_area_growth_pct > pol.max_stdcell_area_growth_pct:
                violations.append(
                    f"stdcell_area_growth=+{stdcell_area_growth_pct:.2f}% exceeds {pol.max_stdcell_area_growth_pct:.2f}% policy"
                )

        b_pwr = _get(baseline, "power", "total_power_w")
        c_pwr = _get(metrics, "power", "total_power_w")
        if b_pwr and c_pwr and b_pwr > 0:
            power_growth_pct = round(((c_pwr - b_pwr) / b_pwr) * 100.0, 3)
            if pol.max_power_growth_pct is not None and power_growth_pct > pol.max_power_growth_pct:
                violations.append(f"power_budget_exceeded (+{power_growth_pct:.2f}% > {pol.max_power_growth_pct:.2f}%)")

    # Optional verification checks
    if pol.require_spef and extraction_mode != "POST_ROUTE_SPEF":
        verification_blockers.append(f"missing_spef_extraction (mode={extraction_mode or 'unknown'})")

    if pol.require_lvs and lvs_status not in ("PASS", "PASSED"):
        verification_blockers.append(f"lvs_not_passed ({lvs_status or 'unavailable'})")

    if equiv_ok is False or eq_status in ("FAIL", "FAILED"):
        violations.append("equivalence_failed")
        verification_blockers.append("equivalence_failed")
    elif pol.require_equivalence and not (equiv_ok is True or eq_status in ("PASS", "PASSED")):
        verification_blockers.append(f"equivalence_not_passed ({eq_status or 'unavailable'})")

    if pol.require_zero_unconstrained:
        if uncon_ep is None:
            verification_blockers.append("missing_unconstrained_endpoint_count")
        elif uncon_ep > 0:
            verification_blockers.append(f"unconstrained_endpoints={uncon_ep}")

    physically_feasible = len(violations) == 0
    timing_closed = physically_feasible and len(closure_blockers) == 0
    verification_completed = execution_completed and len(verification_blockers) == 0
    all_configured_checks_passed = timing_closed and verification_completed and len(warnings) == 0

    all_violations = list(dict.fromkeys(violations + closure_blockers))
    return {
        # Backward-compatible keys used by autonomy-v2/v3 schemas & tests
        "feasible": physically_feasible and (wns_s is not None and wns_s >= -pol.tolerance_ns),
        "physically_feasible": physically_feasible,
        "closed": timing_closed,
        "timing_closed": timing_closed,
        "execution_completed": execution_completed,
        "timing_improved": timing_improved,
        "verification_completed": verification_completed,
        "all_configured_checks_passed": all_configured_checks_passed,
        "signoff_qualification_unavailable": True,  # Open-source pre-silicon flow is not foundry-qualified
        "violations": all_violations,
        "closure_blockers": closure_blockers,
        "verification_blockers": verification_blockers,
        "warnings": warnings,
        "die_area_growth_pct": die_area_growth_pct,
        "stdcell_area_growth_pct": stdcell_area_growth_pct,
        "power_growth_pct": power_growth_pct,
    }
