# Verified Results & Controls (`docs/RESULTS.md`)

**Branch:** `autonomy-v2`
**Claim Gate:** Generated strictly from raw artifacts checked by `scripts/verify/validate_schema.py` and `scripts/verify/compare_runs.py`.
**Power Note:** All power figures are **vectorless OpenSTA estimates** (Liberty `tt_025C_1v80` + default switching activity), **not** measured silicon power.

---

## 1. Existing Verified Baseline vs. `iter04_gaussian` (`simd_mac_engine`, 6.5 ns, `sky130hd`)

Source artifacts:
- Baseline: `verified_outputs/stage2_simd_mac/baseline_metrics.json` (raw STA: `baseline_sta_reports/sta_summary.rpt`, `power.rpt`, `clock_skew_setup.rpt`, `baseline_5_1_grt.log`)
- Candidate: `verified_outputs/stage2_simd_mac/best_metrics.json` (raw STA: `best_sta_reports/sta_summary.rpt`, `power.rpt`, `clock_skew_setup.rpt`, `best_5_1_grt.log`, `best_5_2_route.log`)

Output of `python scripts/verify/compare_runs.py --strict`:

| Metric | Baseline (`iter00_baseline`) | Candidate (`iter04_gaussian`) | Delta |
| :--- | :---: | :---: | :---: |
| Setup WNS (ns) | `-0.4422` | `0.0730` | `+0.5152` |
| Setup TNS (ns) | `-2.3414` | `0.0000` | `+2.3414` |
| Hold WNS (ns) | `0.2424` | `0.1999` | `-0.0425` |
| Effective Period (ns) | `6.9422` | `6.4270` | `-0.5152` |
| Achieved Fmax (MHz) | `144.05` | `155.59` | `+8.01%` |
| Std-Cell Area (µm²) | `98339.32` | `98309.29` | `-0.03%` |
| Die Area (µm²) | `181003.45` | `270254.42` | `+49.31%` |
| Utilization (%) | `58.03` | `38.51` | `-19.52` |
| Est. Power (mW)* | `21.525` | `22.005` | `+2.23%` |
| Detailed WL (µm) | `247320` | `333474` | `+34.84%` |
| DRT DRC Violations | `0` | `0` | — |
| CUGR Overflow | `0` | `0` | — |
| Peak CUGR Usage (%) | `37.58` | `33.97` | `-3.61` |

### Claim-Gate Warning (Must Not Be Hidden)
- **TRADE-OFF:** **Die area increased by +49.3%** (`181,003.45 → 270,254.42 µm²`) because `CORE_UTILIZATION` dropped from `50%` to `34%` (final utilization `58.03% → 38.51%`). Therefore, without a utilization-matched control or multi-seed random baseline, we **cannot** attribute the `+0.5152 ns` WNS gain or `-3.61 pp` congestion reduction solely to Bayesian optimization.
- **Exact power breakdown from raw `best_sta_reports/power.rpt`:** internal `11.68394 mW`, switching `10.32129 mW`, leakage `55.047 nW`, total `22.00529 mW` (fixing the rounded `11.700 / 10.300 mW` figures previously noted in `docs/AUDIT.md`).

---

## 2. Stage 1 Bring-Up Design (`pipelined_alu8`, 10.0 ns, `sky130hd`)

Source artifact: `verified_outputs/stage1_alu8/metrics.json`
- Setup WNS: `+3.7900 ns`, TNS: `0.0000 ns`, Hold WNS: `+0.2515 ns`, Fmax: `161.03 MHz`
- Die area: `15,264.60 µm²`, Std-cell area: `6,217.21 µm²`, Util: `48.48%`, Logic cells: `719`, FFs: `41`
- Est. total power*: `0.6135 mW` (`59.7%` internal, `40.3%` switching, `0.0%` leakage)
- CUGR: `0` overflow, peak `40.96%` (`met2`); DRT DRC: `0`; GDSII: `1,382,070` bytes

---

## 3. Layer B Classifier Verification (Real Baseline Paths & Injected Faults)

- **Injected-fault unit test (`tests/test_autonomy_v2.py`):** 6 synthetic paths across all 5 root causes (`high_fanout`, `wire_dominated`, `weak_driver`, `deep_logic`, `clock_skew`) — **precision = `1.00`, recall = `1.00`** on deterministic heuristic thresholds (note: synthetic tests confirm code correctness, *not* real-silicon classification accuracy).
- **Applied to real `verified_outputs/stage2_simd_mac/baseline_sta_reports/setup_paths.rpt`:** 20/20 synchronous `clk` worst paths triggered `['weak_driver', 'deep_logic']` (worst: `s1_b0[5] → s2_pos_mask[0]`, `-0.4422 ns`).

---

## 4. Acceptance Test Results (`tests/test_autonomy_v2.py`)

`python -m unittest discover -s tests -v`: **10/10 passed in `0.403s`**.
Verified guards: schema pass on real JSONs, loud failure on corrupted JSON, provenance schema check, fairness warnings (`design`, `clock_period`, `< 5 ps` noise, `> 5%` die area/power growth), valid config generation across all 6 strategies (`default`, `random`, `sobol`, `gp_ei`, `tpe`, `successive_halving`), feasibility-first ranking & Pareto exclusion of infeasible runs, injected-fault precision/recall, ECO rollback on regression/illegal placement/area overrun/equivalence failure, and successive-halving Spearman rank correlation.

---

## 5. Multi-Seed Parallel Matrix Status (`autonomy_v2_matrix.yml`)

The workflow `.github/workflows/autonomy_v2_matrix.yml` (`default`, `random`, `gp_ei` × 5 seeds × `pipelined_alu8` + ORFS `gcd`) is configured and ready for cloud execution on GitHub Actions. **No synthetic multi-seed numbers are reported here.** Until matrix CI artifacts are executed and downloaded, **the claim that GP-EI beats random search across seeds remains unverified.**
