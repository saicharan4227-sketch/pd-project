# SPDX-License-Identifier: MIT
"""
SiliconClosure/tests/test_v6_release.py — Regression & release-gate tests for
SiliconClosure Studio 6.0 Engineering Edition.
"""

from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import openpyxl
import pytest

from SiliconClosure import __version__
from SiliconClosure.database.store import ProjectStore
from SiliconClosure.optimization.engine import constrained_pareto_select
from SiliconClosure.reporting.exporter import export_all_formats
from SiliconClosure.runtime.manager import RuntimeManager
from SiliconClosure.settings.manager import SettingsManager, StudioSettings
from SiliconClosure.timing.feasibility import EvaluationPolicy, evaluate_candidate
from SiliconClosure.verification.runner import render_gds_preview_png

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from parse_reports import parse_grt_congestion, parse_run  # noqa: E402


def test_version_is_6_0() -> None:
    assert __version__.startswith("6.0")


def test_optimizer_rejects_7pct_stdcell_area_bloat_on_fixed_die() -> None:
    """
    Replays the EXACT confirmed v5.0 user runs on up_counter8:
      baseline : WNS=8.10676 ns, die=3136 um2, std=359.09 um2, pwr=59.946 uW
      candidate: WNS=8.14217 ns, die=3136 um2, std=385.37 um2 (+7.32%!), pwr=60.353 uW
    With max_stdcell_area_growth_pct=2.0, candidate MUST be rejected and baseline ranked #1!
    """
    baseline = {
        "run_id": "opt00_baseline",
        "clock_period_ns": 10.0,
        "timing": {
            "wns_setup_ns": 8.106761713602642,
            "tns_setup_ns": 0.0,
            "wns_hold_ns": 0.3691462795481703,
            "tns_hold_ns": 0.0,
            "setup_violation_count": 0,
            "hold_violation_count": 0,
            "effective_period_ns": 1.8932,
        },
        "area": {"die_area_um2": 3136.0, "design_area_um2": 359.09},
        "power": {"total_power_w": 5.994608e-5},
        "routing": {"drt_violations": 0, "detailed_wirelength_um": 659.0},
    }
    bloated = {
        "run_id": "opt02_bloated",
        "clock_period_ns": 10.0,
        "timing": {
            "wns_setup_ns": 8.142168947305372,
            "tns_setup_ns": 0.0,
            "wns_hold_ns": 0.369,
            "tns_hold_ns": 0.0,
            "setup_violation_count": 0,
            "hold_violation_count": 0,
            "effective_period_ns": 1.8578,
        },
        "area": {"die_area_um2": 3136.0, "design_area_um2": 385.37},
        "power": {"total_power_w": 6.03532e-5},
        "routing": {"drt_violations": 0, "detailed_wirelength_um": 680.0},
    }
    pol = EvaluationPolicy(
        max_die_area_growth_pct=2.0,
        max_stdcell_area_growth_pct=2.0,
        fixed_footprint=True,
        require_tns_and_endpoints=True,
    )
    ev = evaluate_candidate(bloated, baseline=baseline, policy=pol)
    assert ev["stdcell_area_growth_pct"] == pytest.approx(7.319, abs=0.01)
    assert ev["die_area_growth_pct"] == 0.0
    assert ev["physically_feasible"] is False
    assert ev["timing_closed"] is False
    assert any("stdcell_area_growth" in v for v in ev["violations"])

    sel = constrained_pareto_select(
        [{"run_id": "opt00_baseline", "status": "ok", "metrics": baseline}, {"run_id": "opt02_bloated", "status": "ok", "metrics": bloated}],
        baseline=baseline,
        policy=pol,
        objective="balanced_ppa",
    )
    assert sel["best_closed_run_id"] == "opt00_baseline"
    assert sel["ranked_run_ids"][0] == "opt00_baseline"
    assert "opt02_bloated" not in sel["pareto_run_ids"]


def test_cugr_parser_preserves_decimals_and_avoids_fake_hv_overflow() -> None:
    log = """
[INFO GRT-0130] CUGR congestion report:
Layer   Dir     Resource     Wire Dmd      Via Dmd    Total Dmd  Usage (%)
met1      H       827.27        36.00         8.17        44.17       5.34
met2      V       738.98        28.00         5.74        33.74       4.57
Total            2456.42        84.59        15.69       100.27       4.08
[INFO GRT-0018] Total wirelength: 993 um
Total congestion: 0.00
"""
    parsed = parse_grt_congestion(log)
    assert parsed["total_overflow"] == 0
    assert parsed["global_wirelength_um"] == 993.0
    m1 = parsed["layers"][0]
    assert m1["resource"] == pytest.approx(827.27)
    assert m1["wire_demand"] == pytest.approx(36.0)
    assert m1["via_demand"] == pytest.approx(8.17)
    assert m1["demand"] == pytest.approx(44.17)
    # CUGR has no H/V overflow columns — MUST be None, never fake 0!
    assert m1["overflow_h"] is None
    assert m1["overflow_v"] is None


def test_parse_run_skips_report_error_none_and_tags_fmax_estimated(tmp_path: Path) -> None:
    sta_dir = tmp_path / "sta"
    sta_dir.mkdir()
    (sta_dir / "sta_summary.rpt").write_text(
        "=== EXTRACTION_MODE ===\nPOST_ROUTE_SPEF\n"
        "=== ACTUAL_CLOCK_PERIOD_NS ===\n10.0\n"
        "=== WNS_MAX ===\n8.10676\n=== WNS_MIN ===\n0.36915\n"
        "=== TNS_MAX ===\n0.0\n=== TNS_MIN ===\n0.0\n"
        "=== UNCONSTRAINED_ENDPOINTS ===\n0\n"
        "=== REPORT_ERRORS ===\nNONE\n",
        encoding="utf-8",
    )
    m = parse_run(tmp_path, None, None, sta_dir, "demo", "r1", clock_period_ns=10.0)
    assert not any("REPORT ERROR: NONE" in d.upper() for d in m["diagnostics"])
    assert m["timing"]["fmax_is_estimated"] is True
    assert "not clock-sweep validated" in m["timing"]["fmax_basis"]


def test_settings_v6_strict_defaults_and_validation(tmp_path: Path) -> None:
    mgr = SettingsManager(tmp_path / "settings.json")
    assert mgr.settings.require_zero_unconstrained is True
    assert mgr.settings.max_stdcell_area_growth_pct == 2.0
    assert mgr.settings.preferred_backend == "auto"

    bad = StudioSettings(preferred_backend="invalid", max_stdcell_area_growth_pct=-5.0)
    errs = mgr.save(bad)
    assert len(errs) >= 2


def test_sqlite_migration_creates_backup_file(tmp_path: Path) -> None:
    db_path = tmp_path / "legacy.db"
    con = sqlite3.connect(str(db_path))
    con.execute(
        "CREATE TABLE runs (run_id TEXT PRIMARY KEY, project_id TEXT, status TEXT, run_dir TEXT)"
    )
    con.commit()
    con.close()

    store = ProjectStore(db_path)
    bak = tmp_path / "legacy.db.bak_pre_migration"
    assert bak.is_file()
    with store._connect() as c:
        cols = {row["name"] for row in c.execute("PRAGMA table_info(runs)").fetchall()}
    assert "stage" in cols


def test_all_six_export_formats_reopen_cleanly(tmp_path: Path) -> None:
    metrics = {
        "design": "up_counter8",
        "run_id": "r_exp_01",
        "stage": "finish",
        "clock_period_ns": 10.0,
        "timing": {"wns_setup_ns": 8.106762, "tns_setup_ns": 0.0, "wns_hold_ns": 0.369146, "tns_hold_ns": 0.0, "achieved_fmax_mhz": 528.2, "extraction_mode": "POST_ROUTE_SPEF"},
        "area": {"die_area_um2": 3136.0, "core_area_um2": 1764.19, "design_area_um2": 359.09, "utilization_pct": 20.35},
        "power": {"internal_power_w": 4.73e-5, "switching_power_w": 1.26e-5, "leakage_power_w": 1.24e-10, "total_power_w": 5.9946e-5, "power_source": "OpenSTA estimated (default activity)"},
        "congestion": {"total_overflow": 0, "global_wirelength_um": 993.0, "max_layer_usage_pct": 5.34, "layers": [{"layer": "met1", "dir": "H", "resource": 827.27, "demand": 44.17, "usage_pct": 5.34, "overflow_total": 0}]},
        "routing": {"drt_violations": 0, "detailed_wirelength_um": 659.0, "total_vias": 268},
        "synthesis": {"cell_count": 44, "flip_flop_count": 8},
        "antenna": {"final_antenna_violations": 0},
        "feasibility": {"stage_completed": True, "execution_completed": True, "physically_feasible": True, "timing_closed": True, "verification_completed": True},
    }
    outs = export_all_formats(metrics, tmp_path, prefix="v6_check")
    assert set(outs.keys()) >= {"json", "csv", "txt", "html", "xlsx", "pdf"}

    j = json.loads(Path(outs["json"]).read_text(encoding="utf-8"))
    assert j["timing"]["wns_setup_ns"] == pytest.approx(8.106762)

    with Path(outs["csv"]).open(encoding="utf-8") as fh:
        rows = dict(list(csv.reader(fh))[1:])
    assert "8.106762 ns" in rows["Setup WNS"]
    assert "Max Avg Layer Usage" in rows

    wb = openpyxl.load_workbook(outs["xlsx"])
    assert "Summary" in wb.sheetnames
    assert "Congestion" in wb.sheetnames

    pdf_bytes = Path(outs["pdf"]).read_bytes()
    assert pdf_bytes.startswith(b"%PDF-")

    html_txt = Path(outs["html"]).read_text(encoding="utf-8")
    assert "SiliconClosure Studio v6.0" in html_txt
    assert "up_counter8" in html_txt


def test_render_gds_rejects_missing_and_empty_files(tmp_path: Path) -> None:
    rt = RuntimeManager()
    ok1, msg1 = render_gds_preview_png(rt, tmp_path / "missing.gds", tmp_path / "out.png")
    assert ok1 is False and "not found" in msg1.lower()

    empty = tmp_path / "empty.gds"
    empty.write_bytes(b"")
    ok2, msg2 = render_gds_preview_png(rt, empty, tmp_path / "out.png")
    assert ok2 is False and "empty" in msg2.lower()


def test_run_container_bash_deduplicates_same_mount(monkeypatch, tmp_path: Path) -> None:
    captured = {}

    class _FakeProc:
        def __init__(self, cmd, **kwargs):
            captured["cmd"] = cmd
            self.stdout = iter(["ok\n"])
        def wait(self):
            return 0
        def poll(self):
            return 0

    monkeypatch.setattr("shutil.which", lambda name: "docker" if name == "docker" else None)
    monkeypatch.setattr("subprocess.Popen", _FakeProc)

    rt = RuntimeManager()
    sub = tmp_path / "sub"
    sub.mkdir()
    rc, out = rt.run_container_bash("ls /gds /out", mounts={tmp_path: "/gds", sub / "..": "/out"})
    assert rc == 0
    cmd = captured["cmd"]
    vol_flags = [cmd[i + 1] for i, tok in enumerate(cmd) if tok == "-v"]
    assert len(vol_flags) == 1
    assert "/gds /gds" in cmd[-1]
