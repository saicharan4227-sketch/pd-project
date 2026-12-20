# Repository Audit (`docs/AUDIT.md`)

**Audit Date:** 2026-12-20
**Branch Target:** `autonomy-v2` (upgrading `saicharan4227-sketch/pd-project`)
**Audited Baseline Commit:** `0064a25` (`main`)

This document was written **before making any edits** for `autonomy-v2`. It catalogs every file/script in the repository, traces every numeric README claim to raw artifacts on disk, flags unverified claims, and documents every technical, statistical, and engineering inconsistency found.

---

## 1. Script & Component Inventory

| Path | What it actually does | Known gaps / risks |
| :--- | :--- | :--- |
| `scripts/ai_optimizer.py` | Runs ORFS `make` variants sequentially (`iter00_baseline`, 3 hardcoded `SEED_CONFIGS`, then GP-EI via `scikit-learn` or RF-UCB fallback). Writes `optimization_summary.json`. | Single seed (`42`), no `random`/`sobol`/`tpe`/`successive_halving` strategies, no YAML search-space file, no hard feasibility gate (infeasible runs could still win via soft penalties), no provenance record (git SHA, ORFS SHA, OpenROAD version), no unit tests, feature importance fit on `n=5, p=9`. |
| `scripts/parse_reports.py` | Regex parser for OpenSTA `sta_summary.rpt`, `power.rpt`, `area.rpt`, `setup_paths.rpt`, `hold_paths.rpt`, `setup_endpoints.rpt`, `hold_endpoints.rpt`, `clock_skew_*.rpt`, `drv_violators.rpt`, ORFS `5_1_grt.log` (CUGR + FastRoute), `5_2_route.log`, and `1_*_yosys*.log`. | No JSON Schema validation; silently leaves missing values as `null` instead of failing loudly; no `provenance.json` extraction; `parse_antenna_repairs` is regex-only without unit tests. |
| `scripts/generate_charts.py` | Matplotlib dark-theme charts (`01_optimization_trajectory.png` .. `07_power_breakdown.png`). | Was bypassed locally with PIL scripts for charts `02`/`04`/`05` during earlier runs; no die-area-vs-WNS scatter or multi-strategy best-so-far curve. |
| `scripts/build_dashboard_data.py` | Aggregates `metrics.json` + `optimization_summary.json` + PNGs into `dashboard/data/results.json` and `dashboard/data/results.js`. | No schema validation before publishing; does not compute feasibility or provenance metadata. |
| `scripts/render_gds_klayout.py` | Headless KLayout Python `LayoutView` GDSII → PNG renderer. | No error-code test if `klayout` module is absent; hard-coded dimensions. |
| `scripts/github_cloud_runner.py` | Pure-`requests` GitHub REST API client (create repo, push via Git Data API, dispatch workflow, poll, download artifacts). | No branch-management subcommand (`autonomy-v2` creation/PR helper needed). |
| `flows/tcl/post_route_sta.tcl` | Loads Liberty + ODB + SDC + SPEF, writes `sta_summary.rpt` (incl. OpenDB die/core/std-cell area & cell/FF counts), top-20 setup/hold paths, endpoints, clock skew, DRVs, area, power. | `catch { ... }` blocks swallow errors silently instead of failing loudly when mandatory reports fail; does not emit stage-level wire-share-of-delay JSON for ECO diagnosis. |
| `flows/tcl/custom_timing_eco.tcl` | Helper proc `run_targeted_eco` calling `repair_design`, `repair_timing -setup`, `repair_timing -hold`, `detailed_placement`. | Not wired into any workflow; no path classifier, no multi-option exploration, no rollback on timing regression, no equivalence check (`repair_timing` EC option), no `set_dont_touch`/`set_dont_use`. |
| `flows/tcl/render_layout.tcl` | OpenROAD GUI headless `save_image` wrapper (full layout + optional heatmaps). | Heatmaps silently skipped inside `catch`; only full layout PNGs produced in Run #2. |
| `dashboard/app.js`, `index.html`, `styles.css` | 7-tab offline HTML/CSS/JS dashboard (`Overview`, `Iterations`, `Critical Paths`, `Congestion & Routing`, `Layouts & Charts`, `Stage 1`, `New Design & Run Optimization`). | Does not validate loaded JSON against a schema; shows `N/A` in some cells and `—` in others (inconsistent); not yet deployed to GitHub Pages. |
| `dashboard/custom_runner.js` | Frontend GitHub Actions dispatcher using session-only PAT in `sessionStorage` (no hardcoded secrets). | Good security hygiene; needs optional display of provenance + schema check on loaded `summary.json`. |
| `desktop/Launcher.cs` | Native WinForms loopback static server + Chrome App Mode launcher (`VLSI-AI-Timing-Closure.exe`, 30 KB). | **Known bug:** status label says `"Verified Run #2 & sample_pipelined_fir4 ready"` while `OpenGds()` opens `verified_outputs\stage2_simd_mac\best_6_final.gds`. No version string; fails to search parent dir if launched from `desktop\`; no warning dialog when `docs\` or `verified_outputs\` is missing. |
| `.github/workflows/rtl_to_gds_ai_opt.yml` | Runs Icarus Verilog sim → Stage 1 (`pipelined_alu8`) → Stage 2 (`simd_mac_engine`, 5 trials) inside `openroad/orfs:latest`. | No parallel CI matrix, no unit tests, no schema validation gate, no provenance capture, only archives `baseline` + `best` raw logs (not `iter01..iter03`). |
| `.github/workflows/custom_design_opt.yml` | Dispatched reusable workflow running uploaded `.v`/`.sv` (+ optional `.sdc`) on `sky130hd`/`nangate45`/`asap7`. | Same provenance/schema gaps; needs `provenance.json` output. |
| `.github/workflows/extract_best_congestion.yml` | One-off workflow extracting `iter04_gaussian` `5_1_grt.log` and `5_2_route.log`. | Verified bit-for-bit match against Run #2 (`498,890 µm` global WL, `333,474 µm` detailed WL, `73,675` vias). |

---

## 2. README Claim Verification Matrix

| README Claim | Raw Artifact Checked | Status | Notes |
| :--- | :--- | :---: | :--- |
| Stage 1 `pipelined_alu8` RTL sim: 19/19 pass | `verified_outputs/sim/alu8_sim.log` | **VERIFIED** | `pipelined_alu8_tb: 19 tests run, 0 errors` |
| Stage 2 `simd_mac_engine` RTL sim: 7/7 pass | `verified_outputs/sim/simd_sim.log` | **VERIFIED** | `simd_mac_engine_tb: 7 tests run, 0 errors` |
| Stage 1 Setup WNS `+3.7900 ns`, TNS `0.0`, Hold WNS `+0.2515 ns` | `verified_outputs/stage1_alu8/sta_reports/sta_summary.rpt` | **VERIFIED** | `3.7899657818151904`, `0.0`, `0.25153788097720503` |
| Stage 1 Die `15,264.60 µm²`, Std-cell `6,217.21 µm²`, Util `48.48%`, Cells `719`, FFs `41` | `verified_outputs/stage1_alu8/sta_reports/sta_summary.rpt` | **VERIFIED** | Exact match |
| Stage 1 Est. Total Power `0.614 mW` (vectorless) | `verified_outputs/stage1_alu8/sta_reports/power.rpt` | **VERIFIED** | `6.135051e-04 W` (59.7% internal, 40.3% switching, 0.0% leakage) |
| Stage 1 Pure Setup Skew `3.4 ps` (`0.2534 ns` w/ 0.25 ns unc.) | `verified_outputs/stage1_alu8/sta_reports/clock_skew_setup.rpt` | **VERIFIED** | `0.2828 - 0.2794 = 0.0034 ns = 3.4 ps` |
| Stage 1 CUGR `0` overflow, peak `40.96%` (`met2`) | `verified_outputs/stage1_alu8/stage1_5_1_grt.log` | **VERIFIED** | `[INFO GRT-0130]` table exact match |
| Stage 1 GDSII `1.38 MB` | `verified_outputs/stage1_alu8/6_final.gds` | **VERIFIED** | `1,382,070` bytes (`1.32 MiB` / `1.38 MB` decimal) |
| Stage 2 Baseline WNS `-0.4422 ns`, TNS `-2.3414 ns`, Hold WNS `+0.2424 ns` | `verified_outputs/stage2_simd_mac/baseline_sta_reports/sta_summary.rpt` | **VERIFIED** | `-0.442245808...`, `-2.341372939...`, `0.242384008...` |
| Stage 2 Baseline Die `181,003.45 µm²`, Std-cell `98,339.32 µm²`, Util `58.03%`, Cells `8,767`, FFs `727` | `verified_outputs/stage2_simd_mac/baseline_sta_reports/sta_summary.rpt` | **VERIFIED** | Exact match |
| Stage 2 Baseline Est. Power `21.525 mW` (vectorless) | `verified_outputs/stage2_simd_mac/baseline_sta_reports/power.rpt` | **VERIFIED** | `2.152520e-02 W` |
| Stage 2 Baseline Pure Setup Skew `49.4 ps` | `verified_outputs/stage2_simd_mac/baseline_sta_reports/clock_skew_setup.rpt` | **VERIFIED** | `0.7302 - 0.6808 = 0.0494 ns = 49.4 ps` |
| Stage 2 Baseline CUGR `0` overflow, peak `37.58%` (`met1`), Antenna `8 → 0 (5j/4d)` | `verified_outputs/stage2_simd_mac/baseline_5_1_grt.log` | **VERIFIED** | Exact match |
| Stage 2 Best (`iter04_gaussian`) WNS `+0.0730 ns`, TNS `0.0`, Hold WNS `+0.1999 ns` | `verified_outputs/stage2_simd_mac/best_sta_reports/sta_summary.rpt` | **VERIFIED** | `0.072966079...`, `0.0`, `0.199868516...` |
| Stage 2 Best Die `270,254.42 µm²`, Std-cell `98,309.29 µm²`, Util `38.51%`, Cells `11,675`, FFs `727` | `verified_outputs/stage2_simd_mac/best_sta_reports/sta_summary.rpt` | **VERIFIED** | Exact match |
| Stage 2 Best Est. Power `22.005 mW` (vectorless) | `verified_outputs/stage2_simd_mac/best_sta_reports/power.rpt` | **VERIFIED** | `2.200529e-02 W` (int `11.68394 mW`, sw `10.32129 mW`) |
| Stage 2 Best Pure Setup Skew `39.0 ps` | `verified_outputs/stage2_simd_mac/best_sta_reports/clock_skew_setup.rpt` | **VERIFIED** | `0.7842 - 0.7452 = 0.0390 ns = 39.0 ps` |
| Stage 2 Best CUGR `0` overflow, peak `33.97%` (`met2`), Antenna `9 → 0 (5j/11d)` | `verified_outputs/stage2_simd_mac/best_5_1_grt.log` | **VERIFIED** | Exact match (from rerun `50503404396`) |
| Stage 2 Best DRT DRC `0`, Detailed WL `333,474 µm`, Vias `73,675` | `verified_outputs/stage2_simd_mac/best_5_2_route.log` | **VERIFIED** | Exact match |
| Stage 2 Best GDSII `12.86 MB` | `verified_outputs/stage2_simd_mac/best_6_final.gds` | **VERIFIED** | `12,856,198` bytes |
| Stage 2 Baseline DRT DRC `0` | *missing local `baseline_5_2_route.log`* | **PARTIALLY VERIFIED** | Present in `optimization_summary.json` (`0`), but raw `baseline_5_2_route.log` is not archived locally. |
| `sample_pipelined_fir4` Run `50507362607` (`0` DRC, `0` OVF) | *outputs on GitHub `main` `3e90d6d`, not locally mirrored* | **UNVERIFIED LOCALLY** | Folder `custom_runs/sample_pipelined_fir4/outputs` is absent from local working copy; must be cited via GitHub commit/artifact only or fetched. |
| "AI-Assisted ... **Advanced** VLSI Physical Design" | `sky130hd` PDK is 130 nm planar | **INCONSISTENT / OVERSTATED** | Remove "Advanced" unless an advanced node (e.g., predictive FinFET) is actually characterized. |
| "ML Feature Importance" (`06_feature_importance.png`) | `optimization_summary.json` (`total_runs = 5`) | **STATISTICALLY INVALID** | 150-tree Random Forest fit on 5 observations × 9 features (`n=5, p=9`) is severely underdetermined; cannot support causal claims. |
| "AI improved WNS / congestion" | `iter00_baseline` vs `iter04_gaussian` | **CONFOUNDED / NO CONTROL** | Die area grew **+49.3%** (`181,003 → 270,254 µm²`) because utilization dropped (`50% → 34%`). No random-search control with matched budget and ≥5 seeds exists yet. |

---

## 3. Specific Inconsistencies Found

1. **Launcher label mismatch:** `desktop/Launcher.cs` line 206 displays `"Verified Run #2 & sample_pipelined_fir4 ready"`, while `OpenGds()` line 282 opens `verified_outputs\stage2_simd_mac\best_6_final.gds`.
2. **Launcher portability:** Running `.\desktop\VLSI-AI-Timing-Closure.exe` directly from the repo root sets `BaseDirectory` to `desktop\`, failing to find `dashboard\` unless rebuilt to repo root. No version shown; no warning if `docs\` or `verified_outputs\` is missing.
3. **Minor rounding drift in `docs/TECHNICAL_REPORT.md`:** Reports `iter04_gaussian` internal power as `11.700 mW` and switching as `10.300 mW`, whereas raw `best_sta_reports/power.rpt` reports `11.68394 mW` and `10.32129 mW`.
4. **Missing provenance metadata:** Neither `metrics.json` nor `optimization_summary.json` records `git_commit_sha`, `orfs_commit`, `openroad_version`, or `random_seed`.
5. **Silent error swallowing:** `flows/tcl/post_route_sta.tcl` wraps report calls in `catch` without returning non-zero on critical report failures.
6. **Hard/soft constraint mixing:** `ai_optimizer.py` penalizes DRC/overflow/hold violations inside the scalar score rather than rejecting infeasible runs before ranking winners.
7. **Unreproducible feature-importance claim:** Fitting RF feature importance on 5 data points must be suppressed/gated until sample size is sufficient (e.g., `n >= 20`).
8. **Missing open-source hygiene files:** No `CITATION.cff`, `CONTRIBUTING.md`, `docs/reproduce.md`, `docs/LIMITATIONS.md`, `docs/RESULTS.md`, or `docs/INTERVIEW.md`.
9. **No unit test suite or JSON schema validation gate** in CI.
10. **No `autonomy-v2` git branch yet** (changes will be committed strictly to `autonomy-v2` on GitHub without touching `main` history or force-pushing).
