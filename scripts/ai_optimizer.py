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

from parse_reports import parse_run

try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
    from sklearn.preprocessing import StandardScaler
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False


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


def compute_ppa_score(metrics: Dict[str, Any], baseline: Optional[Dict[str, Any]]) -> float:
    """
    Higher is better. Strongly prioritizes timing closure (setup & hold),
    clean DRC, low congestion, and relative power/area improvement vs baseline.
    """
    t = metrics.get("timing", {})
    p = metrics.get("power", {})
    a = metrics.get("area", {})
    c = metrics.get("congestion", {})
    r = metrics.get("routing", {})

    wns_s = t.get("wns_setup_ns")
    tns_s = t.get("tns_setup_ns")
    wns_h = t.get("wns_hold_ns")
    pwr = p.get("total_power_w")
    area = a.get("design_area_um2")
    ovf = c.get("total_overflow") or 0
    max_use = c.get("max_layer_usage_pct") or 0.0
    drc = r.get("drt_violations") or 0

    if wns_s is None:
        return -1e6

    score = 0.0
    # Timing closure terms (heaviest weight)
    score += 120.0 * min(wns_s, 1.5)  # cap excess slack reward
    if wns_s < 0:
        score -= 200.0 * abs(wns_s)
    if tns_s is not None and tns_s < 0:
        score -= 4.0 * abs(tns_s)
    if wns_h is not None and wns_h < 0:
        score -= 150.0 * abs(wns_h)

    # DRC & congestion penalty
    score -= 25.0 * drc
    score -= 1.5 * ovf
    score -= 0.4 * max(0.0, max_use - 65.0)

    # Relative PPA vs baseline
    if baseline:
        bp = (baseline.get("power") or {}).get("total_power_w")
        ba = (baseline.get("area") or {}).get("design_area_um2")
        if pwr is not None and bp and bp > 0:
            score += 40.0 * ((bp - pwr) / bp)
        if area is not None and ba and ba > 0:
            score += 30.0 * ((ba - area) / ba)

    return round(float(score), 4)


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
    if not HAS_SKLEARN or len(valid) < 4:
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
) -> Dict[str, Any]:
    run_out = work_root / run_id
    run_out.mkdir(parents=True, exist_ok=True)
    log_file = run_out / "orfs_build.log"

    env = os.environ.copy()
    env["FLOW_VARIANT"] = run_id
    env["CLOCK_PERIOD"] = str(clock_period_ns)
    for k, v in params.items():
        env[k] = str(v)

    cmd = ["make", f"DESIGN_CONFIG={config_mk}", "clean_all", "finish"]
    # Clean only this variant, then run full RTL->GDSII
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
            "elapsed_s": elapsed_s,
            "params": params,
            "error_tail": tail,
            "score": None,
            "metrics": {},
        }

    orfs_logs = orfs_flow_dir / "logs" / platform / design / run_id
    orfs_reports = orfs_flow_dir / "reports" / platform / design / run_id
    orfs_results = orfs_flow_dir / "results" / platform / design / run_id

    # Run our custom post-route OpenSTA comprehensive extraction
    sta_dir = run_out / "sta_reports"
    sta_dir.mkdir(parents=True, exist_ok=True)
    odb_file = orfs_results / "6_final.odb"
    sdc_file = orfs_results / "6_final.sdc"
    spef_file = orfs_results / "6_final.spef"

    if odb_file.is_file() and sta_tcl.is_file():
        sta_env = env.copy()
        sta_env["ODB_FILE"] = str(odb_file)
        if not sdc_file.is_file():
            raise RuntimeError(f"Missing final routed SDC file for {run_id}: {sdc_file}")
        sta_env["SDC_FILE"] = str(sdc_file)
        sta_env["SPEF_FILE"] = str(spef_file) if spef_file.is_file() else ""
        if not spef_file.is_file():
            print(f"[ai_optimizer] WARN: Missing SPEF file ({spef_file}); post-route STA will be flagged NO_SPEF.", flush=True)
        sta_env["OUT_DIR"] = str(sta_dir)
        # Collect the typical-corner liberty file (avoid overwriting with multiple corners)
        lib_dir = orfs_flow_dir / "platforms" / platform / "lib"
        if lib_dir.is_dir():
            tt_libs = sorted(str(p) for p in lib_dir.glob("*tt*.lib"))
            libs = tt_libs if tt_libs else sorted(str(p) for p in lib_dir.glob("*.lib"))[:1]
        else:
            libs = []
        sta_env["LIB_FILES"] = " ".join(libs)
        sta_log = run_out / "sta_post_route.log"
        with sta_log.open("w", encoding="utf-8") as sf:
            sta_proc = subprocess.run(["openroad", "-exit", str(sta_tcl)], env=sta_env, stdout=sf, stderr=subprocess.STDOUT)
        if sta_proc.returncode != 0:
            tail = "\n".join(sta_log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:])
            return {
                "run_id": run_id,
                "status": "failed",
                "elapsed_s": elapsed_s,
                "params": params,
                "error_tail": f"post_route_sta.tcl failed (rc={sta_proc.returncode}):\n{tail}",
                "score": None,
                "metrics": {},
            }

    # Copy key ORFS reports/logs for preservation
    if save_artifacts:
        for src_dir, dst_name in [(orfs_logs, "orfs_logs"), (orfs_reports, "orfs_reports")]:
            if src_dir.is_dir():
                dst = run_out / dst_name
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src_dir, dst)
        for art in ["6_final.gds", "6_final.odb", "6_final.def", "6_final.v", "6_final.sdc", "6_final.spef"]:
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
    (run_out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(
        f"[ai_optimizer] OK {run_id} ({elapsed_s}s) | "
        f"WNS_s={metrics['timing'].get('wns_setup_ns')} ns | "
        f"TNS_s={metrics['timing'].get('tns_setup_ns')} ns | "
        f"WNS_h={metrics['timing'].get('wns_hold_ns')} ns | "
        f"Pwr={metrics['power'].get('total_power_w')} W | "
        f"Area={metrics['area'].get('design_area_um2')} um^2 | "
        f"Cells={metrics['synthesis'].get('cell_count')} | "
        f"OVF={metrics['congestion'].get('total_overflow')} | "
        f"MaxUse={metrics['congestion'].get('max_layer_usage_pct')}% | "
        f"DRC={metrics['routing'].get('drt_violations')}",
        flush=True,
    )
    return {
        "run_id": run_id,
        "status": "ok",
        "elapsed_s": elapsed_s,
        "params": params,
        "metrics": metrics,
        "score": None,
        "gds_path": str(run_out / "6_final.gds") if (run_out / "6_final.gds").is_file() else None,
        "odb_path": str(run_out / "6_final.odb") if (run_out / "6_final.odb").is_file() else None,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="AI-assisted ORFS timing closure and PPA optimizer")
    ap.add_argument("--orfs-flow-dir", type=Path, required=True)
    ap.add_argument("--design", required=True)
    ap.add_argument("--platform", default="sky130hd")
    ap.add_argument("--config-mk", type=Path, required=True)
    ap.add_argument("--sta-tcl", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--clock-period", type=float, default=6.5)
    ap.add_argument("--iterations", type=int, default=6, help="Total optimization trials including baseline and seeds")
    ap.add_argument("--base-util", type=int, default=None, help="Override baseline CORE_UTILIZATION")
    ap.add_argument("--base-density", type=float, default=None, help="Override baseline PLACE_DENSITY")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    history: List[Dict[str, Any]] = []

    base_params = dict(BASELINE_PARAMS)
    if args.base_util is not None:
        base_params["CORE_UTILIZATION"] = int(args.base_util)
    if args.base_density is not None:
        base_params["PLACE_DENSITY"] = float(args.base_density)

    # 1. Baseline run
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
    )
    base["strategy"] = "baseline"
    base_metrics = base["metrics"] if base["status"] == "ok" else None
    if base["status"] == "ok":
        base["score"] = compute_ppa_score(base_metrics, base_metrics)
    history.append(base)

    # 2. Seed + Bayesian optimization loop
    for idx in range(1, args.iterations):
        if idx - 1 < len(SEED_CONFIGS):
            params = SEED_CONFIGS[idx - 1]
            strategy = "doe_seed"
        else:
            params, strategy = propose_next_candidate(history, rng)

        run_id = f"iter{idx:02d}_{strategy[:8]}"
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
        )
        res["strategy"] = strategy
        if res["status"] == "ok":
            res["score"] = compute_ppa_score(res["metrics"], base_metrics)
        history.append(res)

        # Save incremental checkpoint
        checkpoint = {
            "design": args.design,
            "platform": args.platform,
            "clock_period_ns": args.clock_period,
            "sklearn_enabled": HAS_SKLEARN,
            "history": history,
        }
        (args.out_dir / "optimization_history.json").write_text(
            json.dumps(checkpoint, indent=2), encoding="utf-8"
        )

    valid = [h for h in history if h["status"] == "ok" and h.get("score") is not None]
    if not valid:
        print("[ai_optimizer] FATAL: No successful EDA runs completed.", file=sys.stderr)
        sys.exit(1)

    # Prefer timing-closed & DRC-clean runs first; never label violating runs as closed
    def _is_closed(h: Dict[str, Any]) -> bool:
        m = h.get("metrics") or {}
        t = m.get("timing") or {}
        r = m.get("routing") or {}
        return (
            t.get("wns_setup_ns") is not None and t["wns_setup_ns"] >= 0
            and (t.get("tns_setup_ns") is None or t["tns_setup_ns"] >= 0)
            and t.get("wns_hold_ns") is not None and t["wns_hold_ns"] >= 0
            and r.get("drt_violations") == 0
        )

    closed_runs = [h for h in valid if _is_closed(h)]
    best = max(closed_runs, key=lambda h: h["score"]) if closed_runs else max(valid, key=lambda h: h["score"])
    best_is_closed = bool(closed_runs)
    pareto = compute_pareto_frontier(history)
    importance = compute_feature_importance(history)

    summary = {
        "design": args.design,
        "platform": args.platform,
        "clock_period_ns": args.clock_period,
        "sklearn_enabled": HAS_SKLEARN,
        "baseline_run_id": base["run_id"],
        "best_run_id": best["run_id"],
        "best_timing_closed": best_is_closed,
        "pareto_run_ids": pareto,
        "feature_importance": importance,
        "total_runs": len(history),
        "successful_runs": len(valid),
        "history": history,
    }
    summary_path = args.out_dir / "optimization_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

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

    print(f"\n[ai_optimizer] DONE! Baseline={base['run_id']} (score={base.get('score')}) | Best={best['run_id']} (score={best.get('score')})", flush=True)
    print(f"[ai_optimizer] Pareto frontier: {pareto}", flush=True)
    print(f"[ai_optimizer] Saved {summary_path}", flush=True)


if __name__ == "__main__":
    main()
