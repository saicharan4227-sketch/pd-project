#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
benchmark_stats.py — Phase 3 Statistical Comparison & CI Calculator (autonomy-v3).

Computes median, IQR, bootstrap 95% CI on median difference vs. `random`,
and Mann-Whitney U p-value (using scipy when installed). Refuses to declare
a winner without statistical significance (p < 0.05).
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

try:
    from scipy.stats import mannwhitneyu  # type: ignore
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False


def median_iqr(values: List[float]) -> Dict[str, Optional[float]]:
    if not values:
        return {"n": 0, "median": None, "q25": None, "q75": None, "iqr": None}
    arr = np.array(values, dtype=float)
    q25, med, q75 = np.percentile(arr, [25, 50, 75])
    return {
        "n": int(len(arr)),
        "median": round(float(med), 4),
        "q25": round(float(q25), 4),
        "q75": round(float(q75), 4),
        "iqr": round(float(q75 - q25), 4),
    }


def bootstrap_median_diff_ci(
    candidate: List[float],
    control: List[float],
    n_boot: int = 2000,
    seed: int = 42,
) -> Dict[str, Optional[float]]:
    if len(candidate) < 2 or len(control) < 2:
        return {"diff_median": None, "ci_low": None, "ci_high": None, "p_value": None, "significant": False}
    rng = np.random.default_rng(seed)
    c = np.array(candidate, dtype=float)
    r = np.array(control, dtype=float)
    diffs = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        diffs[i] = np.median(rng.choice(c, size=len(c), replace=True)) - np.median(rng.choice(r, size=len(r), replace=True))
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    p_val: Optional[float] = None
    if HAS_SCIPY:
        stat = mannwhitneyu(c, r, alternative="two-sided")
        p_val = round(float(stat.pvalue), 4)
    return {
        "diff_median": round(float(np.median(c) - np.median(r)), 4),
        "ci_low": round(float(lo), 4),
        "ci_high": round(float(hi), 4),
        "p_value": p_val,
        "significant": bool(p_val is not None and p_val < 0.05),
    }


def compare_against_random(by_strategy: Dict[str, List[float]]) -> Dict[str, Any]:
    ctrl = by_strategy.get("random", [])
    report: Dict[str, Any] = {}
    for strat, vals in by_strategy.items():
        entry: Dict[str, Any] = {"summary": median_iqr(vals)}
        if strat != "random" and ctrl:
            stats = bootstrap_median_diff_ci(vals, ctrl)
            entry["vs_random"] = stats
            if stats["p_value"] is None:
                entry["verdict"] = "insufficient data or scipy unavailable"
            elif not stats["significant"]:
                entry["verdict"] = f"no significant advantage observed (p={stats['p_value']})"
            else:
                direction = "higher" if (stats["diff_median"] or 0) > 0 else "lower"
                entry["verdict"] = f"significant difference ({direction}, p={stats['p_value']})"
        report[strat] = entry
    return report
