#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
test_eng_hardening_v6.py — Comprehensive engineering hardening tests (eng-hardening-v6).

Covers:
  - Defensive report parsing with REAL golden logs from verified_outputs/
  - Null preservation, NaN/Inf rejection, schema validation, Netgen LVS parsing
  - Score function exactness, hard die-growth (>5%) & utilization (>75%) constraints
  - Rule-based util-sweep strategy & multi-seed mean/std aggregation
  - Feature importance n >= 20 gate & winning-trial explainability
  - Fail-fast + equivalence gate blocking "ok" on null metrics or equiv FAIL
  - Implementation checks vs LVS UNSUPPORTED (never PASS when unavailable)
  - PicoRV32 benchmark files, ISC license & SHA-256 verification
  - Dashboard HTML/JS callout, zero-crossing slack, & backward-compatibility smoke
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import ai_optimizer  # noqa: E402
from optimizer.strategies import build_strategy  # noqa: E402
from optimizer.space import load_search_space, validate_config  # noqa: E402
from parse_reports import (  # noqa: E402
    PARSER_VERSION,
    SCHEMA_VERSION,
    parse_drv_breakdown,
    parse_grt_congestion,
    parse_netgen_lvs_report,
    parse_orfs_metrics_json,
    parse_power_report,
    parse_sta_summary,
    parse_unconstrained_endpoints,
    validate_metrics_defensive,
)
from verify.equiv_check import run_yosys_equivalence  # noqa: E402
from verify.physical_checks import build_verification_summary  # noqa: E402


class TestParserGoldenAndDefensive(unittest.TestCase):
    def test_golden_sta_summary_from_verified_outputs(self) -> None:
        fp = REPO_ROOT / "verified_outputs/stage2_simd_mac/baseline_sta_reports/sta_summary.rpt"
        self.assertTrue(fp.is_file(), f"Missing golden fixture: {fp}")
        parsed = parse_sta_summary(fp.read_text(encoding="utf-8"))
        self.assertAlmostEqual(parsed["wns_setup_ns"], -0.442245808, places=6)
        self.assertAlmostEqual(parsed["wns_hold_ns"], 0.242384008, places=6)
        self.assertAlmostEqual(parsed["tns_setup_ns"], -2.341372939, places=6)
        self.assertAlmostEqual(parsed["die_area_um2"], 181003.45, places=2)
        self.assertAlmostEqual(parsed["design_area_um2"], 98339.32, places=2)
        self.assertEqual(parsed["logic_cell_count"], 8767)
        self.assertEqual(parsed["flip_flop_count"], 727)

    def test_golden_power_report_from_verified_outputs(self) -> None:
        fp = REPO_ROOT / "verified_outputs/stage2_simd_mac/baseline_sta_reports/power.rpt"
        parsed = parse_power_report(fp.read_text(encoding="utf-8"))
        self.assertAlmostEqual(parsed["internal_power_w"], 1.217911e-02, places=7)
        self.assertAlmostEqual(parsed["switching_power_w"], 9.346048e-03, places=7)
        self.assertAlmostEqual(parsed["leakage_power_w"], 4.455374e-08, places=11)
        self.assertAlmostEqual(parsed["total_power_w"], 2.152520e-02, places=7)
        self.assertIn("pre-silicon", parsed["power_source"].lower())

    def test_golden_grt_congestion_preserves_null_hv_overflow(self) -> None:
        fp = REPO_ROOT / "verified_outputs/stage2_simd_mac/baseline_5_1_grt.log"
        parsed = parse_grt_congestion(fp.read_text(encoding="utf-8"))
        self.assertEqual(parsed["total_overflow"], 0)
        self.assertTrue(len(parsed["layers"]) > 0)
        # CUGR does not emit separate H/V overflow columns — must stay None (never fake 0!)
        self.assertIsNone(parsed["layers"][0]["overflow_h"])
        self.assertIsNone(parsed["layers"][0]["overflow_v"])

    def test_golden_netgen_lvs_pos_and_neg_reports(self) -> None:
        pos = REPO_ROOT / "verified_outputs/v6_stabilize/netgen_lvs_smoke/pos/lvs_report.txt"
        neg = REPO_ROOT / "verified_outputs/v6_stabilize/netgen_lvs_smoke/neg/lvs_report.txt"
        self.assertEqual(parse_netgen_lvs_report(pos.read_text(encoding="utf-8"))["status"], "PASS")
        self.assertEqual(parse_netgen_lvs_report(neg.read_text(encoding="utf-8"))["status"], "FAIL")
        self.assertEqual(parse_netgen_lvs_report("")["status"], "NOT_EXECUTED")
        self.assertEqual(parse_netgen_lvs_report("random text without verdict")["status"], "ERROR")

    def test_drv_breakdown_and_unconstrained_parser(self) -> None:
        drv_txt = """
max slew
pinA (VIOLATED)
pinB (VIOLATED)
max capacitance
pinC (VIOLATED)
max fanout
pinD (MET)
"""
        b = parse_drv_breakdown(drv_txt)
        self.assertEqual(b["max_slew_violations"], 2)
        self.assertEqual(b["max_cap_violations"], 1)
        self.assertEqual(b["max_fanout_violations"], 0)
        self.assertEqual(b["drv_violator_lines"], 3)
        self.assertIsNone(parse_drv_breakdown("")["drv_violator_lines"])

        cs_txt = "Found 2 input ports without input delay\nFound 1 output port without output delay\n3 unconstrained endpoints\n"
        u = parse_unconstrained_endpoints(cs_txt)
        self.assertEqual(u["unconstrained_endpoint_count"], 3)
        self.assertEqual(u["no_input_delay_count"], 2)
        self.assertEqual(u["no_output_delay_count"], 1)

    def test_defensive_validation_rejects_nan_and_corrupted_json(self) -> None:
        base = json.loads((REPO_ROOT / "verified_outputs/stage2_simd_mac/baseline_metrics.json").read_text(encoding="utf-8"))
        ok, errs = validate_metrics_defensive(base, stage="finish")
        self.assertTrue(ok, f"Real baseline_metrics.json should pass: {errs}")

        bad = json.loads(json.dumps(base))
        bad["timing"]["wns_setup_ns"] = float("nan")
        bad["power"]["total_power_w"] = -0.01
        bad["area"]["utilization_pct"] = 140.0
        bad["routing"]["drt_violations"] = -2
        ok2, errs2 = validate_metrics_defensive(bad, stage="finish")
        self.assertFalse(ok2)
        self.assertGreaterEqual(len(errs2), 4)

        with tempfile.TemporaryDirectory() as td:
            corrupt = Path(td) / "corrupt.json"
            corrupt.write_text("{bad json", encoding="utf-8")
            self.assertIn("__parse_error__", parse_orfs_metrics_json(corrupt))
            with self.assertRaises(ValueError):
                parse_orfs_metrics_json(corrupt, strict=True)

        self.assertEqual(PARSER_VERSION, "2.1.0")
        self.assertEqual(SCHEMA_VERSION, "1.1")


class TestOptimizerHardeningAndConstraints(unittest.TestCase):
    def setUp(self) -> None:
        self.base = json.loads((REPO_ROOT / "verified_outputs/stage2_simd_mac/baseline_metrics.json").read_text(encoding="utf-8"))
        self.best = json.loads((REPO_ROOT / "verified_outputs/stage2_simd_mac/best_metrics.json").read_text(encoding="utf-8"))

    def test_score_breakdown_sums_exactly_and_rejects_49pct_die_growth(self) -> None:
        bd = ai_optimizer.compute_ppa_score_breakdown(self.best, self.base, max_die_growth_pct=5.0, allow_die_growth=False)
        self.assertAlmostEqual(sum(bd["terms"].values()), bd["total_score"], places=3)
        self.assertFalse(bd["feasible"])
        self.assertTrue(any("die_area_growth_exceeded" in r for r in bd["rejection_reasons"]))
        self.assertGreater(bd["die_growth_pct"], 45.0)
        self.assertLess(bd["terms"]["die_growth_penalty"], -500.0)

        # Opt-in flag disables die growth rejection
        bd_opt_in = ai_optimizer.compute_ppa_score_breakdown(self.best, self.base, max_die_growth_pct=5.0, allow_die_growth=True)
        self.assertEqual(bd_opt_in["terms"]["die_growth_penalty"], 0.0)
        self.assertTrue(bd_opt_in["feasible"])

    def test_missing_timing_metric_scores_minus_1e6_and_fails_gate(self) -> None:
        broken = json.loads(json.dumps(self.best))
        broken["timing"]["wns_setup_ns"] = None
        bd = ai_optimizer.compute_ppa_score_breakdown(broken, self.base)
        self.assertEqual(bd["total_score"], -1e6)
        self.assertFalse(bd["feasible"])

        passed, stage, _ = ai_optimizer.check_trial_gate(broken, require_equiv=False)
        self.assertFalse(passed)
        self.assertEqual(stage, "metrics_gate")

    def test_equiv_gate_blocks_ok_unless_explicit_pass(self) -> None:
        passed_no_eq, st1, _ = ai_optimizer.check_trial_gate(self.best, equiv_rtl_to_synth=None, require_equiv=True)
        self.assertFalse(passed_no_eq)
        self.assertEqual(st1, "equiv_rtl_to_synth")

        fail_eq = {"status": "FAIL", "detail": "2 unproven cells"}
        pass_eq = {"status": "PASS", "detail": "8/8 proven"}
        passed_fail, st2, _ = ai_optimizer.check_trial_gate(
            self.best, equiv_rtl_to_synth=pass_eq, equiv_synth_to_final=fail_eq, require_equiv=True
        )
        self.assertFalse(passed_fail)
        self.assertEqual(st2, "equiv_synth_to_final")

        passed_ok, st3, _ = ai_optimizer.check_trial_gate(
            self.best, equiv_rtl_to_synth=pass_eq, equiv_synth_to_final=pass_eq, require_equiv=True
        )
        self.assertTrue(passed_ok)
        self.assertIsNone(st3)

    def test_rule_based_strategy_and_multiseed_stats(self) -> None:
        specs = load_search_space()
        strat = build_strategy("rule_based", specs, seed=42)
        for i in range(12):
            cfg = strat.suggest(i)
            self.assertEqual(validate_config(cfg, specs), [])

        rb = ai_optimizer.propose_rule_based_candidate(0, max_die_growth_pct=5.0)
        self.assertIn("CORE_UTILIZATION", rb)
        self.assertGreaterEqual(rb["CORE_UTILIZATION"], 47)

        hist = [
            {"run_id": "a1", "strategy_group": "random", "seed": 42, "status": "ok", "score": -10.0, "score_breakdown": {"feasible": False}, "metrics": self.base},
            {"run_id": "a2", "strategy_group": "random", "seed": 101, "status": "ok", "score": -5.0, "score_breakdown": {"feasible": False}, "metrics": self.base},
            {"run_id": "b1", "strategy_group": "gp_ei", "seed": 42, "status": "ok", "score": 5.0, "score_breakdown": {"feasible": True}, "metrics": self.best},
        ]
        agg = ai_optimizer.aggregate_strategy_stats(hist)
        self.assertAlmostEqual(agg["random"]["best_score_across_seeds"]["mean"], -7.5, places=3)
        self.assertGreater(agg["random"]["best_score_across_seeds"]["std"], 0.0)
        self.assertEqual(agg["gp_ei"]["feasible_trials"], 1)

    def test_feature_importance_suppressed_below_20_runs(self) -> None:
        few = [{"status": "ok", "score": float(i), "params": dict(ai_optimizer.BASELINE_PARAMS)} for i in range(10)]
        self.assertEqual(ai_optimizer.compute_feature_importance(few), [])

    def test_explainability_flags_zero_crossing_slack(self) -> None:
        ex = ai_optimizer.build_explainability_report(
            {"run_id": "iter04", "strategy": "gp_ei", "seed": 42, "params": dict(ai_optimizer.BASELINE_PARAMS), "metrics": self.best, "score_breakdown": {}},
            {"metrics": self.base},
        )
        self.assertTrue(ex["absolute_deltas_vs_baseline"]["setup_wns_crosses_zero"])
        self.assertAlmostEqual(ex["absolute_deltas_vs_baseline"]["setup_wns_delta_ns"], 0.5152, places=3)


class TestVerificationAndBenchmarkAndDashboard(unittest.TestCase):
    def test_verification_never_marks_unavailable_lvs_as_pass(self) -> None:
        best = json.loads((REPO_ROOT / "verified_outputs/stage2_simd_mac/best_metrics.json").read_text(encoding="utf-8"))
        vf = build_verification_summary(best)
        self.assertEqual(vf["implementation_checks"]["openroad_drt_drc"]["category"], "implementation_check")
        self.assertEqual(vf["implementation_checks"]["openroad_drt_drc"]["status"], "PASS")
        self.assertNotEqual(vf["lvs"]["netgen_lvs"]["status"], "PASS")
        self.assertNotEqual(vf["physical_drc"]["magic_drc"]["status"], "PASS")
        self.assertEqual(vf["foundry_signoff"]["status"], "UNSUPPORTED")

    def test_equiv_check_unavailable_never_fakes_pass(self) -> None:
        if shutil.which("yosys") is None:
            res = run_yosys_equivalence(
                gold_files=[REPO_ROOT / "rtl/pipelined_alu8/pipelined_alu8.v"],
                gate_file=REPO_ROOT / "rtl/pipelined_alu8/pipelined_alu8.v",
                top_module="pipelined_alu8",
                liberty_files=[],
            )
            self.assertEqual(res["status"], "UNAVAILABLE")

    def test_picorv32_benchmark_integrity_and_license(self) -> None:
        p_dir = REPO_ROOT / "rtl/picorv32"
        for fname in ("picorv32.v", "COPYING", "constraint.sdc", "NOTICE.md"):
            self.assertTrue((p_dir / fname).is_file(), f"Missing {fname}")
        self.assertTrue((REPO_ROOT / "flows/orfs_configs/picorv32/config.mk").is_file())
        self.assertTrue((REPO_ROOT / "flows/orfs_configs/pipelined_fir4/config.mk").is_file())
        sha = hashlib.sha256((p_dir / "picorv32.v").read_bytes()).hexdigest().upper()
        self.assertEqual(sha, "0836050971B3C6CDD28AC3B1E5719A67FB645161912BEF1E472E63995CEB0622")
        self.assertIn("ISC License", (p_dir / "COPYING").read_text(encoding="utf-8"))

    def test_dashboard_callouts_backcompat_and_js_syntax(self) -> None:
        html = (REPO_ROOT / "dashboard/index.html").read_text(encoding="utf-8")
        js = (REPO_ROOT / "dashboard/app.js").read_text(encoding="utf-8")
        self.assertIn("Die area trade-off", html)
        self.assertIn("Estimated power only", html)
        self.assertIn("Verification Status", html)
        self.assertIn("Strategy Comparison", html)
        self.assertIn("Winning Trial Explainability", html)
        self.assertIn("slackDelta", js)
        self.assertIn("crosses 0; abs only", js)

        # Ensure existing legacy results.json still has expected keys for backward compatibility
        rj = json.loads((REPO_ROOT / "dashboard/data/results.json").read_text(encoding="utf-8"))
        self.assertIn("stage2_simd_mac", rj)
        self.assertIn("stage1_alu8", rj)

        node = shutil.which("node")
        if node:
            proc = subprocess.run([node, "--check", str(REPO_ROOT / "dashboard/app.js")], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"node --check failed: {proc.stderr}")


if __name__ == "__main__":
    unittest.main()
