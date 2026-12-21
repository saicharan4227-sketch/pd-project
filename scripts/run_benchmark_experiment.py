#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
run_benchmark_experiment.py
Executes ONE (design, platform, strategy, seed, budget) experiment cell on ORFS,
records full provenance (`provenance.json`), validates `metrics.json` &
`provenance.json` against JSON schemas (fails loudly!), evaluates feasibility
and Pareto front, and records post-place proxy WNS for successive-halving
rank-correlation analysis.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from parse_reports import parse_run  # noqa: E402
from verify.provenance import capture_provenance, write_provenance  # noqa: E402
from verify.validate_schema import validate_file  # noqa: E402
from optimizer.space import load_search_space, validate_config  # noqa: E402
from optimizer.strategies import build_strategy, spearman_rank_correlation  # noqa: E402
from optimizer.pareto import compute_pareto_front, evaluate_run_feasibility, objective_vector, rank_runs  # noqa: E402

METRICS_SCHEMA = REPO_ROOT / "schemas" / "metrics.schema.json"
PROV_SCHEMA = REPO_ROOT / "schemas" / "provenance.schema.json"


def _extract_proxy_wns_place(orfs_logs: Path) -> Optional[float]:
    for cand in ["3_5_place_dp.log", "3_4_place_resized.log", "3_3_place_gp.log"]:
        fp = orfs_logs / cand
        if not fp.is_file():
            continue
        txt = fp.read_text(encoding="utf-8", errors="replace")
        m = re.findall(r"wns\s+([-+]?(?:\d+\.\d+|\d+))", txt, flags=re.IGNORECASE)
        if m:
            return float(m[-1])
    return None


def _scalar_objective(metrics: Dict[str, Any]) -> float:
    feas = evaluate_run_feasibility(metrics)
    t = metrics.get("timing") or {}
    wns = t.get("wns_setup_ns")
    if wns is None:
        return -1e6
    eff = t.get("effective_period_ns") or (float(metrics["clock_period_ns"]) - float(wns))
    die = (metrics.get("area") or {}).get("die_area_um2") or 1e6
    # Feasibility strictly dominates scalar reward so optimizer avoids infeasible designs
    base = 0.0 if feas["feasible"] else -500.0
    if wns < 0:
        base -= 100.0 * abs(float(wns))
    return round(base - 20.0 * float(eff) - 0.00005 * float(die), 4)


def run_single_trial(
    *,
    orfs_flow_dir: Path,
    design: str,
    platform: str,
    config_mk: Path,
    run_id: str,
    params: Dict[str, Any],
    clock_period_ns: float,
    seed: int,
    strategy_name: str,
    out_dir: Path,
    sta_tcl: Path,
) -> Dict[str, Any]:
    run_out = out_dir / run_id
    run_out.mkdir(parents=True, exist_ok=True)
    log_file = run_out / "orfs_build.log"

    env = os.environ.copy()
    env["FLOW_VARIANT"] = run_id
    env["CLOCK_PERIOD"] = str(clock_period_ns)
    for k, v in params.items():
        env[k] = str(v)

    t0 = time.time()
    clean_proc = subprocess.run(
        ["make", f"DESIGN_CONFIG={config_mk}", "clean_all"],
        cwd=orfs_flow_dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    if clean_proc.returncode != 0:
        print(f"[bench] WARN: clean_all returned rc={clean_proc.returncode} for {run_id}", flush=True)
    with log_file.open("w", encoding="utf-8") as lf:
        proc = subprocess.run(["make", f"DESIGN_CONFIG={config_mk}"], cwd=orfs_flow_dir, env=env, stdout=lf, stderr=subprocess.STDOUT)
    elapsed_s = round(time.time() - t0, 2)

    prov = capture_provenance(
        design=design, platform=platform, clock_period_ns=clock_period_ns,
        random_seed=seed, strategy=strategy_name, config=params,
        repo_root=REPO_ROOT, orfs_dir=orfs_flow_dir.parent,
        extra={"run_id": run_id, "elapsed_s": elapsed_s, "returncode": proc.returncode},
    )
    prov_path = write_provenance(run_out / "provenance.json", prov)
    p_errs = validate_file(prov_path, PROV_SCHEMA)
    if p_errs:
        raise RuntimeError(f"Provenance schema failed for {run_id}: {p_errs}")

    if proc.returncode != 0:
        return {"run_id": run_id, "status": "failed", "elapsed_s": elapsed_s, "params": params, "metrics": {}, "provenance": prov}

    orfs_logs = orfs_flow_dir / "logs" / platform / design / run_id
    orfs_reports = orfs_flow_dir / "reports" / platform / design / run_id
    orfs_results = orfs_flow_dir / "results" / platform / design / run_id
    sta_dir = run_out / "sta_reports"
    sta_dir.mkdir(parents=True, exist_ok=True)

    odb_file = orfs_results / "6_final.odb"
    sdc_file = orfs_results / "6_final.sdc"
    spef_file = orfs_results / "6_final.spef"
    if odb_file.is_file() and sta_tcl.is_file():
        lib_dir = orfs_flow_dir / "platforms" / platform / "lib"
        tt_libs = sorted(str(p) for p in lib_dir.glob("*tt*.lib")) if lib_dir.is_dir() else []
        lib_file = " ".join(tt_libs) if tt_libs else ""
        if not sdc_file.is_file():
            raise RuntimeError(f"Missing routed SDC for {run_id}: {sdc_file}")
        sta_env = env.copy()
        sta_env.update({
            "ODB_FILE": str(odb_file),
            "SDC_FILE": str(sdc_file),
            "SPEF_FILE": str(spef_file) if spef_file.is_file() else "",
            "LIB_FILES": lib_file,
            "OUT_DIR": str(sta_dir),
        })
        with (run_out / "sta_post_route.log").open("w", encoding="utf-8") as sf:
            sta_proc = subprocess.run(["openroad", "-exit", str(sta_tcl)], env=sta_env, stdout=sf, stderr=subprocess.STDOUT)
        if sta_proc.returncode != 0:
            return {
                "run_id": run_id,
                "status": "failed",
                "elapsed_s": elapsed_s,
                "params": params,
                "error": f"post_route_sta.tcl failed with rc={sta_proc.returncode}",
                "metrics": {},
                "provenance": prov,
            }

    metrics = parse_run(
        run_dir=run_out, orfs_logs_dir=orfs_logs, orfs_reports_dir=orfs_reports,
        sta_dir=sta_dir, design=design, run_id=run_id, params=params, clock_period_ns=clock_period_ns,
    )
    metrics["feasibility"] = evaluate_run_feasibility(metrics)
    metrics_path = run_out / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    m_errs = validate_file(metrics_path, METRICS_SCHEMA)
    if m_errs:
        raise RuntimeError(f"Metrics schema failed loudly for {run_id}: {m_errs}")

    proxy_wns = _extract_proxy_wns_place(orfs_logs)
    return {
        "run_id": run_id,
        "status": "ok",
        "elapsed_s": elapsed_s,
        "params": params,
        "proxy_wns_place_ns": proxy_wns,
        "objective": _scalar_objective(metrics),
        "metrics": metrics,
        "provenance": prov,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--orfs-flow-dir", type=Path, required=True)
    ap.add_argument("--design", required=True)
    ap.add_argument("--platform", default="sky130hd")
    ap.add_argument("--config-mk", type=Path, required=True)
    ap.add_argument("--sta-tcl", type=Path, required=True)
    ap.add_argument("--strategy", required=True, choices=["default", "random", "sobol", "gp_ei", "tpe", "successive_halving"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--budget", type=int, default=3)
    ap.add_argument("--clock-period", type=float, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    specs = load_search_space()
    strat = build_strategy(args.strategy, specs, seed=args.seed)
    n_evals = 1 if args.strategy == "default" else args.budget

    runs: List[Dict[str, Any]] = []
    for step in range(n_evals):
        cfg = strat.suggest(step)
        v_errs = validate_config(cfg, specs)
        if v_errs:
            raise ValueError(f"Strategy {args.strategy} produced invalid config: {v_errs}")
        run_id = f"{args.strategy}_s{args.seed}_t{step:02d}"
        print(f"[bench] {args.design}/{args.platform} {run_id} cfg={json.dumps(cfg)}", flush=True)
        res = run_single_trial(
            orfs_flow_dir=args.orfs_flow_dir, design=args.design, platform=args.platform,
            config_mk=args.config_mk, run_id=run_id, params=cfg, clock_period_ns=args.clock_period,
            seed=args.seed, strategy_name=args.strategy, out_dir=args.out_dir, sta_tcl=args.sta_tcl,
        )
        if res["status"] == "ok":
            strat.observe(cfg, res["objective"])
        runs.append(res)

    ranked = rank_runs(runs)
    pareto = compute_pareto_front(runs)
    proxy_pairs = [
        (r["proxy_wns_place_ns"], r["metrics"]["timing"]["wns_setup_ns"])
        for r in runs
        if r["status"] == "ok" and r.get("proxy_wns_place_ns") is not None and r["metrics"]["timing"].get("wns_setup_ns") is not None
    ]
    rho = spearman_rank_correlation([p[0] for p in proxy_pairs], [p[1] for p in proxy_pairs]) if proxy_pairs else None

    summary = {
        "schema_version": "2.0",
        "design": args.design,
        "platform": args.platform,
        "strategy": args.strategy,
        "seed": args.seed,
        "budget": args.budget,
        "clock_period_ns": args.clock_period,
        "best_run_id": ranked[0]["run_id"] if ranked and ranked[0]["status"] == "ok" else None,
        "pareto_run_ids": pareto,
        "proxy_to_final_spearman_rho": rho,
        "runs": runs,
    }
    out_file = args.out_dir / "cell_summary.json"
    out_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[bench] DONE {out_file} | best={summary['best_run_id']} | pareto={pareto} | rho={rho}", flush=True)


if __name__ == "__main__":
    main()
