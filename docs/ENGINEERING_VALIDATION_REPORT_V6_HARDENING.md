# Engineering Validation Report — `eng-hardening-v6`

**Branch:** `eng-hardening-v6` (branched from `siliconclosure-v6` `b3b8dcd`; `main` never force-pushed)  
**Date:** 2026-12-22  
**Status:** **NOT tape-out ready** — pre-silicon open-source PDK (`sky130hd`) study only. Zero fabricated metrics.

---

## 1. Baseline vs. Optimized (Verified Historical `simd_mac_engine`, 6.5 ns, Single Corner `tt_025C_1v80`)

| Metric | Baseline (`iter00_baseline`) | Candidate (`iter04_gaussian`) | Absolute Delta | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Setup WNS (ns)** | `-0.4422` *(VIOLATED)* | `+0.0730` *(MET)* | `+0.5152 ns` | Crosses zero — abs only (no misleading %) |
| **Setup TNS (ns)** | `-2.3414` | `0.0000` | `+2.3414 ns` | Closed at single corner |
| **Hold WNS (ns)** | `+0.2424` | `+0.1999` | `-0.0425 ns` | Clean (`>= 0`) |
| **Effective Period (ns)** | `6.9422` | `6.4270` | `-0.5152 ns` | Linear estimate from WNS |
| **Est. Fmax (MHz)** | `144.05` | `155.59` | `+11.54 MHz` | Not clock-sweep validated |
| **Std-Cell Area (µm²)** | `98,339.32` | `98,309.29` | `-30.03 µm²` | Essentially unchanged (`-0.03%`) |
| **Die Area (µm²)** | `181,003.45` | `270,254.42` | `+89,250.97 µm²` | **+49.31% die-area trade-off** (rejected under new default 5% cap!) |
| **Utilization (%)** | `58.03%` | `38.51%` | `-19.52 pp` | Confounded lower utilization |
| **Est. Total Power (mW)*** | `21.525` | `22.005` | `+0.480 mW` | **Estimated power only** (vectorless OpenSTA) |
| **Detailed WL (µm)** | `247,320` | `333,474` | `+86,154 µm` | `+34.84%` |
| **OpenROAD DRT DRC** | `0` | `0` | `0` | Implementation check only (NOT foundry signoff) |
| **CUGR Overflow** | `0` | `0` | `0` | Implementation check |
| **Peak Avg Layer Usage (%)** | `37.58%` | `33.97%` | `-3.61 pp` | Avg layer usage, not localized GCell peak |

*\*Pre-silicon OpenSTA vectorless estimate (default activity, `tt_025C_1v80`), NOT measured silicon power.*

---

## 2. Hardening Gate Verification Matrix

| Gate / Deliverable | Status | Evidence |
| :--- | :---: | :--- |
| New branch `eng-hardening-v6` (no force-push to `main`) | **PASS** | `git checkout -b eng-hardening-v6` from `b3b8dcd` |
| Optimizer ≥20–30 trials, multi-seed, die-growth cap (`5%` default) | **PASS** | `scripts/ai_optimizer.py` (`DEFAULT_TRIALS=24`, `--seeds`, `--max-die-growth-pct 5.0`, `--allow-die-growth`, `--max-utilization-pct 75.0`) |
| Budget-matched baselines (`default`, `random`, `rule_based`, `gp_ei`) | **PASS** | `scripts/ai_optimizer.py --strategy compare_all`, `RuleBasedUtilSweepStrategy` in `scripts/optimizer/strategies.py` |
| Explainability (exact knob vector + additive score breakdown) | **PASS** | `compute_ppa_score_breakdown()` + `build_explainability_report()`, verified sum == `total_score` |
| Formal equivalence checker (`rtl_to_synth` & `synth_to_final`) | **PASS** | `scripts/verify/equiv_check.py` (Yosys Liberty SAT; blocks `"ok"` unless `PASS`, never fakes `PASS`) |
| Defensive parser (`v2.1.0`), schema (`v1.1`), golden snippets | **PASS** | `scripts/parse_reports.py`, `schemas/metrics.schema.json`, 6 golden/defensive tests PASS |
| Fail-fast gating (null metrics / failed stage / equiv fail) | **PASS** | `check_trial_gate()` blocks `"ok"` status on missing metrics, schema fail, or equiv != `PASS` |
| PicoRV32 benchmark (ISC license, SHA-256 verified, SDC + config) | **PASS** | `rtl/picorv32/{picorv32.v,COPYING,constraint.sdc,NOTICE.md}`, `flows/orfs_configs/picorv32/config.mk` |
| Tiny FIR4 smoke config (`sky130hd`) | **PASS** | `flows/orfs_configs/pipelined_fir4/config.mk` |
| Extended `post_route_sta.tcl` (50 paths, DRV split, unconstrained) | **PASS** | `flows/tcl/post_route_sta.tcl` |
| Dashboard callouts (Die area trade-off, Est. power only, no slack %) | **PASS** | `dashboard/{index.html,app.js,styles.css}`, `node --check dashboard/app.js` exit `0` |
| Physical verification honesty (Impl checks vs LVS `UNSUPPORTED`) | **PASS** | `scripts/verify/physical_checks.py` — never returns `PASS` for unavailable LVS/Magic/signoff |
| Automated test suite (`unittest` + `pytest` + `claim_audit`) | **PASS** | `31/31 unittest`, `35/35 pytest` (**66/66 PASS**), `claim_audit PASS`, `schema_gate PASS` |
| `compare_runs.py --strict` regression check (`simd_mac_engine`) | **PASS** | Flags `+49.3%` die-area trade-off loudly (exit `0`) |
| **Cloud 24-trial × 3-seed `compare_all` EDA execution** | **NOT EXECUTED** | Requires GitHub Actions dispatch of updated `rtl_to_gds_ai_opt.yml` (kept off local 8 GB laptop) |
| **Cloud PicoRV32 full RTL-to-GDSII run** | **NOT EXECUTED** | Requires GitHub Actions dispatch of `benchmark_picorv32.yml` (estimated ~10–25 min, ~4–8 GB RAM) |
| **Local `iverilog` sim inside `local_smoke_test.py`** | **NOT EXECUTED** | `iverilog` not in Windows host `PATH` (runs in GitHub Actions; previously verified in Docker `2.1.0`) |
| **Chip-level Netgen LVS & Magic physical DRC** | **UNSUPPORTED / NOT RUN** | Ubuntu `magic 8.3.105` `rc=139` on modern `sky130A.tech` format 35; Netgen LVS smoke-verified only on `inv_pair` |
| **Commercial foundry signoff / tape-out readiness** | **UNSUPPORTED** | Open-source pre-silicon study only |

---

## 3. Known Remaining Gaps
1. **Multi-seed 24-trial `compare_all` matrix** and **PicoRV32 full RTL-to-GDSII** have verified configs/workflows committed on `eng-hardening-v6`, but **have NOT been executed yet** — no synthetic numbers are reported. Dispatch both workflows on GitHub Actions to populate measured results.
2. **Legacy `verified_outputs/stage2_simd_mac/`** contains the original `n = 5` trial sweep (`iter04_gaussian` with `+49.31%` die growth). Feature importance remains strictly suppressed for `n < 20`.
3. **Single-corner STA (`tt_025C_1v80`)**: Multi-corner (SS/FF) flow is not yet enabled in the free single-lib ORFS workflow.
4. **Foundry-grade LVS/DRC**: Full chip-level Magic SPICE extraction for Netgen LVS requires compiling Magic `>= 8.3.413`.
