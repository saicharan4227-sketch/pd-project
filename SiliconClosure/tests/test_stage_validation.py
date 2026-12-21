# SPDX-License-Identifier: MIT
"""
SiliconClosure/tests/test_stage_validation.py — Regression tests for permanent
stage-specific metrics extraction, JSON schema validation, SQLite migration,
and zero-fabrication N/A reporting.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)

from SiliconClosure.database.store import ProjectStore
from SiliconClosure.reporting.exporter import build_summary_rows
from SiliconClosure.timing.stage_validation import (
    normalize_stage,
    validate_stage_metrics_data,
)
from SiliconClosure.verification.checker import summarize_verification
from parse_reports import parse_orfs_metrics_json, parse_run, parse_yosys_check, parse_yosys_stat


def _base_metrics(stage: str) -> dict:
    return {
        "design": "up_counter8",
        "run_id": f"test_{stage}",
        "stage": stage,
        "clock_period_ns": 10.0,
        "raw_sources": ["orfs_logs/1_synth.json"],
        "synthesis": {},
        "area": {},
        "timing": {},
        "power": {},
        "congestion": {},
        "routing": {},
        "feasibility": {"feasible": False, "closed": False, "stage_completed": True, "violations": []},
    }


def test_normalize_stage_aliases():
    assert normalize_stage("synth") == "synth"
    assert normalize_stage("synthesis") == "synth"
    assert normalize_stage("global_route") == "grt"
    assert normalize_stage("detailed_route") == "route"
    assert normalize_stage("full") == "finish"
    assert normalize_stage(None) == "finish"
    with pytest.raises(ValueError):
        normalize_stage("bogus_stage")


def test_yosys_068_tabular_stat_and_check_parsing():
    stat_txt = """
=== up_counter8 ===
        29        -       29        - wires
        36        -       36        - wire bits
        10        -       10        - port bits
        33  306.544       33  306.544 cells
         8  160.154        8  160.154   sky130_fd_sc_hd__dfxtp_1
         2   17.517        2   17.517   sky130_fd_sc_hd__xor2_1

   Chip area for module '\\up_counter8': 306.544000
"""
    parsed = parse_yosys_stat(stat_txt)
    assert parsed["cell_count"] == 33
    assert parsed["flip_flop_count"] == 8
    assert parsed["chip_area_um2"] == 306.544
    assert parsed["io_count"] == 10
    assert parsed["net_count"] == 36
    assert parse_yosys_check("Found and reported 0 problems.") == 0
    assert parse_yosys_check("Found and reported 3 problems.") == 3


def test_synth_stage_passes_without_downstream_fields():
    m = _base_metrics("synth")
    m["synthesis"] = {"cell_count": 33, "flip_flop_count": 8, "chip_area_um2": 306.544}
    m["area"] = {"design_area_um2": 306.544}
    assert validate_stage_metrics_data(m, "synth") == []

    # Must NOT pass strict final-stage schema
    fin_errs = validate_stage_metrics_data({**m, "stage": "finish"}, "finish")
    assert len(fin_errs) >= 4
    assert any("timing.wns_setup_ns" in e for e in fin_errs)
    assert any("power.total_power_w" in e for e in fin_errs)
    assert any("routing.drt_violations" in e for e in fin_errs)

    # Exporter reports N/A, never fabricated zero!
    rows = dict(build_summary_rows(m))
    assert rows["Setup WNS"] == "N/A"
    assert rows["Est. Total Power*"] == "N/A"
    assert rows["DRT DRC Violations"] == "N/A"

    ver = summarize_verification(m)
    assert ver["power_classification"] == "unavailable"
    assert "N/A" in ver["power_disclaimer"]


def test_stage_specific_required_fields():
    # floorplan fails without die/core area
    fp = _base_metrics("floorplan")
    fp["synthesis"] = {"cell_count": 33}
    assert any("die_area_um2" in e for e in validate_stage_metrics_data(fp, "floorplan"))
    fp["area"] = {"die_area_um2": 1000.0, "core_area_um2": 680.0}
    assert validate_stage_metrics_data(fp, "floorplan") == []

    # place fails without design_area_um2
    pl = _base_metrics("place")
    pl["synthesis"] = {"cell_count": 33}
    pl["area"] = {"die_area_um2": 1000.0, "core_area_um2": 680.0}
    assert any("design_area_um2" in e for e in validate_stage_metrics_data(pl, "place"))
    pl["area"]["design_area_um2"] = 306.544
    assert validate_stage_metrics_data(pl, "place") == []

    # grt requires overflow
    grt = _base_metrics("grt")
    grt["area"] = {"die_area_um2": 1000.0, "core_area_um2": 680.0, "design_area_um2": 306.544}
    assert any("total_overflow" in e for e in validate_stage_metrics_data(grt, "grt"))
    grt["congestion"] = {"total_overflow": 0}
    assert validate_stage_metrics_data(grt, "grt") == []

    # route requires drt_violations, detailed_wirelength_um, total_vias
    rt = _base_metrics("route")
    rt["area"] = {"die_area_um2": 1000.0, "core_area_um2": 680.0, "design_area_um2": 306.544}
    rt["congestion"] = {"total_overflow": 0}
    errs = validate_stage_metrics_data(rt, "route")
    assert any("drt_violations" in e for e in errs)
    assert any("detailed_wirelength_um" in e for e in errs)
    assert any("total_vias" in e for e in errs)
    rt["routing"] = {"drt_violations": 0, "detailed_wirelength_um": 450.0, "total_vias": 120}
    assert validate_stage_metrics_data(rt, "route") == []


def test_parse_run_on_real_up_counter8_synth_artifacts(tmp_path: Path):
    logs = tmp_path / "orfs_logs"
    rpts = tmp_path / "orfs_reports"
    logs.mkdir()
    rpts.mkdir()
    (logs / "1_synth.json").write_text(json.dumps({
        "synth__design__io": 10,
        "synth__design__nets": 36,
        "synth__design__die__area": 0,
        "synth__design__core__area": 0,
        "synth__design__instance__count__stdcell": 33,
        "synth__design__instance__area": 306.544,
    }), encoding="utf-8")
    (rpts / "synth_stat.txt").write_text(
        "   33  306.544   33  306.544 cells\n"
        "    8  160.154    8  160.154   sky130_fd_sc_hd__dfxtp_1\n"
        "   Chip area for module '\\up_counter8': 306.544000\n",
        encoding="utf-8",
    )
    (rpts / "synth_check.txt").write_text("Found and reported 0 problems.\n", encoding="utf-8")
    m = parse_run(tmp_path, logs, rpts, None, "up_counter8", "r_syn", clock_period_ns=10.0, stage="synth")
    m["feasibility"] = {"feasible": False, "closed": False, "stage_completed": True, "violations": []}
    assert m["synthesis"]["cell_count"] == 33
    assert m["synthesis"]["flip_flop_count"] == 8
    assert m["synthesis"]["chip_area_um2"] == 306.544
    assert m["synthesis"]["check_problems"] == 0
    assert m["area"].get("die_area_um2") is None
    assert m["area"].get("utilization_pct") is None
    assert m["timing"] == {}
    assert m["power"] == {}
    assert m["routing"] == {}
    assert not any("INCOMPLETE CHECKS" in d for d in m["diagnostics"])
    assert validate_stage_metrics_data(m, "synth") == []


def test_sqlite_migrates_legacy_runs_table_without_stage_column(tmp_path: Path):
    db_path = tmp_path / "legacy.db"
    with sqlite3.connect(str(db_path)) as conn:
        conn.executescript("""
            CREATE TABLE projects (
                project_id TEXT PRIMARY KEY, name TEXT NOT NULL, root_dir TEXT NOT NULL,
                mode TEXT NOT NULL, platform TEXT NOT NULL, top_module TEXT NOT NULL,
                clock_period_ns REAL NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                config_json TEXT NOT NULL
            );
            CREATE TABLE runs (
                run_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, label TEXT, strategy TEXT,
                status TEXT NOT NULL, timing_closed INTEGER NOT NULL DEFAULT 0,
                physically_feasible INTEGER NOT NULL DEFAULT 0, verification_completed INTEGER NOT NULL DEFAULT 0,
                clock_period_ns REAL, wns_setup_ns REAL, tns_setup_ns REAL, wns_hold_ns REAL, tns_hold_ns REAL,
                achieved_fmax_mhz REAL, die_area_um2 REAL, design_area_um2 REAL, total_power_w REAL,
                drt_violations INTEGER, overflow_total INTEGER, extraction_mode TEXT,
                input_sha256 TEXT, config_sha256 TEXT, run_dir TEXT NOT NULL, metrics_json TEXT,
                created_at TEXT NOT NULL, elapsed_s REAL
            );
            INSERT INTO projects VALUES ('p1', 'up_counter8', '/tmp/p1', 'beginner', 'sky130hd', 'up_counter8', 10.0, 'now', 'now', '{}');
        """)
    store = ProjectStore(db_path=db_path)
    assert len(store.list_projects()) == 1
    store.record_run(
        project_id="p1", run_id="r1", run_dir=tmp_path, status="ok",
        metrics=_base_metrics("synth"), stage="synth",
    )
    runs = store.list_runs("p1")
    assert len(runs) == 1 and runs[0]["stage"] == "synth"
