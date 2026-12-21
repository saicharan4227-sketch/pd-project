#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
ptc/cli.py — Unified Command-Line Interface (`ptc`) for SiliconClosure Studio v4.0.

Subcommands:
  run        Execute a REAL RTL-to-GDSII flow via RuntimeManager (Docker/WSL2/Native)
  optimize   Run multi-trial optimization using real EDA execution & constrained Pareto
  eco        Run post-CTS/post-route ECO with rollback via RuntimeManager
  autoclose  Combined closure loop / exit-code gate:
               0 = timing closed (WNS_setup>=0, TNS=0, WNS_hold>=0, TNS=0, DRC=0, schema ok)
               2 = flow succeeded but timing NOT closed
               3 = flow / tool / missing-runtime / validation error
               4 = claim gate / schema validation failed
  compare    Run Layer C claim gate (compare_runs.py)
  validate   Run JSON Schema validation + claim_audit.py
  report     Generate docs/ABLATION.md from real JSON artifacts
  doctor     Check local/container environment, hardware profile, and EDA tools
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
for p in (str(REPO_ROOT), str(SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from verify.validate_schema import validate_file  # noqa: E402
from verify.compare_runs import compare_metrics, evaluate_feasibility  # noqa: E402
from verify.claim_audit import run_audit  # noqa: E402
from SiliconClosure.runtime.manager import RuntimeManager, detect_system_resources  # noqa: E402
from SiliconClosure.application.flow_runner import execute_rtl_to_gds  # noqa: E402
from SiliconClosure.optimization.engine import constrained_pareto_select  # noqa: E402
from SiliconClosure.timing.feasibility import EvaluationPolicy  # noqa: E402


def cmd_doctor(_args: argparse.Namespace) -> int:
    res = detect_system_resources(REPO_ROOT)
    print(f"[INFO       ] host         : {res.os_name} | {res.cpu_count} CPUs | {res.ram_total_gb} GB RAM ({res.ram_avail_gb} GB avail) | {res.disk_free_gb} GB disk free")
    print(f"[INFO       ] profile      : {res.profile_name} (threads={res.recommended_threads})")
    for w in res.warnings:
        print(f"[WARN       ] resource     : {w}")

    mgr = RuntimeManager()
    health = mgr.probe(deep=True)
    status = "PASS" if health.available else "UNAVAILABLE"
    print(f"[{status:11s}] eda_backend  : {health.backend} ({health.docker_image or health.wsl_distro or 'none'})")
    print(f"[{'PASS' if health.openroad_version != 'unavailable' else 'UNAVAILABLE':11s}] openroad     : {health.openroad_version}")
    print(f"[{'PASS' if health.yosys_version != 'unavailable' else 'UNAVAILABLE':11s}] yosys        : {health.yosys_version}")
    print(f"[{'PASS' if health.klayout_py_available else 'UNAVAILABLE':11s}] klayout_py   : {'available' if health.klayout_py_available else 'unavailable'}")
    print(f"[{'PASS' if health.kepler_formal_available else 'UNAVAILABLE':11s}] kepler_form  : {'available' if health.kepler_formal_available else 'unavailable'}")
    print(f"[{'PASS' if health.iverilog_available else 'UNAVAILABLE':11s}] iverilog     : {'available' if health.iverilog_available else 'unavailable'}")
    print(f"[{'PASS' if health.magic_available else 'UNAVAILABLE':11s}] magic        : {'available' if health.magic_available else 'unavailable'}")
    print(f"[{'PASS' if health.netgen_available else 'UNAVAILABLE':11s}] netgen       : {'available' if health.netgen_available else 'unavailable'}")
    if health.platforms:
        print(f"[INFO       ] platforms    : {', '.join(health.platforms)}")
    for d in health.diagnostics:
        print(f"[INFO       ] runtime_note : {d}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    errs = run_audit(REPO_ROOT)
    if errs:
        print(f"[claim_audit] FAIL ({len(errs)} issues):", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 4
    schema = REPO_ROOT / "schemas" / "metrics.schema.json"
    files = args.files or [
        REPO_ROOT / "verified_outputs/stage1_alu8/metrics.json",
        REPO_ROOT / "verified_outputs/stage2_simd_mac/baseline_metrics.json",
        REPO_ROOT / "verified_outputs/stage2_simd_mac/best_metrics.json",
    ]
    for fp in files:
        if not fp.is_file():
            print(f"[FAIL] missing file: {fp}", file=sys.stderr)
            return 4
        f_errs = validate_file(fp, schema)
        if f_errs:
            print(f"[FAIL] schema errors in {fp}: {f_errs}", file=sys.stderr)
            return 4
        print(f"[OK] {fp}")
    print("[claim_audit] PASS")
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    schema = REPO_ROOT / "schemas" / "metrics.schema.json"
    if validate_file(args.baseline, schema) or validate_file(args.candidate, schema):
        print("[FAIL] schema validation failed", file=sys.stderr)
        return 4
    base = json.loads(args.baseline.read_text(encoding="utf-8"))
    cand = json.loads(args.candidate.read_text(encoding="utf-8"))
    table, _ = compare_metrics(base, cand)
    print(table)
    if args.strict and not evaluate_feasibility(cand, baseline=base, max_area_growth_pct=args.max_area_growth)["feasible"]:
        return 2
    return 0


def evaluate_autoclose_outcome(
    metrics: Optional[Dict[str, Any]],
    *,
    schema_valid: bool = True,
    tool_ok: bool = True,
    decision_log_path: Optional[Path] = None,
) -> int:
    entry: Dict[str, Any] = {
        "ts_utc": datetime.now(timezone.utc).isoformat(),
        "tool_ok": tool_ok,
        "schema_valid": schema_valid,
    }
    if not tool_ok or metrics is None:
        entry["exit_code"] = 3
        entry["reason"] = "flow_or_tool_error"
        rc = 3
    elif not schema_valid:
        entry["exit_code"] = 4
        entry["reason"] = "schema_or_claim_gate_failed"
        rc = 4
    else:
        feas = evaluate_feasibility(metrics)
        entry["feasibility"] = feas
        if feas["closed"]:
            entry["exit_code"] = 0
            entry["reason"] = "closed_post_route_verified"
            rc = 0
        else:
            entry["exit_code"] = 2
            entry["reason"] = "not_closed"
            rc = 2

    if decision_log_path is not None:
        decision_log_path.parent.mkdir(parents=True, exist_ok=True)
        with decision_log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
    return rc


def cmd_run(args: argparse.Namespace) -> int:
    rtl_files = [Path(p) for p in args.rtl]
    if not rtl_files:
        print("[ptc run] ERROR: specify at least one --rtl file.", file=sys.stderr)
        return 3
    params: Dict[str, Any] = {
        "CORE_UTILIZATION": args.util,
        "PLACE_DENSITY": args.density,
        "ABC_AREA": int(args.abc_area),
        "TNS_END_PERCENT": args.tns_end_percent,
    }
    if args.die_area and args.core_area:
        params["DIE_AREA"] = args.die_area
        params["CORE_AREA"] = args.core_area

    mgr = RuntimeManager()
    res = execute_rtl_to_gds(
        runtime=mgr,
        store=None,
        project_id=None,
        design=args.top,
        rtl_files=rtl_files,
        sdc_file=args.sdc,
        platform=args.platform,
        clock_period_ns=args.clock,
        params=params,
        run_dir=args.out_dir,
        label=args.label,
        stop_after=args.stage,
        on_line=lambda s: print(s, flush=True),
    )
    print(f"[ptc run] status={res['status']} exit_code={res['exit_code']} run_dir={res.get('run_dir')}")
    return int(res["exit_code"])


def cmd_optimize(args: argparse.Namespace) -> int:
    rtl_files = [Path(p) for p in args.rtl]
    if not rtl_files:
        print("[ptc optimize] ERROR: specify at least one --rtl file.", file=sys.stderr)
        return 3
    mgr = RuntimeManager()
    health = mgr.probe(deep=True)
    if not health.available:
        print(f"[ptc optimize] UNAVAILABLE: {'; '.join(health.diagnostics)}", file=sys.stderr)
        return 3

    configs: List[Dict[str, Any]] = [
        {"CORE_UTILIZATION": 50, "PLACE_DENSITY": 0.72, "ABC_AREA": 0, "TNS_END_PERCENT": 50},
        {"CORE_UTILIZATION": 45, "PLACE_DENSITY": 0.65, "ABC_AREA": 1, "TNS_END_PERCENT": 100},
        {"CORE_UTILIZATION": 38, "PLACE_DENSITY": 0.56, "ABC_AREA": 1, "TNS_END_PERCENT": 100},
    ][: max(1, args.budget)]

    runs: List[Dict[str, Any]] = []
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for idx, cfg in enumerate(configs):
        if args.fixed_footprint and idx > 0 and runs and runs[0]["status"] == "ok":
            b_area = runs[0]["metrics"].get("area") or {}
            # Reuse baseline DIE_AREA/CORE_AREA if parsed from sta_summary
            if cfg.get("DIE_AREA") is None and b_area.get("die_bbox"):
                cfg["DIE_AREA"] = b_area["die_bbox"]
        r = execute_rtl_to_gds(
            runtime=mgr,
            store=None,
            project_id=None,
            design=args.top,
            rtl_files=rtl_files,
            sdc_file=args.sdc,
            platform=args.platform,
            clock_period_ns=args.clock,
            params=cfg,
            run_dir=args.out_dir / f"trial_{idx:02d}",
            label=f"opt_{idx:02d}",
            strategy="real_opt",
            on_line=lambda s: print(s, flush=True),
        )
        runs.append(r)

    base_metrics = runs[0]["metrics"] if runs and runs[0]["status"] == "ok" else None
    sel = constrained_pareto_select(
        runs,
        baseline=base_metrics,
        policy=EvaluationPolicy(max_die_area_growth_pct=args.max_area_growth, fixed_footprint=args.fixed_footprint),
        objective=args.objective,
    )
    summary = {"best_closed_run_id": sel["best_closed_run_id"], "pareto_run_ids": sel["pareto_run_ids"], "runs": runs}
    (args.out_dir / "optimization_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[ptc optimize] best_closed={sel['best_closed_run_id']} pareto={sel['pareto_run_ids']}")
    return 0 if sel["best_closed_run_id"] is not None else 2


def cmd_eco(args: argparse.Namespace) -> int:
    if not args.pre_odb or not args.pre_odb.is_file():
        print("[ptc eco] ERROR: --pre-odb must point to an existing OpenROAD .odb checkpoint.", file=sys.stderr)
        return 3
    mgr = RuntimeManager()
    health = mgr.probe(deep=True)
    if not health.available or health.backend != "docker":
        print(f"[ptc eco] UNAVAILABLE: {'; '.join(health.diagnostics)}", file=sys.stderr)
        return 3

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    eco_tcl = REPO_ROOT / "flows" / "tcl" / "eco_extract_and_apply.tcl"
    spef_arg = f"/spef/{args.spef.name}" if args.spef else '""'
    bash_script = (
        f"openroad -exit -c \"source /tcl/eco_extract_and_apply.tcl; "
        f"set lib [lsort [glob /OpenROAD-flow-scripts/flow/platforms/{args.platform}/lib/*tt*.lib]]; "
        f"set r [run_eco_with_rollback /in/{args.pre_odb.name} /out/eco_post.odb \\$lib /sdc/{args.sdc.name} "
        f"{spef_arg} {args.setup_margin} {args.hold_margin} {args.tns_pct} {args.max_area_growth}]; "
        f"puts ECO_RESULT=\\$r; if {{\\$r ne \\\"accepted\\\"}} {{exit 2}}\""
    )
    mounts = {args.pre_odb.parent: "/in", out_dir: "/out", eco_tcl.parent: "/tcl", args.sdc.parent: "/sdc"}
    if args.spef and args.spef.is_file():
        mounts[args.spef.parent] = "/spef"
    rc, log = mgr.run_container_bash(bash_script, mounts=mounts, image=health.docker_image, on_line=lambda s: print(s, flush=True))
    (out_dir / "eco.log").write_text(log, encoding="utf-8")
    return 0 if rc == 0 else (2 if rc == 2 else 3)


def cmd_autoclose(args: argparse.Namespace) -> int:
    log_path = args.out_dir / "decision_log.jsonl"
    if args.metrics_json:
        schema = REPO_ROOT / "schemas" / "metrics.schema.json"
        if not args.metrics_json.is_file():
            print(f"[ptc autoclose] ERROR: missing {args.metrics_json}", file=sys.stderr)
            return evaluate_autoclose_outcome(None, tool_ok=False, decision_log_path=log_path)
        errs = validate_file(args.metrics_json, schema)
        if errs:
            print(f"[ptc autoclose] CLAIM GATE FAILED: {errs}", file=sys.stderr)
            return evaluate_autoclose_outcome({}, schema_valid=False, decision_log_path=log_path)
        metrics = json.loads(args.metrics_json.read_text(encoding="utf-8"))
        rc = evaluate_autoclose_outcome(metrics, schema_valid=True, tool_ok=True, decision_log_path=log_path)
        label = "CLOSED (post-route WNS_setup>=0, TNS=0, WNS_hold>=0, DRC=0)" if rc == 0 else "NOT CLOSED"
        print(f"[ptc autoclose] {label} | exit_code={rc} | decision_log={log_path}")
        return rc

    if not args.rtl:
        print("[ptc autoclose] ERROR: supply --metrics-json for gate evaluation or --rtl <file> for live execution.", file=sys.stderr)
        return evaluate_autoclose_outcome(None, tool_ok=False, decision_log_path=log_path)

    return cmd_optimize(argparse.Namespace(
        rtl=args.rtl,
        sdc=args.sdc,
        top=args.design,
        platform=args.platform,
        clock=args.clock,
        budget=args.budget,
        out_dir=args.out_dir,
        max_area_growth=args.max_area_growth,
        fixed_footprint=False,
        objective="timing",
    ))


def cmd_report(args: argparse.Namespace) -> int:
    from analysis.ablation_report import CELL_ORDER, render_ablation_md  # noqa: E402
    cells = {}
    for cid, _ in CELL_ORDER:
        fp = args.in_dir / f"{cid}.json"
        if fp.is_file():
            cells[cid] = json.loads(fp.read_text(encoding="utf-8"))
    md = render_ablation_md(cells)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(md, encoding="utf-8")
    print(f"[ptc report] Wrote {args.out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="ptc", description="SiliconClosure Studio v4.0 CLI")
    sub = ap.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check host resources and local EDA runtime backends")

    p_val = sub.add_parser("validate", help="Run claim_audit.py and JSON schema validation")
    p_val.add_argument("files", nargs="*", type=Path)

    p_cmp = sub.add_parser("compare", help="Compare baseline and candidate metrics.json")
    p_cmp.add_argument("--baseline", type=Path, required=True)
    p_cmp.add_argument("--candidate", type=Path, required=True)
    p_cmp.add_argument("--max-area-growth", type=float, default=2.0)
    p_cmp.add_argument("--strict", action="store_true")

    p_run = sub.add_parser("run", help="Execute a REAL RTL-to-GDSII flow via local runtime")
    p_run.add_argument("--top", required=True)
    p_run.add_argument("--rtl", nargs="+", required=True)
    p_run.add_argument("--sdc", type=Path, default=None)
    p_run.add_argument("--platform", default="sky130hd")
    p_run.add_argument("--clock", type=float, default=10.0)
    p_run.add_argument("--util", type=int, default=45)
    p_run.add_argument("--density", type=float, default=0.65)
    p_run.add_argument("--abc-area", type=int, default=0)
    p_run.add_argument("--tns-end-percent", type=int, default=100)
    p_run.add_argument("--die-area", default=None)
    p_run.add_argument("--core-area", default=None)
    p_run.add_argument("--stage", default=None, choices=["synth", "floorplan", "place", "cts", "grt", "global_route", "route", "finish"])
    p_run.add_argument("--label", default="cli")
    p_run.add_argument("--out-dir", type=Path, default=None)

    p_opt = sub.add_parser("optimize", help="Execute multi-trial real-EDA optimization")
    p_opt.add_argument("--top", required=True)
    p_opt.add_argument("--rtl", nargs="+", required=True)
    p_opt.add_argument("--sdc", type=Path, default=None)
    p_opt.add_argument("--platform", default="sky130hd")
    p_opt.add_argument("--clock", type=float, default=6.5)
    p_opt.add_argument("--budget", type=int, default=3)
    p_opt.add_argument("--objective", default="balanced_ppa")
    p_opt.add_argument("--max-area-growth", type=float, default=2.0)
    p_opt.add_argument("--fixed-footprint", action="store_true")
    p_opt.add_argument("--out-dir", type=Path, default=Path("out/optimize"))

    p_eco = sub.add_parser("eco", help="Execute post-CTS/route ECO with rollback")
    p_eco.add_argument("--pre-odb", type=Path, required=True)
    p_eco.add_argument("--sdc", type=Path, required=True)
    p_eco.add_argument("--spef", type=Path, default=None)
    p_eco.add_argument("--platform", default="sky130hd")
    p_eco.add_argument("--setup-margin", type=float, default=0.05)
    p_eco.add_argument("--hold-margin", type=float, default=0.05)
    p_eco.add_argument("--tns-pct", type=int, default=100)
    p_eco.add_argument("--max-area-growth", type=float, default=2.0)
    p_eco.add_argument("--out-dir", type=Path, default=Path("out/eco"))

    p_auto = sub.add_parser("autoclose", help="Autonomous closure loop / exit-code gate")
    p_auto.add_argument("--design", default="simd_mac_engine")
    p_auto.add_argument("--rtl", nargs="*", default=None)
    p_auto.add_argument("--sdc", type=Path, default=None)
    p_auto.add_argument("--platform", default="sky130hd")
    p_auto.add_argument("--clock", type=float, default=6.5)
    p_auto.add_argument("--budget", type=int, default=3)
    p_auto.add_argument("--max-area-growth", type=float, default=2.0)
    p_auto.add_argument("--metrics-json", type=Path, default=None)
    p_auto.add_argument("--out-dir", type=Path, default=Path("out/autoclose"))

    p_rep = sub.add_parser("report", help="Generate docs/ABLATION.md from real JSON artifacts")
    p_rep.add_argument("--in-dir", type=Path, required=True)
    p_rep.add_argument("--out", type=Path, default=REPO_ROOT / "docs" / "ABLATION.md")
    return ap


def main() -> None:
    args = build_parser().parse_args()
    dispatch = {
        "doctor": cmd_doctor,
        "validate": cmd_validate,
        "compare": cmd_compare,
        "autoclose": cmd_autoclose,
        "report": cmd_report,
        "run": cmd_run,
        "optimize": cmd_optimize,
        "eco": cmd_eco,
    }
    sys.exit(dispatch[args.command](args))


if __name__ == "__main__":
    main()
