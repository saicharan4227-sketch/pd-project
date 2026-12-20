#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
ptc/cli.py — Unified Command-Line Interface (`ptc`) for autonomy-v3.

Subcommands:
  run        Run a single ORFS flow (requires OpenROAD/ORFS container)
  optimize   Run Layer A multi-strategy flow-parameter optimization
  eco        Run Layer B diagnosis-driven post-CTS ECO loop
  autoclose  Combined Layer A + B loop with strict exit codes:
               0 = timing closed (post-route SPEF WNS_setup>=0 & WNS_hold>=0)
                   AND feasible AND schema valid
               2 = flow succeeded but timing NOT closed
               3 = flow / tool / missing-runtime error
               4 = claim gate / schema validation failed
  compare    Run Layer C claim gate (compare_runs.py)
  validate   Run JSON Schema validation + claim_audit.py
  report     Generate docs/ABLATION.md from real JSON artifacts
  doctor     Check local/container environment and print PASS/FAIL/UNAVAILABLE
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from verify.validate_schema import validate_file  # noqa: E402
from verify.compare_runs import compare_metrics, evaluate_feasibility  # noqa: E402
from verify.claim_audit import run_audit  # noqa: E402


def cmd_doctor(_args: argparse.Namespace) -> int:
    checks = []
    checks.append(("python", True, f"{sys.version.split()[0]}"))
    for tool, hint in [
        ("openroad", "Run inside openroad/orfs pinned container digest (not required locally)."),
        ("yosys", "Provided inside ORFS container."),
        ("klayout", "Optional GDSII viewer; install via winget KLayout.KLayout."),
        ("docker", "Optional locally; GitHub Actions runs containers in cloud."),
        ("git", "Optional locally; required for CLI commits."),
    ]:
        found = shutil.which(tool)
        checks.append((tool, found is not None, found or f"UNAVAILABLE — {hint}"))
    usage = shutil.disk_usage(REPO_ROOT)
    free_gb = usage.free / (1024 ** 3)
    checks.append(("disk_space", free_gb >= 1.0, f"{free_gb:.1f} GB free"))

    for name, ok, detail in checks:
        status = "PASS" if ok else "UNAVAILABLE"
        print(f"[{status:11s}] {name:12s} : {detail}")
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
    if args.strict and not evaluate_feasibility(cand)["feasible"]:
        return 2
    return 0


def evaluate_autoclose_outcome(
    metrics: Optional[Dict[str, Any]],
    *,
    schema_valid: bool = True,
    tool_ok: bool = True,
    decision_log_path: Optional[Path] = None,
) -> int:
    """
    Deterministic exit-code contract for `ptc autoclose` (testable without ORFS):
      0 = closed (post-route SPEF WNS_setup >= 0, WNS_hold >= 0, DRC==0, schema ok)
      2 = not closed
      3 = flow / tool error
      4 = claim gate / schema failure
    """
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


def cmd_autoclose(args: argparse.Namespace) -> int:
    log_path = args.out_dir / "decision_log.jsonl"
    if args.metrics_json:
        # Audit/replay mode over an existing real post-route metrics.json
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
        label = "CLOSED (post-route SPEF WNS_setup>=0 & WNS_hold>=0)" if rc == 0 else "NOT CLOSED"
        print(f"[ptc autoclose] {label} | exit_code={rc} | decision_log={log_path}")
        return rc

    if not shutil.which("openroad"):
        print("[ptc autoclose] UNAVAILABLE: 'openroad' not found locally. Run via GitHub Actions or pass --metrics-json for gate evaluation.", file=sys.stderr)
        return evaluate_autoclose_outcome(None, tool_ok=False, decision_log_path=log_path)
    print("[ptc autoclose] Live OpenROAD orchestration delegates to scripts/run_benchmark_experiment.py + scripts/eco/planner.py.")
    return 3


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


def cmd_stub(name: str) -> Callable[[argparse.Namespace], int]:
    def _fn(_args: argparse.Namespace) -> int:
        if not shutil.which("openroad"):
            print(f"[ptc {name}] UNAVAILABLE: requires OpenROAD/ORFS container (run via GitHub Actions workflows).", file=sys.stderr)
            return 3
        print(f"[ptc {name}] Ready — invoke scripts/run_benchmark_experiment.py or flows/tcl/eco_extract_and_apply.tcl.")
        return 0
    return _fn


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="ptc", description="Timing Closure & PPA Framework CLI (autonomy-v3)")
    sub = ap.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check environment tools and disk space")

    p_val = sub.add_parser("validate", help="Run claim_audit.py and JSON schema validation")
    p_val.add_argument("files", nargs="*", type=Path)

    p_cmp = sub.add_parser("compare", help="Compare baseline and candidate metrics.json")
    p_cmp.add_argument("--baseline", type=Path, required=True)
    p_cmp.add_argument("--candidate", type=Path, required=True)
    p_cmp.add_argument("--strict", action="store_true")

    p_auto = sub.add_parser("autoclose", help="Autonomous closure loop / exit-code gate")
    p_auto.add_argument("--design", default="simd_mac_engine")
    p_auto.add_argument("--platform", default="sky130hd")
    p_auto.add_argument("--clock", type=float, default=6.5)
    p_auto.add_argument("--budget", type=int, default=8)
    p_auto.add_argument("--metrics-json", type=Path, default=None)
    p_auto.add_argument("--out-dir", type=Path, default=Path("out/autoclose"))

    p_rep = sub.add_parser("report", help="Generate docs/ABLATION.md from real JSON artifacts")
    p_rep.add_argument("--in-dir", type=Path, required=True)
    p_rep.add_argument("--out", type=Path, default=REPO_ROOT / "docs" / "ABLATION.md")

    for name in ("run", "optimize", "eco"):
        sub.add_parser(name, help=f"Execute {name} stage (requires ORFS container)")
    return ap


def main() -> None:
    args = build_parser().parse_args()
    dispatch = {
        "doctor": cmd_doctor,
        "validate": cmd_validate,
        "compare": cmd_compare,
        "autoclose": cmd_autoclose,
        "report": cmd_report,
        "run": cmd_stub("run"),
        "optimize": cmd_stub("optimize"),
        "eco": cmd_stub("eco"),
    }
    sys.exit(dispatch[args.command](args))


if __name__ == "__main__":
    main()
