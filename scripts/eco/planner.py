#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
planner.py — Layer B Diagnosis-Driven ECO Action Planner & Rollback Loop.

Maps diagnosed path bottlenecks to OpenROAD Gate Resizer (`repair_timing`)
option sets plus `set_dont_touch` / `set_dont_use` guardrails.
Supports trying >=3 option sets, checking legality & equivalence, and
AUTOMATICALLY rolling back any ECO that worsens timing or breaks area budget.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass
class EcoOptionSet:
    name: str
    cause: str
    repair_timing_flags: Dict[str, Any]
    dont_use_cells: List[str] = field(default_factory=list)
    dont_touch_nets: List[str] = field(default_factory=list)

    def to_tcl_cmd(self) -> str:
        parts = ["repair_timing"]
        for k, v in self.repair_timing_flags.items():
            if isinstance(v, bool):
                if v:
                    parts.append(f"-{k}")
            else:
                parts.append(f"-{k} {v}")
        return " ".join(parts)


@dataclass
class EcoState:
    label: str
    wns_setup_ns: float
    tns_setup_ns: float
    wns_hold_ns: float
    area_um2: float
    legal: bool = True
    equiv_ok: bool = True


def plan_eco_options(diagnosis_counts: Dict[str, int], setup_margin: float = 0.05, hold_margin: float = 0.05) -> List[EcoOptionSet]:
    """
    Produces at least 3 ranked OpenROAD `repair_timing` option sets tailored to
    the dominant timing-violation causes. All flags correspond to documented
    OpenROAD Resizer options (verify against CI OpenROAD version before run).
    """
    options: List[EcoOptionSet] = []
    causes = list(diagnosis_counts.keys())
    primary = causes[0] if causes else "balanced_other"

    if "high_fanout" in diagnosis_counts:
        options.append(EcoOptionSet(
            name="fanout_clone_and_buffer",
            cause="high_fanout",
            repair_timing_flags={
                "setup": True,
                "setup_margin": setup_margin,
                "repair_tns": 100,
                "max_passes": 1000,
                "skip_pin_swap": False,
                "skip_gate_cloning": False,
                "skip_buffering": False,
            },
            dont_use_cells=["*__x0*", "*__dlx*"],
        ))

    if "wire_dominated" in diagnosis_counts:
        options.append(EcoOptionSet(
            name="wire_buffer_and_sizeup",
            cause="wire_dominated",
            repair_timing_flags={
                "setup": True,
                "setup_margin": setup_margin,
                "repair_tns": 80,
                "skip_gate_cloning": True,
                "skip_buffering": False,
                "max_passes": 1000,
            },
        ))

    if "weak_driver" in diagnosis_counts:
        options.append(EcoOptionSet(
            name="driver_upsize_vt_swap",
            cause="weak_driver",
            repair_timing_flags={
                "setup": True,
                "setup_margin": setup_margin,
                "repair_tns": 100,
                "skip_buffering": True,
                "skip_vt_swap": False,
                "max_passes": 1000,
            },
        ))

    # Always include conservative + balanced fallback sets so len(options) >= 3
    if len(options) < 3:
        options.append(EcoOptionSet(
            name="balanced_pin_swap_and_resize",
            cause=primary,
            repair_timing_flags={
                "setup": True,
                "setup_margin": setup_margin,
                "repair_tns": 100,
                "skip_buffering": True,
                "skip_gate_cloning": True,
                "max_passes": 800,
            },
        ))
    if len(options) < 3:
        options.append(EcoOptionSet(
            name="setup_then_hold_guarded",
            cause=primary,
            repair_timing_flags={
                "hold": True,
                "hold_margin": hold_margin,
                "setup_margin": setup_margin,
                "allow_setup_violations": False,
                "repair_tns": 100,
            },
        ))
    if len(options) < 3:
        options.append(EcoOptionSet(
            name="power_recovery_cleanup",
            cause=primary,
            repair_timing_flags={
                "setup": True,
                "recover_power": 50,
                "repair_tns": 50,
                "max_passes": 500,
            },
        ))
    return options


def run_eco_loop(
    initial: EcoState,
    options: List[EcoOptionSet],
    apply_fn: Callable[[EcoOptionSet, EcoState], EcoState],
    max_area_growth_pct: float = 2.0,
    max_no_improve: int = 2,
) -> Dict[str, Any]:
    """
    Executes ECO candidates sequentially with strict rollback:
      - Rejects & rolls back if placement is illegal
      - Rejects & rolls back if equivalence check fails (HARD error flag!)
      - Rejects & rolls back if area exceeds budget (+max_area_growth_pct)
      - Rejects & rolls back if setup WNS or hold WNS regresses
    Stops when WNS_setup >= 0 and WNS_hold >= 0, or after `max_no_improve` stalls.
    """
    best = initial
    max_area = initial.area_um2 * (1.0 + max_area_growth_pct / 100.0)
    stalls = 0
    trace: List[Dict[str, Any]] = []
    equiv_failed = False

    for opt in options:
        if best.wns_setup_ns >= 0.0 and best.wns_hold_ns >= 0.0:
            break
        if stalls >= max_no_improve:
            break

        cand = apply_fn(opt, best)
        action = "accepted"
        reason = "improved_timing"

        if not cand.equiv_ok:
            action, reason = "rollback", "equivalence_check_failed"
            equiv_failed = True
        elif not cand.legal:
            action, reason = "rollback", "illegal_placement"
        elif cand.area_um2 > max_area:
            action, reason = "rollback", f"area_budget_exceeded ({cand.area_um2:.1f} > {max_area:.1f})"
        elif best.wns_hold_ns >= 0.0 and cand.wns_hold_ns < 0.0:
            action, reason = "rollback", "introduced_hold_violation"
        elif cand.wns_hold_ns < 0.0 and cand.wns_hold_ns < best.wns_hold_ns:
            action, reason = "rollback", "hold_regressed"
        elif best.wns_setup_ns >= 0.0 and cand.wns_setup_ns < 0.0:
            action, reason = "rollback", "introduced_setup_violation"
        elif cand.wns_setup_ns < best.wns_setup_ns - 1e-6:
            action, reason = "rollback", "setup_wns_regressed"
        elif abs(cand.wns_setup_ns - best.wns_setup_ns) <= 1e-6 and cand.tns_setup_ns <= best.tns_setup_ns:
            action, reason = "rollback", "no_improvement"

        if action == "accepted":
            best = cand
            stalls = 0
        else:
            stalls += 1

        trace.append({
            "option": opt.name,
            "cause": opt.cause,
            "tcl": opt.to_tcl_cmd(),
            "action": action,
            "reason": reason,
            "candidate_wns_setup_ns": cand.wns_setup_ns,
            "candidate_wns_hold_ns": cand.wns_hold_ns,
            "candidate_area_um2": cand.area_um2,
        })

    return {
        "initial": initial.__dict__,
        "final": best.__dict__,
        "improved": best.wns_setup_ns > initial.wns_setup_ns,
        "equivalence_failed": equiv_failed,
        "trace": trace,
    }
