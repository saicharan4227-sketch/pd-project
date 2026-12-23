#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
ai_optimizer.py
AI-Assisted Timing Closure & PPA Optimization Framework for OpenROAD-flow-scripts.

Methodology:
  1. Executes a REAL baseline RTL-to-GDSII run using ORFS + Yosys + OpenROAD + OpenSTA.
  2. Runs a small initial space-filling DOE seed batch to calibrate the surrogate model.
  3. Trains a Gaussian Process surrogate model (with Matérn kernel; falls back to
     RandomForestRegressor if needed) on ACTUAL measured PPA metrics:
       - Setup WNS / TNS (ns)
       - Hold WNS / TNS (ns)
       - Total Estimated Power (W)
       - Design Area (um^2)
       - Global Route Overflow & Peak Layer Usage (%)
       - Detailed Route DRC count
  4. Selects subsequent physical-design knob vectors maximizing Expected Improvement
     (EI) over the multi-objective PPA reward function.
  5. Extracts the Pareto-optimal frontier and prints feature-importance insights.

Every single metric recorded in `optimization_history.json` comes from an actual
OpenROAD/OpenSTA run executed during the session.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from parse_reports import parse_run, validate_metrics_defensive
from verify.equiv_check import run_yosys_equivalence
from verify.physical_checks import build_verification_summary

try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
    from sklearn.preprocessing import StandardScaler
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

DEFAULT_TRIALS = 24
DEFAULT_MAX_DIE_GROWTH_PCT = 5.0
DEFAULT_MAX_UTILIZATION_PCT = 75.0
MIN_RUNS_FOR_FEATURE_IMPORTANCE = 20


# Physical design knob search space for sky130hd ORFS
SEARCH_SPACE: List[Dict[str, Any]] = [
    {"name": "CORE_UTILIZATION", "type": "int", "low": 30, "high": 58},
    {"name": "PLACE_DENSITY", "type": "float", "low": 0.48, "high": 0.78},
    {"name": "TNS_END_PERCENT", "type": "int", "low": 50, "high": 100},
    {"name": "SETUP_SLACK_MARGIN", "type": "float", "low": 0.0, "high": 0.35},
    {"name": "HOLD_SLACK_MARGIN", "type": "float", "low": 0.0, "high": 0.25},
    {"name": "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT", "type": "int", "low": 0, "high": 3},
    {"name": "CTS_CLUSTER_SIZE", "type": "int", "low": 16, "high": 48},
    {"name": "ROUTING_LAYER_ADJUSTMENT", "type": "float", "low": 0.15, "high": 0.45},
    {"name": "ABC_AREA", "type": "int", "low": 0, "high": 1},
]

# Conservative baseline configuration
BASELINE_PARAMS: Dict[str, Any] = {
    "CORE_UTILIZATION": 50,
    "PLACE_DENSITY": 0.72,
    "TNS_END_PERCENT": 50,
    "SETUP_SLACK_MARGIN": 0.0,
    "HOLD_SLACK_MARGIN": 0.0,
    "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 0,
    "CTS_CLUSTER_SIZE": 30,
    "ROUTING_LAYER_ADJUSTMENT": 0.30,
    "ABC_AREA": 0,
}

# Expert-seeded initial DOE configs (diverse PPA trade-offs)
SEED_CONFIGS: List[Dict[str, Any]] = [
    {
        "CORE_UTILIZATION": 38,
        "PLACE_DENSITY": 0.56,
        "TNS_END_PERCENT": 100,
        "SETUP_SLACK_MARGIN": 0.15,
        "HOLD_SLACK_MARGIN": 0.10,
        "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
        "CTS_CLUSTER_SIZE": 24,
        "ROUTING_LAYER_ADJUSTMENT": 0.20,
        "ABC_AREA": 0,
    },
    {
        "CORE_UTILIZATION": 44,
        "PLACE_DENSITY": 0.62,
        "TNS_END_PERCENT": 100,
        "SETUP_SLACK_MARGIN": 0.25,
        "HOLD_SLACK_MARGIN": 0.15,
        "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 1,
        "CTS_CLUSTER_SIZE": 20,
        "ROUTING_LAYER_ADJUSTMENT": 0.25,
        "ABC_AREA": 0,
    },
    {
        "CORE_UTILIZATION": 35,
        "PLACE_DENSITY": 0.52,
        "TNS_END_PERCENT": 85,
        "SETUP_SLACK_MARGIN": 0.10,
        "HOLD_SLACK_MARGIN": 0.12,
        "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
        "CTS_CLUSTER_SIZE": 32,
        "ROUTING_LAYER_ADJUSTMENT": 0.18,
        "ABC_AREA": 1,
    },
]


def encode_params(params: Dict[str, Any]) -> np.ndarray:
    vec = []
    for spec in SEARCH_SPACE:
        v = float(params[spec["name"]])
        lo, hi = float(spec["low"]), float(spec["high"])
        vec.append((v - lo) / (hi - lo) if hi > lo else 0.0)
    return np.array(vec, dtype=float)


def decode_params(vec: np.ndarray) -> Dict[str, Any]:
    params: Dict[str, Any] = {}
    for spec, u in zip(SEARCH_SPACE, vec):
        u_clip = float(np.clip(u, 0.0, 1.0))
        val = spec["low"] + u_clip * (spec["high"] - spec["low"])
        if spec["type"] == "int":
            params[spec["name"]] = int(round(val))
        else:
            params[spec["name"]] = round(float(val), 3)
    # Keep PLACE_DENSITY physically consistent with CORE_UTILIZATION
    min_density = round(min(0.85, (params["CORE_UTILIZATION"] / 100.0) + 0.10), 3)
    if params["PLACE_DENSITY"] < min_density:
        params["PLACE_DENSITY"] = min_density
    return params


def normal_pdf(z: np.ndarray) -> np.ndarray:
    return np.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def normal_cdf(z: np.ndarray) -> np.ndarray:
    return 0.5 * (1.0 + np.vectorize(math.erf)(z / math.sqrt(2.0)))


def compute_ppa_score_breakdown(
    metrics: Dict[str, Any],
    baseline: Optional[Dict[str, Any]],
    *,
    max_die_growth_pct: float = DEFAULT_MAX_DIE_GROWTH_PCT,
    allow_die_growth: bool = False,
    max_utilization_pct: float = DEFAULT_MAX_UTILIZATION_PCT,
) -> Dict[str, Any]:
    """
    Explainable multi-objective PPA reward function (higher is better).

    Returns exact additive term breakdown, hard-constraint feasibility flag,
    and rejection_reasons so winning-trial selection is fully auditable.
    Die-area growth > max_die_growth_pct (default 5.0%) or utilization >
    max_utilization_pct (default 75.0%) marks the candidate infeasible and
    applies a heavy penalty unless allow_die_growth=True.
    """
    t = metrics.get("timing") or {}
    p = metrics.get("power") or {}
    a = metrics.get("area") or {}
    c = metrics.get("congestion") or {}
    r = metrics.get("routing") or {}
    ant = metrics.get("antenna") or {}

    wns_s = t.get("wns_setup_ns")
    tns_s = t.get("tns_setup_ns")
    wns_h = t.get("wns_hold_ns")
    tns_h = t.get("tns_hold_ns")
    pwr = p.get("total_power_w")
    std_area = a.get("design_area_um2")
    die_area = a.get("die_area_um2")
    util_pct = a.get("utilization_pct")
    ovf = c.get("total_overflow")
    max_use = c.get("max_layer_usage_pct")
    drc = r.get("drt_violations")
    ant_final = ant.get("final_antenna_violations")

    rejection_reasons: List[str] = []
    if wns_s is None or tns_s is None or wns_h is None or tns_h is None:
        missing = [
            k for k, v in (
                ("wns_setup_ns", wns_s),
                ("tns_setup_ns", tns_s),
                ("wns_hold_ns", wns_h),
                ("tns_hold_ns", tns_h),
            )
            if v is None
        ]
        rejection_reasons.append(f"missing_timing_metrics:{','.join(missing)}")
        return {
            "total_score": -1e6,
            "feasible": False,
            "timing_closed": False,
            "die_growth_pct": None,
            "rejection_reasons": rejection_reasons,
            "terms": {},
        }

    terms: Dict[str, float] = {}
    terms["timing_setup_wns"] = round(120.0 * min(float(wns_s), 1.5), 4)
    terms["timing_setup_viol"] = round(-200.0 * abs(float(wns_s)), 4) if wns_s < 0 else 0.0
    terms["timing_setup_tns"] = round(-4.0 * abs(float(tns_s)), 4) if tns_s < 0 else 0.0
    terms["timing_hold_wns"] = round(-150.0 * abs(float(wns_h)), 4) if wns_h < 0 else 0.0
    terms["timing_hold_tns"] = round(-4.0 * abs(float(tns_h)), 4) if tns_h < 0 else 0.0
    terms["drc_penalty"] = round(-25.0 * float(drc), 4) if drc is not None else -500.0
    terms["antenna_penalty"] = round(-10.0 * float(ant_final), 4) if ant_final is not None and ant_final > 0 else 0.0
    terms["overflow_penalty"] = round(-1.5 * float(ovf), 4) if ovf is not None else 0.0
    terms["usage_penalty"] = round(-0.4 * max(0.0, float(max_use) - 65.0), 4) if max_use is not None else 0.0

    # Hard timing / DRC / utilization / die-growth constraints
    if wns_s < 0:
        rejection_reasons.append(f"setup_wns_negative:{wns_s:.4f}ns")
    if tns_s < 0:
        rejection_reasons.append(f"setup_tns_negative:{tns_s:.4f}ns")
    if wns_h < 0:
        rejection_reasons.append(f"hold_wns_negative:{wns_h:.4f}ns")
    if tns_h < 0:
        rejection_reasons.append(f"hold_tns_negative:{tns_h:.4f}ns")
    if drc is None:
        rejection_reasons.append("missing_drt_violations")
    elif drc > 0:
        rejection_reasons.append(f"drt_violations:{drc}")
    if ant_final is not None and ant_final > 0:
        rejection_reasons.append(f"antenna_violations:{ant_final}")
    if util_pct is not None and util_pct > max_utilization_pct:
        rejection_reasons.append(f"max_utilization_exceeded:{util_pct:.2f}%>{max_utilization_pct:.1f}%")

    die_growth_pct: Optional[float] = None
    die_growth_penalty = 0.0
    util_penalty = -120.0 if (util_pct is not None and util_pct > max_utilization_pct) else 0.0
    power_delta = 0.0
    area_delta = 0.0

    if baseline:
        bp = (baseline.get("power") or {}).get("total_power_w")
        ba_std = (baseline.get("area") or {}).get("design_area_um2")
        ba_die = (baseline.get("area") or {}).get("die_area_um2")
        if pwr is not None and bp and bp > 0:
            power_delta = 40.0 * ((float(bp) - float(pwr)) / float(bp))
        if std_area is not None and ba_std and ba_std > 0:
            area_delta = 30.0 * ((float(ba_std) - float(std_area)) / float(ba_std))
        if die_area is not None and ba_die and ba_die > 0:
            die_growth_pct = round(((float(die_area) - float(ba_die)) / float(ba_die)) * 100.0, 2)
            if not allow_die_growth and die_growth_pct > max_die_growth_pct:
                excess = die_growth_pct - max_die_growth_pct
                die_growth_penalty = -(250.0 + 10.0 * excess)
                rejection_reasons.append(
                    f"die_area_growth_exceeded:+{die_growth_pct:.2f}%>{max_die_growth_pct:.1f}%"
                )

    terms["die_growth_penalty"] = round(die_growth_penalty, 4)
    terms["utilization_penalty"] = round(util_penalty, 4)
    terms["power_delta"] = round(power_delta, 4)
    terms["area_delta"] = round(area_delta, 4)

    total = round(sum(terms.values()), 4)
    timing_closed = (wns_s >= 0 and tns_s >= 0 and wns_h >= 0 and tns_h >= 0 and drc == 0)
    feasible = len(rejection_reasons) == 0
    return {
        "total_score": total,
        "feasible": feasible,
        "timing_closed": timing_closed,
        "die_growth_pct": die_growth_pct,
        "constraints": {
            "max_die_growth_pct": max_die_growth_pct,
            "allow_die_growth": allow_die_growth,
            "max_utilization_pct": max_utilization_pct,
        },
        "rejection_reasons": rejection_reasons,
        "terms": terms,
    }


def compute_ppa_score(
    metrics: Dict[str, Any],
    baseline: Optional[Dict[str, Any]],
    *,
    max_die_growth_pct: float = DEFAULT_MAX_DIE_GROWTH_PCT,
    allow_die_growth: bool = False,
    max_utilization_pct: float = DEFAULT_MAX_UTILIZATION_PCT,
) -> float:
    """Scalar wrapper returning total_score from compute_ppa_score_breakdown()."""
    return float(
        compute_ppa_score_breakdown(
            metrics,
            baseline,
            max_die_growth_pct=max_die_growth_pct,
            allow_die_growth=allow_die_growth,
            max_utilization_pct=max_utilization_pct,
        )["total_score"]
    )


def propose_rule_based_candidate(step: int, max_die_growth_pct: float = DEFAULT_MAX_DIE_GROWTH_PCT) -> Dict[str, Any]:
    """
    Simple deterministic engineering rule-based baseline: sweeps CORE_UTILIZATION
    inside a die-growth-conscious band (respecting baseline headroom) while
    toggling ABC_AREA and keeping TNS_END_PERCENT=100.
    """
    base_util = float(BASELINE_PARAMS["CORE_UTILIZATION"])
    # Approximate lower util bound for <= max_die_growth_pct (area ~ 1/util)
    min_util_for_die = int(math.ceil(base_util / (1.0 + max(0.0, max_die_growth_pct) / 100.0)))
    lo = max(30, min(int(base_util), min_util_for_die))
    hi = 58
    frac = (step % 10) / 9.0
    util = int(round(hi - frac * (hi - lo)))
    density = round(min(0.78, max(0.48, (util / 100.0) + 0.14)), 3)
    return {
        "CORE_UTILIZATION": util,
        "PLACE_DENSITY": density,
        "TNS_END_PERCENT": 100,
        "SETUP_SLACK_MARGIN": 0.05 if step % 2 == 0 else 0.15,
        "HOLD_SLACK_MARGIN": 0.05,
        "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 1 if util <= 48 else 0,
        "CTS_CLUSTER_SIZE": 24 if (step // 5) % 2 == 0 else 32,
        "ROUTING_LAYER_ADJUSTMENT": 0.25,
        "ABC_AREA": 1 if (step // 10) % 2 == 1 else 0,
    }


def check_trial_gate(
    metrics: Dict[str, Any],
    *,
    equiv_rtl_to_synth: Optional[Dict[str, Any]] = None,
    equiv_synth_to_final: Optional[Dict[str, Any]] = None,
    require_equiv: bool = True,
    allow_unproven_rtl_equiv: bool = False,
) -> Tuple[bool, Optional[str], str]:
    """
    Fail-fast gate for every trial.
    Returns (passed, failure_stage, reason).
    Never returns passed=True when key metrics are null or equivalence fails!
    """
    t = metrics.get("timing") or {}
    a = metrics.get("area") or {}
    r = metrics.get("routing") or {}
    required_nulls = []
    for label, val in [
        ("timing.wns_setup_ns", t.get("wns_setup_ns")),
        ("timing.tns_setup_ns", t.get("tns_setup_ns")),
        ("timing.wns_hold_ns", t.get("wns_hold_ns")),
        ("timing.tns_hold_ns", t.get("tns_hold_ns")),
        ("area.design_area_um2", a.get("design_area_um2")),
        ("routing.drt_violations", r.get("drt_violations")),
    ]:
        if val is None:
            required_nulls.append(label)
    if required_nulls:
        return False, "metrics_gate", f"Key metrics null/missing: {', '.join(required_nulls)}"

    ok_schema, s_errs = validate_metrics_defensive(metrics, stage="finish")
    if not ok_schema:
        return False, "schema_gate", f"Schema validation failed: {'; '.join(s_errs[:3])}"

    if require_equiv:
        for stage_lbl, eq in [
            ("equiv_rtl_to_synth", equiv_rtl_to_synth),
            ("equiv_synth_to_final", equiv_synth_to_final),
        ]:
            if eq is None:
                return False, stage_lbl, "Equivalence gate blocked success (NOT_EXECUTED): not run"
            st = eq.get("status")
            dt = eq.get("detail")
            if st == "PASS":
                continue
            # Optional bounded-SAT exception ONLY for rtl_to_synth on large multipliers:
            # UNPROVEN is still honestly recorded as UNPROVEN (never PASS!), while FAIL/ERROR always blocks.
            if stage_lbl == "equiv_rtl_to_synth" and allow_unproven_rtl_equiv and st == "UNPROVEN":
                continue
            return False, stage_lbl, f"Equivalence gate blocked success ({st}): {dt}"

    return True, None, "ok"


def aggregate_strategy_stats(history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregates mean/std/median/feasible rate per strategy across seeds."""
    by_strat: Dict[str, List[Dict[str, Any]]] = {}
    for h in history:
        st = str(h.get("strategy_group") or h.get("strategy") or "unknown")
        by_strat.setdefault(st, []).append(h)

    summary: Dict[str, Any] = {}
    for st, items in by_strat.items():
        ok_items = [x for x in items if x.get("status") == "ok" and x.get("score") is not None]
        # Per-seed best score
        by_seed: Dict[int, List[Dict[str, Any]]] = {}
        for x in ok_items:
            by_seed.setdefault(int(x.get("seed", 0)), []).append(x)
        seed_best_scores = [max(v, key=lambda r: r["score"])["score"] for v in by_seed.values()]
        seed_best_wns = [
            max(v, key=lambda r: r["score"])["metrics"]["timing"]["wns_setup_ns"]
            for v in by_seed.values()
            if v and (max(v, key=lambda r: r["score"]).get("metrics") or {}).get("timing", {}).get("wns_setup_ns") is not None
        ]
        feasible_cnt = sum(1 for x in ok_items if (x.get("score_breakdown") or {}).get("feasible"))

        def _ms(vals: List[float]) -> Dict[str, Optional[float]]:
            if not vals:
                return {"n": 0, "mean": None, "std": None, "best": None}
            arr = np.array(vals, dtype=float)
            return {
                "n": int(len(arr)),
                "mean": round(float(np.mean(arr)), 4),
                "std": round(float(np.std(arr, ddof=1)), 4) if len(arr) > 1 else 0.0,
                "best": round(float(np.max(arr)), 4),
            }

        summary[st] = {
            "total_trials": len(items),
            "successful_trials": len(ok_items),
            "feasible_trials": feasible_cnt,
            "seeds": sorted(by_seed.keys()),
            "best_score_across_seeds": _ms(seed_best_scores),
            "best_wns_ns_across_seeds": _ms(seed_best_wns),
        }
    return summary


def build_explainability_report(
    best: Dict[str, Any],
    baseline: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """Dumps exact knob vector, delta vs baseline, and score breakdown for winning trial."""
    bm = (baseline or {}).get("metrics") or {}
    om = best.get("metrics") or {}
    bt, ot = bm.get("timing") or {}, om.get("timing") or {}
    ba, oa = bm.get("area") or {}, om.get("area") or {}
    bp, op = bm.get("power") or {}, om.get("power") or {}
    b_wns = bt.get("wns_setup_ns")
    o_wns = ot.get("wns_setup_ns")
    crosses_zero = (b_wns is not None and o_wns is not None and (b_wns < 0 <= o_wns or o_wns < 0 <= b_wns))
    return {
        "winning_run_id": best.get("run_id"),
        "winning_strategy": best.get("strategy"),
        "seed": best.get("seed"),
        "exact_knob_vector": dict(best.get("params") or {}),
        "score_breakdown": best.get("score_breakdown") or {},
        "absolute_deltas_vs_baseline": {
            "setup_wns_delta_ns": round(o_wns - b_wns, 4) if (b_wns is not None and o_wns is not None) else None,
            "setup_wns_crosses_zero": crosses_zero,
            "setup_tns_delta_ns": (
                round(ot["tns_setup_ns"] - bt["tns_setup_ns"], 4)
                if (bt.get("tns_setup_ns") is not None and ot.get("tns_setup_ns") is not None)
                else None
            ),
            "die_area_delta_um2": (
                round(oa["die_area_um2"] - ba["die_area_um2"], 2)
                if (ba.get("die_area_um2") is not None and oa.get("die_area_um2") is not None)
                else None
            ),
            "die_area_growth_pct": (
                round(((oa["die_area_um2"] - ba["die_area_um2"]) / ba["die_area_um2"]) * 100.0, 2)
                if (ba.get("die_area_um2") and oa.get("die_area_um2") is not None and ba["die_area_um2"] > 0)
                else None
            ),
            "est_power_delta_mw": (
                round((op["total_power_w"] - bp["total_power_w"]) * 1e3, 4)
                if (bp.get("total_power_w") is not None and op.get("total_power_w") is not None)
                else None
            ),
            "power_note": "Pre-silicon OpenSTA vectorless estimate only — NOT measured silicon power.",
        },
    }


def propose_next_candidate(
    history: List[Dict[str, Any]],
    rng: np.random.Generator,
    n_candidates: int = 1024,
) -> Tuple[Dict[str, Any], str]:
    valid = [h for h in history if h.get("status") == "ok" and h.get("score") is not None]
    if not HAS_SKLEARN or len(valid) < 3:
        # Random space-filling exploration
        vec = rng.random(len(SEARCH_SPACE))
        return decode_params(vec), "random_exploration"

    X = np.vstack([encode_params(h["params"]) for h in valid])
    y = np.array([h["score"] for h in valid], dtype=float)
    best_y = float(np.max(y))

    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    # Candidate pool in unit hypercube
    C = rng.random((n_candidates, len(SEARCH_SPACE)))
    # Filter duplicates too close to existing runs
    dists = np.min(np.linalg.norm(C[:, None, :] - X[None, :, :], axis=2), axis=1)
    keep = dists > 0.08
    if np.any(keep):
        C = C[keep]
    Cs = scaler.transform(C)

    try:
        kernel = ConstantKernel(1.0, (1e-2, 1e2)) * Matern(length_scale=1.0, nu=2.5) + WhiteKernel(noise_level=1e-2)
        gp = GaussianProcessRegressor(kernel=kernel, normalize_y=True, n_restarts_optimizer=3, random_state=42)
        gp.fit(Xs, y)
        mu, sigma = gp.predict(Cs, return_std=True)
        sigma = np.maximum(sigma, 1e-6)
        xi = 0.01 * max(1.0, abs(best_y))
        imp = mu - best_y - xi
        z = imp / sigma
        ei = imp * normal_cdf(z) + sigma * normal_pdf(z)
        idx = int(np.argmax(ei))
        return decode_params(C[idx]), "gaussian_process_ei"
    except Exception as exc:
        print(f"[ai_optimizer] GP fit failed ({type(exc).__name__}: {exc}); falling back to RandomForest UCB.", flush=True)
        rf = RandomForestRegressor(n_estimators=100, random_state=42)
        rf.fit(Xs, y)
        preds = np.stack([t.predict(Cs) for t in rf.estimators_], axis=0)
        mu = preds.mean(axis=0)
        sigma = np.maximum(preds.std(axis=0), 1e-6)
        ucb = mu + 0.5 * sigma
        idx = int(np.argmax(ucb))
        return decode_params(C[idx]), "random_forest_ucb"


def compute_feature_importance(history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    valid = [h for h in history if h.get("status") == "ok" and h.get("score") is not None]
    if not HAS_SKLEARN or len(valid) < MIN_RUNS_FOR_FEATURE_IMPORTANCE:
        return []
    X = np.vstack([encode_params(h["params"]) for h in valid])
    y = np.array([h["score"] for h in valid], dtype=float)
    rf = RandomForestRegressor(n_estimators=150, random_state=42)
    rf.fit(X, y)
    items = [
        {"knob": spec["name"], "importance": round(float(imp), 4)}
        for spec, imp in zip(SEARCH_SPACE, rf.feature_importances_)
    ]
    items.sort(key=lambda d: d["importance"], reverse=True)
    return items


def compute_pareto_frontier(history: List[Dict[str, Any]]) -> List[str]:
    """Returns run_ids on the non-dominated frontier strictly over FEASIBLE closed runs."""
    valid = []
    for h in history:
        if h.get("status") != "ok":
            continue
        m = h.get("metrics") or {}
        t = m.get("timing") or {}
        r = m.get("routing") or {}
        ant = m.get("antenna") or {}
        wns_s = t.get("wns_setup_ns")
        wns_h = t.get("wns_hold_ns")
        drc = r.get("drt_violations")
        fav = ant.get("final_antenna_violations")
        if wns_s is None or wns_s < 0 or wns_h is None or wns_h < 0 or drc is None or drc > 0:
            continue
        if fav is not None and fav > 0:
            continue
        valid.append(h)
    frontier: List[str] = []
    for a in valid:
        at = a["metrics"].get("timing", {})
        ap = a["metrics"].get("power", {})
        aa = a["metrics"].get("area", {})
        aw, apo, aar = at.get("wns_setup_ns"), ap.get("total_power_w"), aa.get("design_area_um2")
        if None in (aw, apo, aar):
            continue
        dominated = False
        for b in valid:
            if b["run_id"] == a["run_id"]:
                continue
            bt = b["metrics"].get("timing", {})
            bp = b["metrics"].get("power", {})
            ba = b["metrics"].get("area", {})
            bw, bpo, bar = bt.get("wns_setup_ns"), bp.get("total_power_w"), ba.get("design_area_um2")
            if None in (bw, bpo, bar):
                continue
            if (bw >= aw and bpo <= apo and bar <= aar) and (bw > aw or bpo < apo or bar < aar):
                dominated = True
                break
        if not dominated:
            frontier.append(a["run_id"])
    return frontier


def run_orfs_flow(
    orfs_flow_dir: Path,
    design: str,
    platform: str,
    config_mk: Path,
    run_id: str,
    params: Dict[str, Any],
    clock_period_ns: float,
    work_root: Path,
    sta_tcl: Path,
    save_artifacts: bool = True,
    rtl_files: Optional[List[Path]] = None,
    require_equiv: bool = True,
    allow_unproven_rtl_equiv: bool = False,
    rtl_equiv_cache: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    run_out = work_root / run_id
    run_out.mkdir(parents=True, exist_ok=True)
    log_file = run_out / "orfs_build.log"

    env = os.environ.copy()
    env["FLOW_VARIANT"] = run_id
    env["CLOCK_PERIOD"] = str(clock_period_ns)
    for k, v in params.items():
        env[k] = str(v)

    t0 = time.time()
    print(f"\n[ai_optimizer] === Running {design} / {run_id} ===", flush=True)
    print(f"[ai_optimizer] Params: {json.dumps(params)}", flush=True)

    clean_cmd = ["make", f"DESIGN_CONFIG={config_mk}", "clean_all"]
    clean_proc = subprocess.run(clean_cmd, cwd=orfs_flow_dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if clean_proc.returncode != 0:
        print(f"[ai_optimizer] WARN: clean_all returned {clean_proc.returncode} for {run_id}", flush=True)

    run_cmd = ["make", f"DESIGN_CONFIG={config_mk}"]
    with log_file.open("w", encoding="utf-8") as lf:
        proc = subprocess.run(run_cmd, cwd=orfs_flow_dir, env=env, stdout=lf, stderr=subprocess.STDOUT)
    elapsed_s = round(time.time() - t0, 2)

    if proc.returncode != 0:
        print(f"[ai_optimizer] ERROR: ORFS failed for {run_id} (rc={proc.returncode}, {elapsed_s}s). Check {log_file}")
        tail = "\n".join(log_file.read_text(encoding="utf-8", errors="replace").splitlines()[-30:])
        print(tail)
        return {
            "run_id": run_id,
            "status": "failed",
            "failure_stage": "orfs_flow",
            "failure_reason": f"make returned rc={proc.returncode}",
            "elapsed_s": elapsed_s,
            "params": params,
            "error_tail": tail,
            "score": None,
            "score_breakdown": None,
            "metrics": {},
        }

    orfs_logs = orfs_flow_dir / "logs" / platform / design / run_id
    orfs_reports = orfs_flow_dir / "reports" / platform / design / run_id
    orfs_results = orfs_flow_dir / "results" / platform / design / run_id

    # Fail-fast artifact check before STA
    synth_netlist = orfs_results / "1_2_yosys.v"
    final_netlist = orfs_results / "6_final.v"
    odb_file = orfs_results / "6_final.odb"
    sdc_file = orfs_results / "6_final.sdc"
    spef_file = orfs_results / "6_final.spef"
    missing_arts = [
        name for name, path in [
            ("1_2_yosys.v", synth_netlist),
            ("6_final.odb", odb_file),
            ("6_final.sdc", sdc_file),
            ("6_final.v", final_netlist),
        ]
        if not path.is_file()
    ]
    if missing_arts:
        return {
            "run_id": run_id,
            "status": "failed",
            "failure_stage": "artifact_gate",
            "failure_reason": f"Missing required ORFS stage outputs: {', '.join(missing_arts)}",
            "elapsed_s": elapsed_s,
            "params": params,
            "score": None,
            "score_breakdown": None,
            "metrics": {},
        }

    # Collect typical-corner Liberty files for STA & equivalence
    lib_dir = orfs_flow_dir / "platforms" / platform / "lib"
    if lib_dir.is_dir():
        tt_lib_paths = sorted(lib_dir.glob("*tt*.lib"))
        if not tt_lib_paths:
            tt_lib_paths = sorted(lib_dir.glob("*.lib"))[:1]
    else:
        tt_lib_paths = []
    libs = [str(p) for p in tt_lib_paths]

    # Run post-route OpenSTA comprehensive extraction
    sta_dir = run_out / "sta_reports"
    sta_dir.mkdir(parents=True, exist_ok=True)
    if sta_tcl.is_file():
        sta_env = env.copy()
        sta_env["ODB_FILE"] = str(odb_file)
        sta_env["SDC_FILE"] = str(sdc_file)
        sta_env["SPEF_FILE"] = str(spef_file) if spef_file.is_file() else ""
        if not spef_file.is_file():
            print(f"[ai_optimizer] WARN: Missing SPEF file ({spef_file}); post-route STA will be flagged NO_SPEF.", flush=True)
        sta_env["OUT_DIR"] = str(sta_dir)
        sta_env["LIB_FILES"] = " ".join(libs)
        sta_log = run_out / "sta_post_route.log"
        with sta_log.open("w", encoding="utf-8") as sf:
            sta_proc = subprocess.run(["openroad", "-exit", str(sta_tcl)], env=sta_env, stdout=sf, stderr=subprocess.STDOUT)
        if sta_proc.returncode != 0:
            tail = "\n".join(sta_log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:])
            return {
                "run_id": run_id,
                "status": "failed",
                "failure_stage": "post_route_sta",
                "failure_reason": f"post_route_sta.tcl failed (rc={sta_proc.returncode})",
                "elapsed_s": elapsed_s,
                "params": params,
                "error_tail": tail,
                "score": None,
                "score_breakdown": None,
                "metrics": {},
            }

    # Formal / structural equivalence checks (Yosys Liberty SAT)
    eq_dir = run_out / "equivalence"
    eq_dir.mkdir(parents=True, exist_ok=True)
    discovered_rtl = rtl_files or sorted((orfs_flow_dir / "designs" / "src" / design).glob("*.v"))
    eq_r2s: Optional[Dict[str, Any]] = None
    eq_s2f: Optional[Dict[str, Any]] = None
    if require_equiv:
        import hashlib
        synth_sha = hashlib.sha256(synth_netlist.read_bytes()).hexdigest()
        if rtl_equiv_cache is not None and synth_sha in rtl_equiv_cache:
            eq_r2s = {**rtl_equiv_cache[synth_sha], "cached_by_synth_sha256": synth_sha[:12]}
        else:
            eq_r2s = run_yosys_equivalence(
                gold_files=discovered_rtl,
                gate_file=synth_netlist,
                top_module=design,
                liberty_files=tt_lib_paths,
                mode="rtl_to_synth",
                gold_is_gate_netlist=False,
                timeout_s=360,
                log_path=eq_dir / "rtl_to_synth.log",
            )
            if rtl_equiv_cache is not None:
                rtl_equiv_cache[synth_sha] = dict(eq_r2s)
        eq_s2f = run_yosys_equivalence(
            gold_files=[synth_netlist],
            gate_file=final_netlist,
            top_module=design,
            liberty_files=tt_lib_paths,
            mode="synth_to_final",
            gold_is_gate_netlist=True,
            timeout_s=360,
            log_path=eq_dir / "synth_to_final.log",
        )

    # Copy key ORFS reports/logs for preservation
    if save_artifacts:
        for src_dir, dst_name in [(orfs_logs, "orfs_logs"), (orfs_reports, "orfs_reports")]:
            if src_dir.is_dir():
                dst = run_out / dst_name
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src_dir, dst)
        for art in ["1_2_yosys.v", "6_final.gds", "6_final.odb", "6_final.def", "6_final.v", "6_final.sdc", "6_final.spef"]:
            src = orfs_results / art
            if src.is_file():
                shutil.copy2(src, run_out / art)

    metrics = parse_run(
        run_dir=run_out,
        orfs_logs_dir=orfs_logs,
        orfs_reports_dir=orfs_reports,
        sta_dir=sta_dir,
        design=design,
        run_id=run_id,
        params=params,
        clock_period_ns=clock_period_ns,
    )
    metrics["verification"] = build_verification_summary(
        metrics,
        equiv_rtl_to_synth=eq_r2s,
        equiv_synth_to_final=eq_s2f,
    )

    gate_ok, fail_stage, fail_reason = check_trial_gate(
        metrics,
        equiv_rtl_to_synth=eq_r2s,
        equiv_synth_to_final=eq_s2f,
        require_equiv=require_equiv,
        allow_unproven_rtl_equiv=allow_unproven_rtl_equiv,
    )
    (run_out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    if not gate_ok:
        print(f"[ai_optimizer] GATE FAIL {run_id} @ {fail_stage}: {fail_reason}", flush=True)
        return {
            "run_id": run_id,
            "status": "failed",
            "failure_stage": fail_stage,
            "failure_reason": fail_reason,
            "elapsed_s": elapsed_s,
            "params": params,
            "metrics": metrics,
            "score": None,
            "score_breakdown": None,
            "gds_path": str(run_out / "6_final.gds") if (run_out / "6_final.gds").is_file() else None,
            "odb_path": str(run_out / "6_final.odb") if (run_out / "6_final.odb").is_file() else None,
        }

    r2s_lbl = (eq_r2s or {}).get("status", "NOT_EXECUTED")
    s2f_lbl = (eq_s2f or {}).get("status", "NOT_EXECUTED")
    print(
        f"[ai_optimizer] OK {run_id} ({elapsed_s}s) | "
        f"WNS_s={metrics['timing'].get('wns_setup_ns')} ns | "
        f"TNS_s={metrics['timing'].get('tns_setup_ns')} ns | "
        f"WNS_h={metrics['timing'].get('wns_hold_ns')} ns | "
        f"Pwr={metrics['power'].get('total_power_w')} W (est) | "
        f"StdArea={metrics['area'].get('design_area_um2')} um^2 | "
        f"DieArea={metrics['area'].get('die_area_um2')} um^2 | "
        f"Cells={metrics['synthesis'].get('cell_count')} | "
        f"OVF={metrics['congestion'].get('total_overflow')} | "
        f"DRC={metrics['routing'].get('drt_violations')} | "
        f"Equiv(r2s={r2s_lbl},s2f={s2f_lbl})",
        flush=True,
    )
    return {
        "run_id": run_id,
        "status": "ok",
        "elapsed_s": elapsed_s,
        "params": params,
        "metrics": metrics,
        "score": None,
        "score_breakdown": None,
        "gds_path": str(run_out / "6_final.gds") if (run_out / "6_final.gds").is_file() else None,
        "odb_path": str(run_out / "6_final.odb") if (run_out / "6_final.odb").is_file() else None,
    }


def _persist_trial_json(out_dir: Path, trial: Dict[str, Any]) -> None:
    trials_dir = out_dir / "trials"
    trials_dir.mkdir(parents=True, exist_ok=True)
    (trials_dir / f"{trial['run_id']}.json").write_text(json.dumps(trial, indent=2), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="AI-assisted ORFS timing closure and PPA optimizer")
    ap.add_argument("--orfs-flow-dir", type=Path, required=True)
    ap.add_argument("--design", required=True)
    ap.add_argument("--platform", default="sky130hd")
    ap.add_argument("--config-mk", type=Path, required=True)
    ap.add_argument("--sta-tcl", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--clock-period", type=float, default=6.5)
    ap.add_argument("--iterations", "--trials", dest="iterations", type=int, default=DEFAULT_TRIALS,
                    help="Total optimization trials per strategy/seed including baseline (default: 24)")
    ap.add_argument("--base-util", type=int, default=None, help="Override baseline CORE_UTILIZATION")
    ap.add_argument("--base-density", type=float, default=None, help="Override baseline PLACE_DENSITY")
    ap.add_argument("--seed", type=int, default=42, help="Single random seed (overridden if --seeds provided)")
    ap.add_argument("--seeds", type=str, default=None, help="Comma-separated seeds for multi-seed runs, e.g. 42,101,202")
    ap.add_argument("--strategy", choices=["gp_ei", "random", "rule_based", "default", "compare_all"], default="gp_ei",
                    help="Optimizer strategy or 'compare_all' for budget-matched comparison")
    ap.add_argument("--max-die-growth-pct", type=float, default=DEFAULT_MAX_DIE_GROWTH_PCT,
                    help="Hard constraint on die area growth vs baseline (default: 5.0%%)")
    ap.add_argument("--allow-die-growth", action="store_true",
                    help="Opt in to unrestricted die area growth (disables hard >5%% penalty/rejection)")
    ap.add_argument("--max-utilization-pct", type=float, default=DEFAULT_MAX_UTILIZATION_PCT,
                    help="Hard constraint on post-route core utilization (default: 75.0%%)")
    ap.add_argument("--skip-equiv", action="store_true",
                    help="Explicitly skip Yosys equivalence gating (debug only; marks equiv NOT_EXECUTED)")
    ap.add_argument("--allow-unproven-rtl-equiv", action="store_true",
                    help="Allow bounded-SAT UNPROVEN (NOT FAIL/ERROR) on rtl_to_synth for large multiplier designs; synth_to_final still requires strict PASS")
    ap.add_argument("--rtl-files", nargs="*", type=Path, default=None,
                    help="Explicit RTL Verilog files for rtl_to_synth equivalence check")
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    seeds = [int(s.strip()) for s in args.seeds.split(",") if s.strip()] if args.seeds else [args.seed]
    strategies = ["default", "random", "rule_based", "gp_ei"] if args.strategy == "compare_all" else [args.strategy]
    require_equiv = not args.skip_equiv
    rtl_equiv_cache: Dict[str, Dict[str, Any]] = {}
    history: List[Dict[str, Any]] = []

    base_params = dict(BASELINE_PARAMS)
    if args.base_util is not None:
        base_params["CORE_UTILIZATION"] = int(args.base_util)
    if args.base_density is not None:
        base_params["PLACE_DENSITY"] = float(args.base_density)

    # 1. Single shared baseline run
    base = run_orfs_flow(
        orfs_flow_dir=args.orfs_flow_dir,
        design=args.design,
        platform=args.platform,
        config_mk=args.config_mk,
        run_id="iter00_baseline",
        params=base_params,
        clock_period_ns=args.clock_period,
        work_root=args.out_dir,
        sta_tcl=args.sta_tcl,
        rtl_files=args.rtl_files,
        require_equiv=require_equiv,
        allow_unproven_rtl_equiv=args.allow_unproven_rtl_equiv,
        rtl_equiv_cache=rtl_equiv_cache,
    )
    base["strategy"] = "baseline"
    base["strategy_group"] = "default"
    base["seed"] = seeds[0]
    base_metrics = base["metrics"] if base["status"] == "ok" else None
    if base["status"] == "ok":
        bd = compute_ppa_score_breakdown(
            base_metrics,
            base_metrics,
            max_die_growth_pct=args.max_die_growth_pct,
            allow_die_growth=args.allow_die_growth,
            max_utilization_pct=args.max_utilization_pct,
        )
        base["score"] = bd["total_score"]
        base["score_breakdown"] = bd
        base["metrics"]["score_breakdown"] = bd
    history.append(base)
    _persist_trial_json(args.out_dir, base)

    # Fail-fast if baseline itself fails ORFS/STA/schema/equiv — never burn 19 trials with no baseline!
    if base["status"] != "ok":
        print(
            f"[ai_optimizer] FATAL: Baseline {base['run_id']} failed at "
            f"stage={base.get('failure_stage')}: {base.get('failure_reason')}. "
            "Aborting sweep immediately to save CI runtime.",
            file=sys.stderr,
            flush=True,
        )
        checkpoint = {
            "schema_version": "1.1",
            "design": args.design,
            "platform": args.platform,
            "clock_period_ns": args.clock_period,
            "sklearn_enabled": HAS_SKLEARN,
            "strategies": strategies,
            "seeds": seeds,
            "trials_per_seed": args.iterations,
            "baseline_failed": True,
            "history": history,
        }
        (args.out_dir / "optimization_history.json").write_text(
            json.dumps(checkpoint, indent=2), encoding="utf-8"
        )
        sys.exit(2)

    # 2. Multi-strategy / multi-seed loop under identical evaluation budget
    for strat_name in strategies:
        if strat_name == "default":
            continue  # baseline already evaluated once
        for seed in seeds:
            rng = np.random.default_rng(seed)
            strat_history: List[Dict[str, Any]] = [base]
            for idx in range(1, args.iterations):
                if strat_name == "random":
                    params = decode_params(rng.random(len(SEARCH_SPACE)))
                    strategy_label = "random"
                elif strat_name == "rule_based":
                    params = propose_rule_based_candidate(idx - 1, max_die_growth_pct=args.max_die_growth_pct)
                    strategy_label = "rule_based"
                else:
                    if idx - 1 < len(SEED_CONFIGS):
                        params = SEED_CONFIGS[idx - 1]
                        strategy_label = "doe_seed"
                    else:
                        params, strategy_label = propose_next_candidate(strat_history, rng)

                prefix = f"{strat_name}_s{seed}_" if (len(strategies) > 1 or len(seeds) > 1) else ""
                run_id = f"{prefix}iter{idx:02d}_{strategy_label[:8]}"
                res = run_orfs_flow(
                    orfs_flow_dir=args.orfs_flow_dir,
                    design=args.design,
                    platform=args.platform,
                    config_mk=args.config_mk,
                    run_id=run_id,
                    params=params,
                    clock_period_ns=args.clock_period,
                    work_root=args.out_dir,
                    sta_tcl=args.sta_tcl,
                    rtl_files=args.rtl_files,
                    require_equiv=require_equiv,
                    allow_unproven_rtl_equiv=args.allow_unproven_rtl_equiv,
                    rtl_equiv_cache=rtl_equiv_cache,
                )
                res["strategy"] = strategy_label
                res["strategy_group"] = strat_name
                res["seed"] = seed
                if res["status"] == "ok":
                    bd = compute_ppa_score_breakdown(
                        res["metrics"],
                        base_metrics,
                        max_die_growth_pct=args.max_die_growth_pct,
                        allow_die_growth=args.allow_die_growth,
                        max_utilization_pct=args.max_utilization_pct,
                    )
                    res["score"] = bd["total_score"]
                    res["score_breakdown"] = bd
                    res["metrics"]["score_breakdown"] = bd
                history.append(res)
                strat_history.append(res)
                _persist_trial_json(args.out_dir, res)

                checkpoint = {
                    "schema_version": "1.1",
                    "design": args.design,
                    "platform": args.platform,
                    "clock_period_ns": args.clock_period,
                    "sklearn_enabled": HAS_SKLEARN,
                    "strategies": strategies,
                    "seeds": seeds,
                    "trials_per_seed": args.iterations,
                    "constraints": {
                        "max_die_growth_pct": args.max_die_growth_pct,
                        "allow_die_growth": args.allow_die_growth,
                        "max_utilization_pct": args.max_utilization_pct,
                        "require_equiv": require_equiv,
                    },
                    "history": history,
                }
                (args.out_dir / "optimization_history.json").write_text(
                    json.dumps(checkpoint, indent=2), encoding="utf-8"
                )

    valid = [h for h in history if h["status"] == "ok" and h.get("score") is not None]
    if not valid:
        print("[ai_optimizer] FATAL: No successful gated EDA runs completed.", file=sys.stderr)
        sys.exit(1)

    feasible_runs = [h for h in valid if (h.get("score_breakdown") or {}).get("feasible")]
    closed_runs = [h for h in valid if (h.get("score_breakdown") or {}).get("timing_closed")]
    if feasible_runs:
        best = max(feasible_runs, key=lambda h: h["score"])
    elif closed_runs:
        best = max(closed_runs, key=lambda h: h["score"])
    else:
        best = max(valid, key=lambda h: h["score"])

    best_is_closed = bool((best.get("score_breakdown") or {}).get("timing_closed"))
    best_is_feasible = bool((best.get("score_breakdown") or {}).get("feasible"))
    pareto = compute_pareto_frontier(history)
    importance = compute_feature_importance(history)
    strat_stats = aggregate_strategy_stats(history)
    explain = build_explainability_report(best, base)

    summary = {
        "schema_version": "1.1",
        "design": args.design,
        "platform": args.platform,
        "clock_period_ns": args.clock_period,
        "sklearn_enabled": HAS_SKLEARN,
        "strategies": strategies,
        "seeds": seeds,
        "trials_per_seed": args.iterations,
        "constraints": {
            "max_die_growth_pct": args.max_die_growth_pct,
            "allow_die_growth": args.allow_die_growth,
            "max_utilization_pct": args.max_utilization_pct,
            "require_equiv": require_equiv,
        },
        "baseline_run_id": base["run_id"],
        "best_run_id": best["run_id"],
        "best_timing_closed": best_is_closed,
        "best_feasible": best_is_feasible,
        "pareto_run_ids": pareto,
        "feature_importance": importance,
        "feature_importance_note": (
            f"Computed on n={len(valid)} valid runs."
            if len(valid) >= MIN_RUNS_FOR_FEATURE_IMPORTANCE
            else f"Suppressed: n={len(valid)} < {MIN_RUNS_FOR_FEATURE_IMPORTANCE} required valid runs."
        ),
        "strategy_comparison": strat_stats,
        "winning_trial_explainability": explain,
        "total_runs": len(history),
        "successful_runs": len(valid),
        "feasible_runs": len(feasible_runs),
        "history": history,
    }
    summary_path = args.out_dir / "optimization_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (args.out_dir / "winning_explainability.json").write_text(json.dumps(explain, indent=2), encoding="utf-8")

    # Copy best GDS/ODB/reports shortcuts
    for ext in ["6_final.gds", "6_final.odb", "6_final.v", "6_final.spef", "6_final.sdc", "metrics.json"]:
        src = args.out_dir / best["run_id"] / ext
        if src.is_file():
            shutil.copy2(src, args.out_dir / f"best_{ext}")
    best_sta = args.out_dir / best["run_id"] / "sta_reports"
    if best_sta.is_dir():
        dst_sta = args.out_dir / "best_sta_reports"
        if dst_sta.exists():
            shutil.rmtree(dst_sta)
        shutil.copytree(best_sta, dst_sta)
    for log_name in ["5_1_grt.log", "5_2_route.log", "6_report.log"]:
        best_log = args.out_dir / best["run_id"] / "orfs_logs" / log_name
        if best_log.is_file():
            shutil.copy2(best_log, args.out_dir / f"best_{log_name}")

    print(
        f"\n[ai_optimizer] DONE! Baseline={base['run_id']} (score={base.get('score')}) | "
        f"Best={best['run_id']} (score={best.get('score')}, feasible={best_is_feasible}, closed={best_is_closed})",
        flush=True,
    )
    print(f"[ai_optimizer] Winning knobs: {json.dumps(explain['exact_knob_vector'])}", flush=True)
    print(f"[ai_optimizer] Pareto frontier: {pareto}", flush=True)
    print(f"[ai_optimizer] Saved {summary_path}", flush=True)


if __name__ == "__main__":
    main()
