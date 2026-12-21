# SPDX-License-Identifier: MIT
"""
SiliconClosure/tests/test_siliconclosure_v4.py — Comprehensive v4.0 unit,
regression, failure-injection, and cycle-accurate FIR verification suite.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)

from SiliconClosure.database.store import ProjectStore
from SiliconClosure.design_import.validator import generate_default_sdc, validate_design_inputs
from SiliconClosure.optimization.engine import (
    ModelPerformanceMonitor,
    constrained_pareto_select,
    expected_improvement,
    rbf_surrogate_predict,
)
from SiliconClosure.reporting.exporter import export_all_formats
from SiliconClosure.runtime.manager import detect_system_resources, estimate_design_requirements
from SiliconClosure.timing.feasibility import EvaluationPolicy, evaluate_candidate
from SiliconClosure.timing.path_browser import McmmScenario, evaluate_mcmm_matrix, parse_detailed_paths
from SiliconClosure.verification.checker import correlate_with_commercial, import_commercial_report, summarize_verification
from SiliconClosure.visualization.def_parser import load_layout_from_coords_csv, load_layout_from_def
from eco.classifier import extract_paths_from_opensta
from eco.planner import EcoOptionSet, EcoState, run_eco_loop
from optimizer.pareto import compute_pareto_front, evaluate_run_feasibility
from parse_reports import parse_orfs_metrics_json, parse_run
from verify.compare_runs import evaluate_feasibility


def _s12(x: int) -> int:
    x &= 0xFFF
    return x - 0x1000 if x & 0x800 else x


def _sim_fir_fixed(events):
    """Exact cycle-accurate model matching corrected rtl/samples/pipelined_fir4.v."""
    x = [0, 0, 0, 0]
    c = [0, 0, 0, 0]
    p = [0, 0, 0, 0]
    s01 = s23 = sample_out = 0
    v1 = v2 = v3 = valid_out = 0
    outs = []
    for vi, si, c0, c1, c2, c3 in events:
        # Compute next state using current registers
        n_v1 = vi
        n_x = [si, x[0], x[1], x[2]] if vi else list(x)
        n_c = [c0, c1, c2, c3] if vi else list(c)
        n_v2 = v1
        n_p = [x[i] * c[i] for i in range(4)]
        n_v3 = v2
        n_s01 = p[0] + p[1]
        n_s23 = p[2] + p[3]
        n_vout = v3
        n_sout = s01 + s23
        x, c, p = n_x, n_c, n_p
        v1, v2, v3 = n_v1, n_v2, n_v3
        s01, s23 = n_s01, n_s23
        valid_out, sample_out = n_vout, n_sout
        outs.append((valid_out, sample_out))
    return outs


def _sim_fir_legacy_buggy(events):
    """Exact cycle-accurate model matching legacy buggy pipelined_fir4.v."""
    x = [0, 0, 0, 0]
    p = [0, 0, 0, 0]
    s01 = s23 = sample_out = 0
    v1 = v2 = valid_out = 0
    outs = []
    for vi, si, c0, c1, c2, c3 in events:
        coeffs = [c0, c1, c2, c3]
        n_x = [si, x[0], x[1], x[2]]
        n_v1 = vi
        n_p = [x[i] * coeffs[i] for i in range(4)]
        n_v2 = v1
        n_s01 = p[0] + p[1]
        n_s23 = p[2] + p[3]
        n_vout = v2  # BUG: 3 cycles instead of 4!
        n_sout = s01 + s23
        x, p = n_x, n_p
        v1, v2 = n_v1, n_v2
        s01, s23 = n_s01, n_s23
        valid_out, sample_out = n_vout, n_sout
        outs.append((valid_out, sample_out))
    return outs


def test_fir_fixed_streaming_bubbles_and_dynamic_coeffs():
    events = [
        (1, 100, 3, -2, 5, 1),
        (1, 0, 3, -2, 5, 1),
        (1, 0, 3, -2, 5, 1),
        (1, 0, 3, -2, 5, 1),
        # Poison bubbles!
        (0, -999, 77, -55, 33, -11),
        (0, 888, 99, 88, 77, 66),
        (1, 10, 2, 4, -1, 3),
        (0, 777, -100, 100, -100, 100),
        (1, -20, 2, 4, -1, 3),
    ]
    for k in range(24):
        events.append((
            1 if (k % 4 != 2) else 0,
            (k * 17) - 180,
            (k % 5) - 2,
            ((k + 1) % 7) - 3,
            ((k + 2) % 9) - 4,
            ((k + 3) % 5) - 2,
        ))
    # Signed 12-bit worst cases + flush
    events += [
        (1, -2048, -2048, -2048, -2048, -2048),
        (1, 2047, 2047, -2048, 2047, -2048),
        (0, 0, 0, 0, 0, 0),
        (0, 0, 0, 0, 0, 0),
        (0, 0, 0, 0, 0, 0),
        (0, 0, 0, 0, 0, 0),
    ]

    # Golden reference (4-cycle latency, valid-gated tap history, aligned coeffs)
    rx = [0, 0, 0, 0]
    q = [(0, 0)] * 4
    fixed_out = _sim_fir_fixed(events)
    buggy_out = _sim_fir_legacy_buggy(events)
    buggy_mismatches = 0
    for idx, (vi, si, c0, c1, c2, c3) in enumerate(events):
        if vi:
            cur_y = si * c0 + rx[0] * c1 + rx[1] * c2 + rx[2] * c3
            rx = [si, rx[0], rx[1], rx[2]]
        else:
            cur_y = 0
        q = q[1:] + [(vi, cur_y)]
        exp_v, exp_y = q[0]
        assert fixed_out[idx][0] == exp_v, f"valid mismatch at cycle {idx}"
        if exp_v:
            assert fixed_out[idx][1] == exp_y, f"sample mismatch at cycle {idx}"
        if buggy_out[idx][0] != exp_v or (exp_v and buggy_out[idx][1] != exp_y):
            buggy_mismatches += 1
    assert buggy_mismatches > 10, "Legacy FIR should clearly exhibit alignment/bubble mismatches"


def test_strict_feasibility_rejects_negative_setup_and_missing_checks():
    neg_setup = {
        "clock_period_ns": 6.5,
        "timing": {"wns_setup_ns": -0.4422, "tns_setup_ns": -2.3414, "wns_hold_ns": 0.2424, "tns_hold_ns": 0.0},
        "routing": {"drt_violations": 0},
        "antenna": {"final_antenna_violations": 0},
    }
    res = evaluate_candidate(neg_setup)
    assert res["timing_closed"] is False
    assert res["feasible"] is False
    assert res["physically_feasible"] is True
    assert res["signoff_qualification_unavailable"] is True
    assert evaluate_feasibility(neg_setup)["feasible"] is False
    assert evaluate_run_feasibility(neg_setup)["feasible"] is False

    # Pareto rejects negative-setup run
    assert compute_pareto_front([{"run_id": "bad", "status": "ok", "metrics": {**neg_setup, "area": {"die_area_um2": 100.0}, "power": {"total_power_w": 0.01}, "routing": {"drt_violations": 0, "detailed_wirelength_um": 100.0}}}]) == []

    # 2% default area policy warning
    base = {"area": {"die_area_um2": 181003.45}, "timing": {"wns_setup_ns": -0.44, "wns_hold_ns": 0.24}}
    expanded = {
        "timing": {"wns_setup_ns": 0.073, "tns_setup_ns": 0.0, "wns_hold_ns": 0.199, "tns_hold_ns": 0.0},
        "area": {"die_area_um2": 270254.42},
        "routing": {"drt_violations": 0},
    }
    ev_exp = evaluate_candidate(expanded, baseline=base, policy=EvaluationPolicy(max_die_area_growth_pct=2.0))
    assert any("die_area_growth" in w for w in ev_exp["warnings"])
    assert ev_exp["all_configured_checks_passed"] is False

    ev_fixed = evaluate_candidate(expanded, baseline=base, policy=EvaluationPolicy(fixed_footprint=True))
    assert ev_fixed["physically_feasible"] is False


def test_eco_planner_default_2pct_area_and_new_hold_violation():
    init = EcoState("base", -0.2, -1.0, 0.1, 1000.0)
    opts = [
        EcoOptionSet("area_bloat", "weak_driver", {"setup": True}),
        EcoOptionSet("intro_hold", "wire_dominated", {"setup": True}),
        EcoOptionSet("good", "balanced", {"setup": True}),
    ]
    def apply_fn(opt, _best):
        if opt.name == "area_bloat":
            return EcoState(opt.name, 0.1, 0.0, 0.1, 1030.0)  # +3% > 2% default
        if opt.name == "intro_hold":
            return EcoState(opt.name, 0.1, 0.0, -0.02, 1005.0)
        return EcoState(opt.name, 0.05, 0.0, 0.08, 1010.0)

    res = run_eco_loop(init, opts, apply_fn, max_no_improve=3)
    assert res["trace"][0]["reason"].startswith("area_budget_exceeded")
    assert res["trace"][1]["reason"] == "introduced_hold_violation"
    assert res["trace"][2]["action"] == "accepted"


def test_classifier_deduplicates_pins_and_parse_reports_honesty(tmp_path: Path):
    rpt = """
Startpoint: ff0 (rising edge-triggered flip-flop clocked by clk)
Endpoint: ff1 (rising edge-triggered flip-flop clocked by clk)
Path Group: clk
Path Type: max

  Point                                  Fanout    Cap   Slew   Incr   Path
  ---------------------------------------------------------------------------
  ff0/Q (sky130_fd_sc_hd__dfxtp_1)                       0.05   0.10   0.10 ^
  net0 (net)                                  2   0.01   0.05   0.02   0.12 ^
  _001_/A (sky130_fd_sc_hd__nand2_1)                     0.06   0.00   0.12 ^
  _001_/Y (sky130_fd_sc_hd__nand2_1)                     0.09   0.08   0.20 v
  _002_/A (NAND2_X1)                                     0.04   0.00   0.20 v
  _002_/ZN (NAND2_X1)                                    0.05   0.04   0.24 ^
  ff1/D (sky130_fd_sc_hd__dfxtp_1)                       0.05   0.00   0.24 ^
  0.24   data arrival time
  0.50   data required time
  0.26   slack (MET)
"""
    paths = extract_paths_from_opensta(rpt)
    assert len(paths) == 1
    assert paths[0]["logic_stages"] == 2  # _001_ and _002_ (deduplicated pins, excludes DFFs!)

    d_paths = parse_detailed_paths(rpt)
    assert len(d_paths) == 1
    assert d_paths[0].logic_stages == 2

    # Corrupted JSON report fails loudly under strict=True and records diagnostic
    bad_json = tmp_path / "corrupt.json"
    bad_json.write_text("{bad json", encoding="utf-8")
    with pytest.raises(ValueError):
        parse_orfs_metrics_json(bad_json, strict=True)
    assert "__parse_error__" in parse_orfs_metrics_json(bad_json)

    # Missing hold & DRC must NOT emit "clean" message
    m = parse_run(tmp_path, tmp_path, None, None, "d", "r1", clock_period_ns=10.0)
    assert any("INCOMPLETE CHECKS" in d for d in m["diagnostics"])


def test_design_import_failure_injection_and_unicode_spaces(tmp_path: Path):
    sub = tmp_path / "my design αβγ"
    sub.mkdir()
    v_ok = sub / "top_mod.v"
    v_ok.write_text("module sub_m(input a, output b); assign b = a; endmodule\nmodule top_mod(input clk, input a, output b); sub_m u0(.a(a), .b(b)); endmodule\n", encoding="utf-8")
    sdc_ok = sub / "c.sdc"
    sdc_ok.write_text(generate_default_sdc("clk", 8.0, "sky130hd"), encoding="utf-8")

    rep = validate_design_inputs([v_ok], sdc_file=sdc_ok)
    assert rep.ok is True
    assert rep.candidate_tops == ["top_mod"]
    assert "clk" in rep.clocks_found

    # Missing file
    assert validate_design_inputs([sub / "nope.v"]).ok is False
    # Wrong top module
    assert validate_design_inputs([v_ok], top_module="missing_top").ok is False
    # Unbalanced begin/end
    v_bad = sub / "bad.v"
    v_bad.write_text("module bad(input a); always @(*) begin endmodule\n", encoding="utf-8")
    assert validate_design_inputs([v_bad]).ok is False
    # Empty SDC
    sdc_bad = sub / "empty.sdc"
    sdc_bad.write_text("", encoding="utf-8")
    assert validate_design_inputs([v_ok], sdc_file=sdc_bad).ok is False


def test_sqlite_store_lifecycle_and_archive(tmp_path: Path):
    store = ProjectStore(db_path=tmp_path / "sc.db")
    rtl = tmp_path / "tiny.v"
    rtl.write_text("module tiny(input clk, output reg q); always @(posedge clk) q <= 1'b0; endmodule\n", encoding="utf-8")
    proj = store.create_project(name="Demo Proj", top_module="tiny", platform="sky130hd", clock_period_ns=10.0, input_files=[rtl])
    assert len(store.list_projects()) == 1
    rid, rdir = store.allocate_run_dir(proj["project_id"], "base")
    store.record_run(
        project_id=proj["project_id"], run_id=rid, run_dir=rdir, status="ok",
        metrics={"clock_period_ns": 10.0, "timing": {"wns_setup_ns": 2.0, "tns_setup_ns": 0.0, "wns_hold_ns": 0.2, "tns_hold_ns": 0.0},
                 "area": {"die_area_um2": 1000.0}, "power": {"total_power_w": 0.001},
                 "routing": {"drt_violations": 0}, "feasibility": {"timing_closed": True, "physically_feasible": True}},
    )
    assert len(store.list_runs(proj["project_id"])) == 1
    dup = store.duplicate_project(proj["project_id"], "Demo Copy")
    assert dup["project_id"] != proj["project_id"]
    z = store.archive_project(proj["project_id"], tmp_path / "arch.zip")
    assert z.is_file() and z.stat().st_size > 100
    restored = store.restore_project(z, dest_dir=tmp_path / "restored")
    assert restored["top_module"] == "tiny"


def test_ml_monitor_surrogate_and_mcmm():
    mon = ModelPerformanceMonitor(consecutive_miss_limit=3)
    assert mon.record("gp", 1.0, 2.0) is True
    assert mon.record("gp", 1.5, 2.0) is True
    assert mon.record("gp", 1.8, 2.0) is False
    assert "gp" in mon.disabled_models

    X = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    y = np.array([1.0, 2.0, 1.5])
    mu, sig = rbf_surrogate_predict(X, y, np.array([[0.5, 0.5]]))
    ei = expected_improvement(mu, sig, float(np.max(y)))
    assert np.isfinite(mu[0]) and sig[0] > 0 and ei[0] >= 0

    sc = [
        McmmScenario("tt", "func", "TT", 1.8, 25.0, "tt.lib", "nom", "c.sdc", True, 0.5, 0.0, 0.1, 0.0, 0, "PASS"),
        McmmScenario("ss", "func", "SS", 1.6, 100.0, "ss.lib", "max", "c.sdc", True, None, None, None, None, None, "PENDING"),
    ]
    assert evaluate_mcmm_matrix(sc)["mcmm_closed"] is False


def test_def_parser_exporter_and_commercial_correlation(tmp_path: Path):
    def_p = tmp_path / "sample.def"
    def_p.write_text(
        "VERSION 5.8 ;\nUNITS DISTANCE MICRONS 1000 ;\nDIEAREA ( 0 0 ) ( 10000 10000 ) ;\n"
        "COMPONENTS 2 ;\n- u1 sky130_fd_sc_hd__nand2_1 + PLACED ( 1000 2000 ) N ;\n"
        "- ff1 sky130_fd_sc_hd__dfxtp_1 + PLACED ( 4000 5000 ) N ;\nEND COMPONENTS\n",
        encoding="utf-8",
    )
    ld = load_layout_from_def(def_p)
    assert ld.die_bbox == (0.0, 0.0, 10.0, 10.0)
    assert len(ld.cells) == 2

    csv_p = tmp_path / "cell_coords.csv"
    csv_p.write_text("name,master,x_um,y_um,w_um,h_um,orient,is_ff,is_physical\nu1,nand2,1.0,2.0,1.5,2.72,N,0,0\n", encoding="utf-8")
    lc = load_layout_from_coords_csv(csv_p)
    assert len(lc.cells) == 1

    metrics = {
        "design": "demo", "run_id": "r1", "clock_period_ns": 10.0,
        "timing": {"wns_setup_ns": 1.2, "tns_setup_ns": 0.0, "wns_hold_ns": 0.2, "tns_hold_ns": 0.0},
        "area": {"design_area_um2": 500.0, "die_area_um2": 900.0},
        "power": {"total_power_w": 0.002, "power_source": "Vectorless OpenSTA"},
        "routing": {"drt_violations": 0, "detailed_wirelength_um": 1200.0},
        "congestion": {"total_overflow": 0, "layers": []},
        "feasibility": {"execution_completed": True, "physically_feasible": True, "timing_closed": True},
    }
    exported = export_all_formats(metrics, tmp_path / "exports", prefix="demo")
    for fmt in ("json", "csv", "txt", "html", "xlsx", "pdf"):
        assert fmt in exported and Path(exported[fmt]).stat().st_size > 100

    comm_p = tmp_path / "pt.rpt"
    comm_p.write_text("Setup WNS: 1.000\nHold WNS: 0.180\nTotal Cell Area: 510.0\n", encoding="utf-8")
    comm = import_commercial_report(comm_p, "PrimeTime")
    rows = correlate_with_commercial(metrics, comm)
    wns_row = next(r for r in rows if r["metric"] == "Setup WNS (ns)")
    assert abs(wns_row["abs_diff"] - 0.2) < 1e-5

    ver = summarize_verification(metrics)
    assert ver["power_classification"] == "vectorless_estimate"


def test_system_resource_estimator():
    sr = detect_system_resources(ROOT)
    assert sr.cpu_count >= 1
    assert sr.disk_free_gb > 0
    assert estimate_design_requirements(500)["tier"] == "small"
    assert estimate_design_requirements(80000)["tier"] == "very_large"
