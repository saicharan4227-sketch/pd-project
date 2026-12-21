# SPDX-License-Identifier: MIT
"""
SiliconClosure/application/flow_runner.py — Real end-to-end RTL-to-GDSII
implementation orchestrator across Stages 1–9 using the local ORFS Docker
runtime (siliconclosure-studio:1.1.0).

Supports independent stage execution AND Full RTL-to-GDSII with stage-specific
metrics extraction, artifact capture, schema validation, and SQLite recording:
  synth | floorplan | place | cts | grt (global_route) | route | finish
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from SiliconClosure.database.store import ProjectStore, sha256_file
from SiliconClosure.design_import.validator import generate_default_sdc, validate_design_inputs
from SiliconClosure.runtime.manager import RuntimeManager
from SiliconClosure.timing.feasibility import EvaluationPolicy, evaluate_candidate
from SiliconClosure.timing.stage_validation import normalize_stage, validate_stage_metrics_file

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from parse_reports import parse_run  # noqa: E402


STAGE_ODB_MAP: Dict[str, tuple[str, str]] = {
    "floorplan": ("2_floorplan.odb", "2_floorplan.sdc"),
    "place": ("3_place.odb", "3_place.sdc"),
    "cts": ("4_cts.odb", "4_cts.sdc"),
    "grt": ("5_1_grt.odb", "5_1_grt.sdc"),
    "route": ("5_route.odb", "5_route.sdc"),
}


def _write_config_mk(
    *,
    out_path: Path,
    design: str,
    platform: str,
    rtl_container_paths: List[str],
    sdc_container_path: str,
    clock_period_ns: float,
    params: Dict[str, Any],
) -> None:
    lines = [
        f"export DESIGN_NAME            = {design}",
        f"export PLATFORM               = {platform}",
        f"export VERILOG_FILES          = {' '.join(rtl_container_paths)}",
        f"export SDC_FILE               = {sdc_container_path}",
        f"export CLOCK_PERIOD           = {clock_period_ns}",
        f"export SYNTH_HIERARCHICAL     = {params.get('SYNTH_HIERARCHICAL', 0)}",
        f"export SKIP_REPORT_METRICS    = 0",
    ]
    if params.get("DIE_AREA") and params.get("CORE_AREA"):
        lines.append(f"export DIE_AREA               = {params['DIE_AREA']}")
        lines.append(f"export CORE_AREA              = {params['CORE_AREA']}")
    else:
        lines.append(f"export CORE_UTILIZATION       = {params.get('CORE_UTILIZATION', 45)}")
        lines.append(f"export CORE_ASPECT_RATIO      = {params.get('CORE_ASPECT_RATIO', 1.0)}")
        lines.append(f"export CORE_MARGIN            = {params.get('CORE_MARGIN', 4)}")

    for k in [
        "PLACE_DENSITY",
        "TNS_END_PERCENT",
        "SETUP_SLACK_MARGIN",
        "HOLD_SLACK_MARGIN",
        "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT",
        "CELL_PAD_IN_SITES_DETAIL_PLACEMENT",
        "CTS_CLUSTER_SIZE",
        "CTS_CLUSTER_DIAMETER",
        "ROUTING_LAYER_ADJUSTMENT",
        "ABC_AREA",
    ]:
        if k in params and params[k] is not None:
            lines.append(f"export {k:34s} = {params[k]}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _evaluate_stage_feasibility(
    metrics: Dict[str, Any],
    stage: str,
    policy: Optional[EvaluationPolicy],
) -> Dict[str, Any]:
    """
    For `finish`, enforces full strict v4.0 feasibility/timing-closure rules.
    For intermediate stages, explicitly reports `stage_completed=True` while
    keeping `timing_closed=False` and `verification_completed=False` (never
    claims closure before final post-route SPEF verification!).
    """
    if stage == "finish":
        res = evaluate_candidate(metrics, policy=policy or EvaluationPolicy(require_tns_and_endpoints=True))
        res["stage_completed"] = bool(res.get("execution_completed", False))
        return res

    return {
        "feasible": False,
        "physically_feasible": False,
        "closed": False,
        "timing_closed": False,
        "execution_completed": True,
        "stage_completed": True,
        "timing_improved": False,
        "verification_completed": False,
        "all_configured_checks_passed": False,
        "signoff_qualification_unavailable": True,
        "violations": [],
        "closure_blockers": [f"intermediate_stage_only (stage={stage})"],
        "verification_blockers": [f"final_gds_and_post_route_spef_not_executed (stage={stage})"],
        "warnings": [],
    }


def _collect_stage_artifacts(out_dir: Path) -> Dict[str, str]:
    found: Dict[str, str] = {}
    for name in (
        "1_2_yosys.v", "1_synth.odb", "1_synth.sdc",
        "2_floorplan.odb", "2_floorplan.sdc",
        "3_place.odb", "3_place.sdc",
        "4_cts.odb", "4_cts.sdc",
        "5_1_grt.odb", "5_1_grt.sdc",
        "5_route.odb", "5_route.sdc",
        "6_final.gds", "6_final.odb", "6_final.def", "6_final.v", "6_final.sdc", "6_final.spef",
    ):
        fp = out_dir / name
        if fp.is_file() and fp.stat().st_size > 0:
            found[name] = str(fp)
    return found


def execute_rtl_to_gds(
    *,
    runtime: RuntimeManager,
    store: Optional[ProjectStore],
    project_id: Optional[str],
    design: str,
    rtl_files: List[Path],
    sdc_file: Optional[Path],
    platform: str = "sky130hd",
    clock_period_ns: float = 10.0,
    params: Optional[Dict[str, Any]] = None,
    run_dir: Optional[Path] = None,
    label: str = "run",
    strategy: str = "single",
    stop_after: Optional[str] = None,  # synth | floorplan | place | cts | grt/global_route | route | finish/None
    on_line: Optional[Callable[[str], None]] = None,
    policy: Optional[EvaluationPolicy] = None,
    timeout_s: int = 1800,
) -> Dict[str, Any]:
    """Run a real ORFS stage or Full RTL-to-GDSII flow inside Docker."""
    emit = on_line or (lambda _s: None)
    cfg = dict(params or {})

    try:
        stage = normalize_stage(stop_after)
    except ValueError as exc:
        emit(f"[ERROR] {exc}")
        return {"status": "validation_failed", "issues": [str(exc)], "exit_code": 3, "stage": stop_after, "metrics": {}}

    # Pre-flight validation
    val = validate_design_inputs(rtl_files, sdc_file=sdc_file, top_module=design, require_sdc_clock=True)
    if not val.ok:
        msgs = [f"{i.severity} {i.file}:{i.line} [{i.code}] {i.message}" for i in val.issues]
        for m in msgs:
            emit(m)
        return {"status": "validation_failed", "issues": msgs, "exit_code": 3, "stage": stage, "metrics": {}}

    health = runtime.probe(deep=True)
    if not health.available or health.backend != "docker":
        msg = "Docker ORFS runtime unavailable: " + "; ".join(health.diagnostics)
        emit(f"[ERROR] {msg}")
        return {"status": "runtime_unavailable", "error": msg, "exit_code": 3, "stage": stage, "metrics": {}}

    if store and project_id and run_dir is None:
        run_id, run_dir = store.allocate_run_dir(project_id, label=label or stage)
    else:
        run_id = f"{design}_{label or stage}_{int(time.time())}"
        run_dir = run_dir or (REPO_ROOT / "out" / run_id)
        run_dir.mkdir(parents=True, exist_ok=True)

    inputs_dir = run_dir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    out_dir = run_dir / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    rtl_container: List[str] = []
    input_hashes: Dict[str, str] = {}
    for src in rtl_files:
        dst = inputs_dir / src.name
        dst.write_bytes(src.read_bytes())
        input_hashes[src.name] = sha256_file(dst)
        rtl_container.append(f"/work/inputs/{src.name}")

    if sdc_file and sdc_file.is_file():
        dst_sdc = inputs_dir / sdc_file.name
        dst_sdc.write_bytes(sdc_file.read_bytes())
        input_hashes[sdc_file.name] = sha256_file(dst_sdc)
        sdc_container = f"/work/inputs/{sdc_file.name}"
    else:
        gen_sdc = inputs_dir / "auto_constraint.sdc"
        gen_sdc.write_text(generate_default_sdc("clk", clock_period_ns, platform), encoding="utf-8")
        input_hashes[gen_sdc.name] = sha256_file(gen_sdc)
        sdc_container = f"/work/inputs/{gen_sdc.name}"
        emit(f"[INFO] Generated starter SDC targeting {clock_period_ns} ns on port 'clk'.")

    config_mk = inputs_dir / "config.mk"
    _write_config_mk(
        out_path=config_mk,
        design=design,
        platform=platform,
        rtl_container_paths=rtl_container,
        sdc_container_path=sdc_container,
        clock_period_ns=clock_period_ns,
        params=cfg,
    )

    make_target = stage  # matches ORFS Makefile: synth, floorplan, place, cts, grt, route, finish
    sta_tcl_dir = REPO_ROOT / "flows" / "tcl"
    inter_odb, inter_sdc = STAGE_ODB_MAP.get(stage, ("", ""))

    extra_export_block = ""
    if stage == "finish":
        extra_export_block = f"""
if [ -f "$RES_DIR/6_final.odb" ] && [ -f /tcl/post_route_sta.tcl ]; then
    LIB_FILE=$(ls /OpenROAD-flow-scripts/flow/platforms/{platform}/lib/*tt*.lib 2>/dev/null | head -n 1 || ls /OpenROAD-flow-scripts/flow/platforms/{platform}/lib/*.lib 2>/dev/null | head -n 1)
    echo "[STA] Running post_route_sta.tcl with LIB=$LIB_FILE"
    OUT_DIR=/work/outputs/sta_reports \\
    ODB_FILE="$RES_DIR/6_final.odb" \\
    SDC_FILE="$RES_DIR/6_final.sdc" \\
    SPEF_FILE="$RES_DIR/6_final.spef" \\
    LIB_FILES="$LIB_FILE" \\
    openroad -exit /tcl/post_route_sta.tcl
fi
"""
    elif inter_odb:
        extra_export_block = f"""
if [ -f "$RES_DIR/{inter_odb}" ] && [ -f /tcl/stage_export.tcl ]; then
    LIB_FILE=$(ls /OpenROAD-flow-scripts/flow/platforms/{platform}/lib/*tt*.lib 2>/dev/null | head -n 1 || ls /OpenROAD-flow-scripts/flow/platforms/{platform}/lib/*.lib 2>/dev/null | head -n 1)
    echo "[STAGE_EXPORT] Exporting geometry & summary for stage={stage} from {inter_odb}"
    OUT_DIR=/work/outputs/sta_reports \\
    STAGE="{stage}" \\
    ODB_FILE="$RES_DIR/{inter_odb}" \\
    SDC_FILE="$RES_DIR/{inter_sdc}" \\
    LIB_FILES="$LIB_FILE" \\
    openroad -exit /tcl/stage_export.tcl
fi
"""

    bash_script = f"""
cd /OpenROAD-flow-scripts/flow
export FLOW_VARIANT="{run_id}"
mkdir -p /work/outputs/orfs_logs /work/outputs/orfs_reports /work/outputs/sta_reports
echo "[ORFS] Starting design={design} platform={platform} T={clock_period_ns}ns target={make_target}"
make DESIGN_CONFIG=/work/inputs/config.mk clean_all
make DESIGN_CONFIG=/work/inputs/config.mk {make_target}
RES_DIR="/OpenROAD-flow-scripts/flow/results/{platform}/{design}/{run_id}"
LOG_DIR="/OpenROAD-flow-scripts/flow/logs/{platform}/{design}/{run_id}"
RPT_DIR="/OpenROAD-flow-scripts/flow/reports/{platform}/{design}/{run_id}"
cp -r "$LOG_DIR"/. /work/outputs/orfs_logs/ 2>/dev/null || true
cp -r "$RPT_DIR"/. /work/outputs/orfs_reports/ 2>/dev/null || true
for f in 1_2_yosys.v 1_synth.odb 1_synth.sdc \\
         2_floorplan.odb 2_floorplan.sdc \\
         3_place.odb 3_place.sdc \\
         4_cts.odb 4_cts.sdc \\
         5_1_grt.odb 5_1_grt.sdc \\
         5_route.odb 5_route.sdc \\
         6_final.gds 6_final.odb 6_final.def 6_final.v 6_final.sdc 6_final.spef; do
    if [ -f "$RES_DIR/$f" ]; then cp "$RES_DIR/$f" /work/outputs/; fi
done
{extra_export_block}
echo "[ORFS] Completed stage={make_target}"
"""

    t0 = time.time()
    rc, log_text = runtime.run_container_bash(
        bash_script,
        mounts={
            run_dir: "/work",
            sta_tcl_dir: "/tcl",
        },
        image=health.docker_image,
        on_line=emit,
        timeout_s=timeout_s,
    )
    elapsed_s = round(time.time() - t0, 2)
    (out_dir / "execution.log").write_text(log_text, encoding="utf-8")
    input_hash_summary = ",".join(f"{k}:{v[:12]}" for k, v in input_hashes.items())

    if rc != 0:
        err_msg = f"ORFS stage '{stage}' exited with code {rc}"
        hint = None
        if "PDN-0185" in log_text or "Insufficient width" in log_text:
            hint = (
                "PDN-0185: This design's automatic core area is narrower than the PDK's minimum "
                "power-grid strap pitch (e.g. sky130hd met4 pitch 27.14 um / offset 13.57 um). "
                "Specify a PDN-safe floorplan (e.g. DIE_AREA='0 0 56 56', CORE_AREA='6 6 50 50') "
                "or lower CORE_UTILIZATION."
            )
            emit(f"[DIAG] {hint}")
        err_res = {
            "run_id": run_id,
            "stage": stage,
            "status": "failed",
            "exit_code": 3,
            "elapsed_s": elapsed_s,
            "error": err_msg,
            "diagnostic_hint": hint,
            "error_code": "PDN-0185" if hint else None,
            "run_dir": str(run_dir),
            "metrics": {},
        }
        if store and project_id:
            store.record_run(
                project_id=project_id, run_id=run_id, run_dir=run_dir,
                status="failed", metrics={"design": design, "run_id": run_id, "stage": stage, "clock_period_ns": clock_period_ns},
                label=label, strategy=strategy, elapsed_s=elapsed_s,
                config=cfg, input_sha256=input_hash_summary, stage=stage,
            )
        return err_res

    metrics = parse_run(
        run_dir=out_dir,
        orfs_logs_dir=out_dir / "orfs_logs",
        orfs_reports_dir=out_dir / "orfs_reports",
        sta_dir=out_dir / "sta_reports",
        design=design,
        run_id=run_id,
        params=cfg,
        clock_period_ns=clock_period_ns,
        stage=stage,
    )
    metrics["stage"] = stage
    metrics["tool_versions"] = {
        "openroad": health.openroad_version,
        "yosys": health.yosys_version,
        "backend": health.backend,
        "image": health.docker_image,
    }
    metrics["input_hashes"] = input_hashes
    metrics["artifacts"] = _collect_stage_artifacts(out_dir)
    if stage != "finish" and metrics["timing"] and not metrics["timing"].get("extraction_mode"):
        metrics["timing"]["extraction_mode"] = "PRE_ROUTE_ESTIMATED" if stage in ("place", "cts", "grt") else "POST_ROUTE_UNEXTRACTED"
    metrics["feasibility"] = _evaluate_stage_feasibility(metrics, stage, policy)

    metrics_path = out_dir / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    schema_errs = validate_stage_metrics_file(metrics_path, stage=stage, check_artifacts=True)
    if schema_errs:
        emit(f"[ERROR] Stage '{stage}' validation failed: {schema_errs}")
        if store and project_id:
            store.record_run(
                project_id=project_id, run_id=run_id, run_dir=run_dir,
                status="schema_failed", metrics=metrics,
                label=label, strategy=strategy, elapsed_s=elapsed_s,
                config=cfg, input_sha256=input_hash_summary, stage=stage,
            )
        return {
            "run_id": run_id,
            "stage": stage,
            "status": "schema_failed",
            "exit_code": 4,
            "elapsed_s": elapsed_s,
            "schema_errors": schema_errs,
            "run_dir": str(run_dir),
            "metrics": metrics,
        }

    if stage == "finish":
        closed = bool(metrics["feasibility"]["timing_closed"])
        exit_code = 0 if closed else 2
    else:
        exit_code = 0

    if store and project_id:
        store.record_run(
            project_id=project_id, run_id=run_id, run_dir=run_dir,
            status="ok", metrics=metrics, label=label, strategy=strategy,
            elapsed_s=elapsed_s, config=cfg, input_sha256=input_hash_summary, stage=stage,
        )

    return {
        "run_id": run_id,
        "stage": stage,
        "status": "ok",
        "exit_code": exit_code,
        "elapsed_s": elapsed_s,
        "run_dir": str(run_dir),
        "metrics": metrics,
    }
