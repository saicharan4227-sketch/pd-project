#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
pareto.py — Feasibility-first ranking and multi-objective Pareto front extraction.

Hard constraints (infeasible runs are NEVER ranked as winners):
  - routing.drt_violations == 0
  - antenna.final_antenna_violations == 0 (when reported)
  - timing.wns_hold_ns >= 0
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple


def evaluate_run_feasibility(metrics: Dict[str, Any]) -> Dict[str, Any]:
    violations: List[str] = []
    timing = metrics.get("timing") or {}
    routing = metrics.get("routing") or {}
    antenna = metrics.get("antenna") or {}

    drc = routing.get("drt_violations")
    if drc is None:
        violations.append("missing_drt_violations")
    elif drc > 0:
        violations.append(f"drt_violations={drc}")

    ant = antenna.get("final_antenna_violations")
    if ant is not None and ant > 0:
        violations.append(f"antenna_violations={ant}")

    wns_h = timing.get("wns_hold_ns")
    if wns_h is None:
        violations.append("missing_wns_hold")
    elif wns_h < 0:
        violations.append(f"hold_violation={wns_h:.4f}ns")

    wns_s = timing.get("wns_setup_ns")
    tns_s = timing.get("tns_setup_ns")
    tns_h = timing.get("tns_hold_ns")
    sv_ep = timing.get("setup_violation_count")
    hv_ep = timing.get("hold_violation_count")

    if wns_s is None:
        violations.append("missing_wns_setup")
    elif wns_s < 0:
        violations.append(f"setup_violation={wns_s:.4f}ns")
    if tns_s is not None and tns_s < 0:
        violations.append(f"setup_tns={tns_s:.4f}ns")
    if tns_h is not None and tns_h < 0:
        violations.append(f"hold_tns={tns_h:.4f}ns")
    if sv_ep is not None and sv_ep > 0:
        violations.append(f"setup_violating_endpoints={sv_ep}")
    if hv_ep is not None and hv_ep > 0:
        violations.append(f"hold_violating_endpoints={hv_ep}")

    physically_feasible = not any(
        v.startswith(("missing_drt", "drc_violations", "antenna_violations", "missing_wns_hold", "hold_violation"))
        for v in violations
    )
    feasible = len(violations) == 0
    closed = feasible
    return {
        "feasible": feasible,
        "physically_feasible": physically_feasible,
        "closed": closed,
        "timing_closed": closed,
        "violations": violations,
    }


def objective_vector(metrics: Dict[str, Any]) -> Optional[Tuple[float, float, float, float]]:
    """
    Minimization vector:
      (effective_clock_period_ns, die_area_um2, est_total_power_w, detailed_wirelength_um)
    Returns None if any required objective is unavailable.
    """
    t = metrics.get("timing") or {}
    a = metrics.get("area") or {}
    p = metrics.get("power") or {}
    r = metrics.get("routing") or {}

    eff = t.get("effective_period_ns")
    if eff is None:
        clk = metrics.get("clock_period_ns")
        wns = t.get("wns_setup_ns")
        if clk is not None and wns is not None:
            eff = float(clk) - float(wns)
    die = a.get("die_area_um2")
    if die is None:
        die = a.get("design_area_um2")
    pwr = p.get("total_power_w")
    wl = r.get("detailed_wirelength_um")
    if None in (eff, die, pwr, wl):
        return None
    return (float(eff), float(die), float(pwr), float(wl))


def dominates(a: Tuple[float, ...], b: Tuple[float, ...]) -> bool:
    """True if minimization vector a dominates b (<= in all, < in at least one)."""
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def compute_pareto_front(runs: List[Dict[str, Any]]) -> List[str]:
    """Computes Pareto front strictly over FEASIBLE runs (never includes infeasible runs)."""
    feasible_pts: List[Tuple[str, Tuple[float, float, float, float]]] = []
    for r in runs:
        if r.get("status") != "ok":
            continue
        m = r.get("metrics") or {}
        if not evaluate_run_feasibility(m)["feasible"]:
            continue
        vec = objective_vector(m)
        if vec is not None:
            feasible_pts.append((r["run_id"], vec))

    frontier: List[str] = []
    for rid, vec in feasible_pts:
        if not any(dominates(other_vec, vec) for other_id, other_vec in feasible_pts if other_id != rid):
            frontier.append(rid)
    return frontier


def rank_runs(runs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Deterministic feasibility-first ranking:
      1. Timing-closed feasible runs (closed=True)
      2. Feasible runs not yet setup-closed (feasible=True, closed=False)
      3. Infeasible runs (NEVER ranked above any feasible run!)
    Within each tier: smaller effective_period_ns (higher Fmax), then smaller
    die_area_um2, then smaller est_total_power_w.
    """
    def sort_key(r: Dict[str, Any]) -> Tuple[int, float, float, float]:
        if r.get("status") != "ok":
            return (3, 1e18, 1e18, 1e18)
        m = r.get("metrics") or {}
        feas = evaluate_run_feasibility(m)
        if feas["closed"]:
            tier = 0
        elif feas["feasible"]:
            tier = 1
        else:
            tier = 2
        vec = objective_vector(m)
        if vec is None:
            return (tier, 1e12, 1e12, 1e12)
        return (tier, vec[0], vec[1], vec[2])

    return sorted(runs, key=sort_key)
