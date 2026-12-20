#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Unit & acceptance tests for autonomy-v3 additions (Phases 1–6)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from verify.claim_audit import run_audit
from analysis.ablation_report import compute_factorial_effects, render_ablation_md
from analysis.benchmark_stats import compare_against_random
from eco.classifier import check_discrimination
from ptc.cli import evaluate_autoclose_outcome


class TestV3TruthAndAblation(unittest.TestCase):
    def test_claim_audit_passes_repo(self) -> None:
        self.assertEqual(run_audit(REPO_ROOT), [])

    def test_ablation_main_effects_and_interaction(self) -> None:
        cells = {
            "A0_baseline": {"timing": {"wns_setup_ns": -0.44}},
            "A1_abc_only": {"timing": {"wns_setup_ns": 0.02}},
            "A2_util_only": {"timing": {"wns_setup_ns": -0.34}},
            "A3_both": {"timing": {"wns_setup_ns": 0.08}},
        }
        eff = compute_factorial_effects(cells)
        self.assertAlmostEqual(eff["abc_main_effect_ns"], 0.44, places=3)
        self.assertAlmostEqual(eff["util_main_effect_ns"], 0.08, places=3)
        self.assertAlmostEqual(eff["interaction_ns"], -0.04, places=3)
        md = render_ablation_md(cells)
        self.assertIn("ALREADY closed setup timing", md)
        self.assertIn("UNAVAILABLE", md)  # A4..A6 missing cells marked loudly

    def test_benchmark_stats_reports_ci_and_verdict(self) -> None:
        res = compare_against_random({
            "random": [-0.30, -0.28, -0.25, -0.31, -0.27],
            "gp_ei": [-0.29, -0.26, -0.27, -0.30, -0.25],
        })
        self.assertIn("vs_random", res["gp_ei"])
        self.assertIn("ci_low", res["gp_ei"]["vs_random"])
        self.assertIn("verdict", res["gp_ei"])

    def test_classifier_discrimination_guard_warns_above_80pct(self) -> None:
        same_paths = [{"labels": ["weak_driver", "deep_logic"]} for _ in range(10)]
        out = check_discrimination(same_paths, max_identical_fraction=0.80)
        self.assertFalse(out["discriminative"])
        self.assertIsNotNone(out["warning"])

        mixed_paths = (
            [{"labels": ["high_fanout"]} for _ in range(4)]
            + [{"labels": ["wire_dominated"]} for _ in range(3)]
            + [{"labels": ["deep_logic"]} for _ in range(3)]
        )
        out2 = check_discrimination(mixed_paths, max_identical_fraction=0.80)
        self.assertTrue(out2["discriminative"])

    def test_ptc_autoclose_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "decision_log.jsonl"
            closed_m = {
                "timing": {"wns_setup_ns": 0.05, "wns_hold_ns": 0.10},
                "routing": {"drt_violations": 0},
                "antenna": {"final_antenna_violations": 0},
            }
            not_closed_m = {
                "timing": {"wns_setup_ns": -0.20, "wns_hold_ns": 0.10},
                "routing": {"drt_violations": 0},
                "antenna": {"final_antenna_violations": 0},
            }
            self.assertEqual(evaluate_autoclose_outcome(closed_m, decision_log_path=log), 0)
            self.assertEqual(evaluate_autoclose_outcome(not_closed_m, decision_log_path=log), 2)
            self.assertEqual(evaluate_autoclose_outcome(None, tool_ok=False, decision_log_path=log), 3)
            self.assertEqual(evaluate_autoclose_outcome({}, schema_valid=False, decision_log_path=log), 4)
            lines = log.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 4)
            self.assertEqual(json.loads(lines[0])["exit_code"], 0)
            self.assertEqual(json.loads(lines[3])["exit_code"], 4)


if __name__ == "__main__":
    unittest.main()
