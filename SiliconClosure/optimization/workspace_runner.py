# SPDX-License-Identifier: MIT
"""
SiliconClosure/optimization/workspace_runner.py — Real EDA PPA Optimization
loop for the dedicated Optimization & Pareto workspace.

Every candidate is executed via actual Docker/ORFS `execute_rtl_to_gds()`.
Supports Start / Pause / Resume / Cancel, Bayesian/RBF-EI candidate selection,
strict rejection of violating candidates, constrained Pareto extraction,
and honest reporting when no candidate improves the baseline.
"""

from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import numpy as np

from SiliconClosure.application.flow_runner import execute_rtl_to_gds
from SiliconClosure.database.store import ProjectStore
from SiliconClosure.optimization.engine import (
    constrained_pareto_select,
    expected_improvement,
    rbf_surrogate_predict,
)
from SiliconClosure.runtime.manager import RuntimeManager
from SiliconClosure.timing.feasibility import EvaluationPolicy


def _encode_cfg(cfg: Dict[str, Any], bounds: Dict[str, tuple[float, float]]) -> np.ndarray:
    vals = []
    for k, (lo, hi) in bounds.items():
        v = float(cfg.get(k, (lo + hi) * 0.5))
        vals.append((v - lo) / (hi - lo) if hi > lo else 0.0)
    return np.clip(np.array(vals, dtype=float), 0.0, 1.0)


def _decode_cfg(vec: np.ndarray, bounds: Dict[str, tuple[float, float]], base: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(base)
    for (k, (lo, hi)), u in zip(bounds.items(), vec):
        val = lo + float(np.clip(u, 0.0, 1.0)) * (hi - lo)
        if k in ("CORE_UTILIZATION", "ABC_AREA", "TNS_END_PERCENT"):
            out[k] = int(round(val))
        else:
            out[k] = round(val, 3)
    # Keep density physically consistent with utilization
    if "CORE_UTILIZATION" in out and "PLACE_DENSITY" in out:
        min_d = round(min(0.85, (out["CORE_UTILIZATION"] / 100.0) + 0.10), 3)
        if out["PLACE_DENSITY"] < min_d:
            out["PLACE_DENSITY"] = min_d
    return out


def _scalar_reward(metrics: Dict[str, Any], objective: str) -> float:
    t = metrics.get("timing") or {}
    a = metrics.get("area") or {}
    p = metrics.get("power") or {}
    r = metrics.get("routing") or {}
    f = metrics.get("feasibility") or {}
    wns = t.get("wns_setup_ns")
    if wns is None:
        return -1e6
    pen = 0.0 if f.get("timing_closed") else -500.0
    if wns < 0:
        pen -= 200.0 * abs(float(wns))
    drc = r.get("drt_violations") or 0
    pen -= 50.0 * drc
    area = float(a.get("design_area_um2") or 1e5)
    pwr = float(p.get("total_power_w") or 0.05) * 1000.0
    if objective == "timing":
        return pen + 100.0 * float(wns) - 0.005 * area - 0.2 * pwr
    if objective == "area":
        return pen - 0.1 * area + 5.0 * float(wns) - 0.2 * pwr
    if objective == "power":
        return pen - 10.0 * pwr + 5.0 * float(wns) - 0.005 * area
    return pen + 25.0 * float(wns) - 0.02 * area - 2.0 * pwr


def run_real_optimization(
    *,
    runtime: RuntimeManager,
    store: Optional[ProjectStore],
    project_id: Optional[str],
    design: str,
    rtl_files: List[Path],
    sdc_file: Optional[Path],
    platform: str,
    clock_period_ns: float,
    base_params: Dict[str, Any],
    iterations: int = 3,
    objective: str = "balanced_ppa",
    max_area_growth_pct: float = 2.0,
    fixed_footprint: bool = False,
    pause_event: Optional[threading.Event] = None,
    cancel_flag: Optional[threading.Event] = None,
    on_line: Optional[Callable[[str], None]] = None,
    on_iteration: Optional[Callable[[Dict[str, Any]], None]] = None,
) -> Dict[str, Any]:
    emit = on_line or (lambda _s: None)
    bounds: Dict[str, tuple[float, float]] = {
        "PLACE_DENSITY": (0.45, 0.78),
        "ABC_AREA": (0.0, 1.0),
        "ROUTING_LAYER_ADJUSTMENT": (0.15, 0.40),
    }
    if not fixed_footprint and not (base_params.get("DIE_AREA") and base_params.get("CORE_AREA")):
        bounds["CORE_UTILIZATION"] = (30.0, 58.0)

    rng = np.random.default_rng(42)
    policy = EvaluationPolicy(
        max_die_area_growth_pct=max_area_growth_pct,
        fixed_footprint=fixed_footprint,
        require_tns_and_endpoints=True,
    )

    runs: List[Dict[str, Any]] = []
    X_obs: List[np.ndarray] = []
    y_obs: List[float] = []
    base_metrics: Optional[Dict[str, Any]] = None

    for idx in range(max(1, iterations)):
        if cancel_flag and cancel_flag.is_set():
            emit(f"[OPT] Cancelled by user before trial {idx}.")
            break
        while pause_event and pause_event.is_set():
            if cancel_flag and cancel_flag.is_set():
                break
            time.sleep(0.25)
        if cancel_flag and cancel_flag.is_set():
            break

        if idx == 0:
            cfg = dict(base_params)
            strat = "baseline"
        elif idx == 1:
            cfg = dict(base_params)
            cfg["ABC_AREA"] = 1
            cfg["PLACE_DENSITY"] = round(max(0.45, float(base_params.get("PLACE_DENSITY", 0.65)) - 0.08), 3)
            strat = "rule_seed"
        else:
            C = rng.random((256, len(bounds)))
            if len(X_obs) >= 2:
                mu, sig = rbf_surrogate_predict(np.vstack(X_obs), np.array(y_obs), C)
                ei = expected_improvement(mu, sig, float(np.max(y_obs)))
                best_vec = C[int(np.argmax(ei))]
                strat = "bayesian_rbf_ei"
            else:
                best_vec = C[0]
                strat = "random_explore"
            cfg = _decode_cfg(best_vec, bounds, base_params)

        emit(f"[OPT] === Trial {idx+1}/{iterations} ({strat}) cfg={json.dumps(cfg)} ===")
        res = execute_rtl_to_gds(
            runtime=runtime,
            store=store,
            project_id=project_id,
            design=design,
            rtl_files=rtl_files,
            sdc_file=sdc_file,
            platform=platform,
            clock_period_ns=clock_period_ns,
            params=cfg,
            label=f"opt{idx:02d}_{strat[:6]}",
            strategy=strat,
            stop_after="finish",
            on_line=emit,
            policy=policy,
        )
        res["strategy"] = strat
        res["trial_index"] = idx
        res["params"] = cfg

        if res["status"] == "ok":
            m = res["metrics"]
            if idx == 0:
                base_metrics = m
            score = _scalar_reward(m, objective)
            res["reward"] = round(score, 4)
            X_obs.append(_encode_cfg(cfg, bounds))
            y_obs.append(score)
        else:
            res["reward"] = None

        runs.append(res)
        if on_iteration:
            on_iteration(res)

    sel = constrained_pareto_select(
        runs,
        baseline=base_metrics,
        policy=policy,
        objective=objective,
    )
    improved = False
    best_closed_id = sel.get("best_closed_run_id")
    if base_metrics and best_closed_id and best_closed_id != runs[0].get("run_id"):
        best_run = next((r for r in runs if r.get("run_id") == best_closed_id), None)
        if best_run and best_run.get("status") == "ok":
            bw = (base_metrics.get("timing") or {}).get("wns_setup_ns")
            cw = (best_run["metrics"].get("timing") or {}).get("wns_setup_ns")
            improved = (bw is not None and cw is not None and (cw - bw) > 0.005)

    return {
        "design": design,
        "platform": platform,
        "clock_period_ns": clock_period_ns,
        "objective": objective,
        "baseline_run_id": runs[0].get("run_id") if runs else None,
        "best_closed_run_id": best_closed_id,
        "improved_over_baseline": improved,
        "pareto_run_ids": sel["pareto_run_ids"],
        "ranked_run_ids": sel["ranked_run_ids"],
        "runs": runs,
    }
