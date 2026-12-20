#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
Comprehensive unit & acceptance tests for autonomy-v2 (Layers A, B, and C).
Run with: python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from verify.validate_schema import validate_file, validate_object
from verify.provenance import capture_provenance
from verify.compare_runs import compare_metrics, evaluate_feasibility
from optimizer.space import load_search_space, validate_config
from optimizer.strategies import build_strategy, spearman_rank_correlation
from optimizer.pareto import compute_pareto_front, evaluate_run_feasibility, rank_runs
from eco.classifier import classify_path, evaluate_classifier_metrics, summarize_diagnosis
from eco.planner import EcoState, plan_eco_options, run_eco_loop


METRICS_SCHEMA = REPO_ROOT / "schemas" / "metrics.schema.json"
PROV_SCHEMA = REPO_ROOT / "schemas" / "provenance.schema.json"


class TestLayerCSchemasAndClaimGate(unittest.TestCase):
    def test_real_artifacts_match_schema(self) -> None:
        for rel in [
            "verified_outputs/stage1_alu8/metrics.json",
            "verified_outputs/stage2_simd_mac/baseline_metrics.json",
            "verified_outputs/stage2_simd_mac/best_metrics.json",
        ]:
            fp = REPO_ROOT / rel
            if fp.is_file():
                errs = validate_file(fp, METRICS_SCHEMA)
                self.assertEqual(errs, [], f"Schema errors in {rel}: {errs}")

    def test_corrupted_metrics_fails_loudly(self) -> None:
        bad = {
            "design": "broken",
            "run_id": "bad0",
            "clock_period_ns": -5.0,  # invalid negative period
            "timing": {"wns_setup_ns": "not_a_number"},  # missing keys & wrong type
            "power": {"total_power_w": -1.0},  # missing power_source & negative
            "area": {},
            "routing": {"drt_violations": -3},
        }
        schema = json.loads(METRICS_SCHEMA.read_text(encoding="utf-8"))
        errs = validate_object(bad, schema)
        self.assertGreaterEqual(len(errs), 5, f"Expected loud failures, got: {errs}")

    def test_provenance_schema_valid(self) -> None:
        rec = capture_provenance(
            design="simd_mac_engine",
            platform="sky130hd",
            clock_period_ns=6.5,
            random_seed=42,
            strategy="gp_ei",
            config={"CORE_UTILIZATION": 34},
            repo_root=REPO_ROOT,
        )
        schema = json.loads(PROV_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(validate_object(rec, schema), [])

    def test_compare_runs_flags_real_die_area_confound(self) -> None:
        base = json.loads((REPO_ROOT / "verified_outputs/stage2_simd_mac/baseline_metrics.json").read_text(encoding="utf-8"))
        best = json.loads((REPO_ROOT / "verified_outputs/stage2_simd_mac/best_metrics.json").read_text(encoding="utf-8"))
        table, warnings = compare_metrics(base, best)
        self.assertIn("Setup WNS", table)
        self.assertTrue(any("Die area increased" in w for w in warnings), f"Expected die-area warning, got: {warnings}")

    def test_compare_runs_flags_unfair_clock_and_noise(self) -> None:
        a = {
            "design": "d1", "run_id": "a", "clock_period_ns": 6.5,
            "timing": {"wns_setup_ns": -0.10, "tns_setup_ns": -0.2, "wns_hold_ns": 0.1, "tns_hold_ns": 0.0},
            "power": {"total_power_w": 0.01, "power_source": "OpenSTA est."},
            "area": {"design_area_um2": 100.0, "die_area_um2": 200.0},
            "congestion": {"total_overflow": 0}, "routing": {"drt_violations": 0},
        }
        b = {
            "design": "d2", "run_id": "b", "clock_period_ns": 8.0,
            "timing": {"wns_setup_ns": -0.098, "tns_setup_ns": -0.19, "wns_hold_ns": 0.1, "tns_hold_ns": 0.0},
            "power": {"total_power_w": 0.012, "power_source": "OpenSTA est."},
            "area": {"design_area_um2": 100.0, "die_area_um2": 200.0},
            "congestion": {"total_overflow": 0}, "routing": {"drt_violations": 0},
        }
        _, warnings = compare_metrics(a, b)
        joined = " ".join(warnings)
        self.assertIn("different designs", joined)
        self.assertIn("different clock periods", joined)
        self.assertIn("< 5 ps", joined)
        self.assertIn("Estimated total power increased", joined)


class TestLayerAOptimizerAndFeasibility(unittest.TestCase):
    def test_all_strategies_return_valid_configs(self) -> None:
        specs = load_search_space()
        self.assertGreaterEqual(len(specs), 8)
        for name in ["default", "random", "sobol", "gp_ei", "tpe", "successive_halving"]:
            strat = build_strategy(name, specs, seed=7)
            for step in range(6):
                cfg = strat.suggest(step)
                errs = validate_config(cfg, specs)
                self.assertEqual(errs, [], f"{name} step {step} invalid: {errs}")
                strat.observe(cfg, float(step) * 0.5)

    def test_infeasible_run_never_ranked_first_or_pareto(self) -> None:
        runs = [
            {
                "run_id": "infeasible_drc", "status": "ok",
                "metrics": {
                    "clock_period_ns": 6.5,
                    "timing": {"wns_setup_ns": 2.0, "wns_hold_ns": 0.2, "effective_period_ns": 4.5},
                    "area": {"die_area_um2": 1000.0}, "power": {"total_power_w": 0.001},
                    "routing": {"drt_violations": 5, "detailed_wirelength_um": 100.0},
                    "antenna": {"final_antenna_violations": 0},
                },
            },
            {
                "run_id": "infeasible_hold", "status": "ok",
                "metrics": {
                    "clock_period_ns": 6.5,
                    "timing": {"wns_setup_ns": 1.5, "wns_hold_ns": -0.05, "effective_period_ns": 5.0},
                    "area": {"die_area_um2": 1200.0}, "power": {"total_power_w": 0.002},
                    "routing": {"drt_violations": 0, "detailed_wirelength_um": 120.0},
                    "antenna": {"final_antenna_violations": 0},
                },
            },
            {
                "run_id": "feasible_closed", "status": "ok",
                "metrics": {
                    "clock_period_ns": 6.5,
                    "timing": {"wns_setup_ns": 0.1, "wns_hold_ns": 0.1, "effective_period_ns": 6.4},
                    "area": {"die_area_um2": 5000.0}, "power": {"total_power_w": 0.02},
                    "routing": {"drt_violations": 0, "detailed_wirelength_um": 500.0},
                    "antenna": {"final_antenna_violations": 0},
                },
            },
        ]
        ranked = rank_runs(runs)
        self.assertEqual(ranked[0]["run_id"], "feasible_closed")
        self.assertEqual(compute_pareto_front(runs), ["feasible_closed"])

    def test_successive_halving_and_rank_correlation(self) -> None:
        specs = load_search_space()
        sh = build_strategy("successive_halving", specs, seed=11)
        cands = [("a", -0.8), ("b", -0.1), ("c", 0.2), ("d", -0.5)]
        promoted, pruned = sh.prune_candidates(cands, keep_fraction=0.5)
        self.assertEqual(promoted, ["c", "b"])
        self.assertEqual(pruned, ["d", "a"])
        rho = spearman_rank_correlation([-0.8, -0.5, -0.1, 0.2], [-0.7, -0.4, 0.0, 0.3])
        self.assertAlmostEqual(rho, 1.0, places=3)


class TestLayerBEcoClassifierAndRollback(unittest.TestCase):
    def test_injected_fault_classifier_precision_recall(self) -> None:
        injected = [
            {"max_fanout": 28, "wire_delay_share": 0.10, "max_slew_ns": 0.15, "logic_stages": 10, "pure_clock_skew_ns": 0.02, "ground_truth": ["high_fanout"]},
            {"max_fanout": 4,  "wire_delay_share": 0.62, "max_slew_ns": 0.12, "logic_stages": 8,  "pure_clock_skew_ns": 0.02, "ground_truth": ["wire_dominated"]},
            {"max_fanout": 3,  "wire_delay_share": 0.15, "max_slew_ns": 0.55, "logic_stages": 9,  "pure_clock_skew_ns": 0.03, "ground_truth": ["weak_driver"]},
            {"max_fanout": 5,  "wire_delay_share": 0.20, "max_slew_ns": 0.18, "logic_stages": 30, "pure_clock_skew_ns": 0.04, "ground_truth": ["deep_logic"]},
            {"max_fanout": 4,  "wire_delay_share": 0.18, "max_slew_ns": 0.12, "logic_stages": 11, "pure_clock_skew_ns": 0.20, "ground_truth": ["clock_skew"]},
            {"max_fanout": 20, "wire_delay_share": 0.50, "max_slew_ns": 0.10, "logic_stages": 12, "pure_clock_skew_ns": 0.02, "ground_truth": ["high_fanout", "wire_dominated"]},
        ]
        report = evaluate_classifier_metrics(injected)
        for lbl, stats in report.items():
            self.assertEqual(stats["precision"], 1.0, f"{lbl}: {stats}")
            self.assertEqual(stats["recall"], 1.0, f"{lbl}: {stats}")
        opts = plan_eco_options(summarize_diagnosis(injected))
        self.assertGreaterEqual(len(opts), 3)

    def test_eco_loop_rolls_back_on_regression_illegal_and_equiv_fail(self) -> None:
        init = EcoState("pre_eco", wns_setup_ns=-0.40, tns_setup_ns=-2.0, wns_hold_ns=0.10, area_um2=10000.0)
        opts = plan_eco_options({"high_fanout": 3, "wire_dominated": 2, "weak_driver": 1})

        # Case 1: worsening WNS must roll back
        res_reg = run_eco_loop(
            init, opts,
            lambda opt, cur: EcoState(opt.name, -0.55, -2.8, 0.10, 10100.0, legal=True, equiv_ok=True),
        )
        self.assertEqual(res_reg["final"]["wns_setup_ns"], -0.40)
        self.assertEqual(res_reg["trace"][0]["action"], "rollback")
        self.assertEqual(res_reg["trace"][0]["reason"], "setup_wns_regressed")

        # Case 2: equivalence failure must roll back and flag equivalence_failed
        res_eq = run_eco_loop(
            init, opts,
            lambda opt, cur: EcoState(opt.name, 0.25, 0.0, 0.20, 10050.0, legal=True, equiv_ok=False),
        )
        self.assertTrue(res_eq["equivalence_failed"])
        self.assertEqual(res_eq["final"]["wns_setup_ns"], -0.40)

        # Case 3: area budget exceeded must roll back
        res_area = run_eco_loop(
            init, opts,
            lambda opt, cur: EcoState(opt.name, 0.10, 0.0, 0.15, 12000.0, legal=True, equiv_ok=True),
            max_area_growth_pct=5.0,
        )
        self.assertEqual(res_area["final"]["wns_setup_ns"], -0.40)
        self.assertIn("area_budget_exceeded", res_area["trace"][0]["reason"])


if __name__ == "__main__":
    unittest.main()
