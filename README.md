# SiliconClosure Studio v6.0 — AI-Assisted Timing Closure & PPA Optimization Framework (SKY130)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PDK: Sky130HD](https://img.shields.io/badge/PDK-SkyWater%20130nm%20(sky130hd)-cyan.svg)](#)
[![EDA: OpenROAD / OpenSTA / Yosys](https://img.shields.io/badge/EDA-OpenROAD%20%7C%20OpenSTA%20%7C%20Yosys-green.svg)](#)
[![CI: Unit Tests & Claim Gates](https://github.com/saicharan4227-sketch/pd-project/actions/workflows/ci_tests.yml/badge.svg?branch=siliconclosure-v6)](https://github.com/saicharan4227-sketch/pd-project/actions/workflows/ci_tests.yml)

**SiliconClosure Studio v6.0 Engineering Edition** is a reproducible Windows desktop workstation and Docker/cloud RTL-to-GDSII physical design, OpenSTA timing closure, diagnosis-driven ECO, and multi-objective PPA optimization framework built on **Yosys (`0.68+post`), OpenROAD (`26Q4`), OpenSTA, CUGR, TritonRoute, KLayout (`sky130hd.lyp`), Icarus Verilog (`12.0`), Z3 (`4.13.3`), Magic (`8.3.105`), and SkyWater 130nm (`sky130hd`)** — audited in [`PROJECT_AUDIT_V6.md`](PROJECT_AUDIT_V6.md) with **46/46 passing automated tests**, exact raw-report traceability, and verified `Render GDS` + optimizer constraint fixes.

### SiliconClosure Studio v5.0 Live Screenshots (`up_counter8`, `sky130hd`)
| Real Routed Vector DEF Viewer (`309` wires, `342` vias) | Timing & Paths + Slack Histogram | Congestion & CUGR Layer Chart |
| :---: | :---: | :---: |
| ![v5 Layout Viewer](docs/screenshots/v5_layout_viewer.png) | ![v5 Timing Paths](docs/screenshots/v5_timing_paths.png) | ![v5 Congestion Routing](docs/screenshots/v5_congestion_routing.png) |

| `up_counter8` KLayout GDSII | `router_1x3` KLayout GDSII | `spi_controller` KLayout GDSII |
| :---: | :---: | :---: |
| ![up_counter8 GDS](docs/screenshots/up_counter8_gds_v5.png) | ![router_1x3 GDS](docs/screenshots/router_1x3_gds_v5.png) | ![spi_controller GDS](docs/screenshots/spi_controller_gds_v5.png) |

*Design references:* This project applies publicly documented ideas from [Synopsys DSO.ai](https://www.synopsys.com/implementation-and-signoff/ml-ai-design/dso-ai.html) (multi-objective flow search), [Cadence Certus](https://www.cadence.com/en_US/home/resources/datasheets/cadence-certus-closure-solution-ds.html) (parallel CI & post-CTS timing-driven ECO), [ORFS-agent (arXiv:2506.08332)](https://arxiv.org/html/2506.08332v2) (budget-matched GP-EI / AutoTuner benchmarking), and [OpenROAD Gate Resizer / ORFS docs](https://openroad.readthedocs.io/en/latest/main/src/rsz/README.html) using open-source tools on SKY130. It does **not** claim parity with commercial EDA tools.

## Engineering Hardening (`eng-hardening-v6`)
- **Validation report:** [`docs/ENGINEERING_VALIDATION_REPORT_V6_HARDENING.md`](docs/ENGINEERING_VALIDATION_REPORT_V6_HARDENING.md) (**66/66 automated tests PASS**: `31/31 unittest` + `35/35 pytest`).
- **Not tape-out ready:** Open-source pre-silicon `sky130hd` study only. OpenROAD DRT DRC/antenna are reported as **implementation checks**, unavailable Netgen LVS/Magic checks are marked **`UNSUPPORTED`** (never `PASS`), and power numbers are **estimated power only** (vectorless OpenSTA).
- **Hardened Optimizer (`scripts/ai_optimizer.py`):** Defaults to **24 trials** per seed (`--seeds 42,101,202`), hard **5% die-area growth cap** (`--max-die-growth-pct`, opt-in `--allow-die-growth`), **75% max utilization cap**, fail-fast null/schema/Yosys-equivalence gates (`scripts/verify/equiv_check.py`), budget-matched comparison (`default`, `random`, `rule_based`, `gp_ei`), and full winning-trial knob/score breakdown explainability. Legacy `n = 5` `simd_mac_engine` results remain preserved in `verified_outputs/` with the **+49.3% die-area trade-off** explicitly flagged.
- **New Benchmark — PicoRV32 (ISC License):** Unmodified [YosysHQ/picorv32](rtl/picorv32/NOTICE.md) (`rtl/picorv32/`, SHA-256 verified) + `sky130hd` ORFS config ([`flows/orfs_configs/picorv32/config.mk`](flows/orfs_configs/picorv32/config.mk)) + cloud workflow ([`.github/workflows/benchmark_picorv32.yml`](.github/workflows/benchmark_picorv32.yml)). *PicoRV32 cloud run and 24-trial multi-seed matrix are currently **not executed**.*
- **Local Smoke Test (<5 s, no heavy P&R):** `python scripts/local_smoke_test.py`.

> **Engineering Integrity & Guardrails (`autonomy-v2`)**
> - Every metric in this README is traced to a raw artifact in `verified_outputs/` (see [`docs/AUDIT.md`](docs/AUDIT.md) and [`docs/RESULTS.md`](docs/RESULTS.md)).
> - Power numbers reported by OpenSTA are **pre-silicon vectorless estimates** (Liberty `tt_025C_1v80` + default switching activity) — **not** measured silicon power.
> - **Known confound flagged by `compare_runs.py`:** On `simd_mac_engine`, `iter04_gaussian` closed timing (`-0.4422 → +0.0730 ns`), **but die area grew +49.3%** (`181,003 → 270,254 µm²`, `CORE_UTILIZATION (input)` `50% → 34%`, `final utilization (post-route, includes buffers/CTS)` `58.03% → 38.51%`). Do not attribute the gain solely to Bayesian optimization without the matched-budget multi-seed control matrix ([`autonomy_v2_matrix.yml`](.github/workflows/autonomy_v2_matrix.yml)) and Phase 2 ablation ([`ablation_v3.yml`](.github/workflows/ablation_v3.yml)).
> - Layouts are open-source 130 nm PDK implementation studies — **not** manufactured or taped-out silicon.

---

## Verified Headline Results (`sky130hd`, Run #2 `50495884417`)

| Metric | Stage 1: `pipelined_alu8` (10.0 ns) | Stage 2 Baseline (`simd_mac_engine`, 6.5 ns) | Stage 2 AI-Optimized (`iter04_gaussian`, 6.5 ns) | Change (Opt vs. Base) |
| :--- | :---: | :---: | :---: | :---: |
| **Setup WNS (ns)** | `+3.7900` | `-0.4422` *(VIOLATED)* | **`+0.0730`** *(MET)* | **`+0.5152 ns`** |
| **Setup TNS (ns)** | `0.0000` | `-2.3414` | **`0.0000`** | **100% closed** |
| **Hold WNS (ns)** | `+0.2515` | `+0.2424` | `+0.1999` | Clean (`0` hold viol.) |
| **Achieved Fmax (MHz)** | `161.03` | `144.05` | **`155.59`** | **`+8.0%`** |
| **Pure Setup Clock Skew (ps)** | `3.4` | `49.4` | **`39.0`** | **`−21.1%`** |
| **Est. Total Power (mW)*** | `0.614` | `21.525` | `22.005` | `+2.23%` *(est.)* |
| **Standard-Cell Area (µm²)** | `6,217.21` | `98,339.32` | **`98,309.29`** | **`−0.03%`** |
| **Die Area (µm²)** | `15,264.60` | `181,003.45` | `270,254.42` | `+49.3%` *(34% util.)* |
| **Logic Cells / FFs** | `719` / `41` | `8,767` / `727` | `11,675` / `727` | `ABC_AREA=1` |
| **CUGR Overflow / Peak Usage** | `0` / `40.96%` (`met2`) | `0` / `37.58%` (`met1`) | **`0` / `33.97%` (`met2`)** | **`−3.61 pp` peak** |
| **Antenna Final (Repaired)** | `0` *(clean)* | `0` *(8 → 0: 5j/4d)* | `0` *(9 → 0: 5j/11d)* | Clean |
| **DRT DRC / DRV Violations** | `0` / `0` | `0` / `0` | **`0` / `0`** | Clean |
| **GDSII Deliverable** | [`6_final.gds`](verified_outputs/stage1_alu8/6_final.gds) (`1.38 MB`) | — | [`best_6_final.gds`](verified_outputs/stage2_simd_mac/best_6_final.gds) (`12.86 MB`) | Verified |

*\*Pre-silicon OpenSTA vectorless estimates (default activity), NOT measured silicon power.*

---

## Visual Gallery (Actual Cloud EDA Renders & Graphs)

### Baseline vs. AI-Optimized PPA & Timing Closure
![Before vs After PPA](verified_outputs/charts/02_before_after_ppa.png)

### Setup Endpoint Slack Distribution (18 Violations → 0 Violations)
![Setup Slack Histogram](verified_outputs/charts/05_slack_histogram.png)

### AI Optimization Trajectory & Pareto Frontier
| Optimization Trajectory | PPA Pareto Frontier |
| :---: | :---: |
| ![Optimization Trajectory](verified_outputs/charts/01_optimization_trajectory.png) | ![PPA Pareto](verified_outputs/charts/03_ppa_pareto.png) |

### CUGR Global Routing Congestion
![Congestion Layers](verified_outputs/charts/04_congestion_layers.png)

*(Legacy 5-run feature-importance plot removed from README: `n = 5` evaluations across `9` parameters is statistically insufficient — feature importance is gated to `n >= 20` runs in `autonomy-v3`.)*

### Real Physical Chip Layouts (OpenROAD & KLayout GDSII)
| Stage 1: `pipelined_alu8` | Stage 2: `simd_mac_engine` (AI-Optimized) | KLayout Streamed GDSII |
| :---: | :---: | :---: |
| ![ALU8 Layout](verified_outputs/layouts/stage1_alu8_layout_full.png) | ![SIMD Optimized Layout](verified_outputs/layouts/simd_optimized_layout_full.png) | ![SIMD KLayout GDSII](verified_outputs/layouts/simd_optimized_gds_klayout.png) |

---

## Documentation, Audit & Reproducibility (`autonomy-v2`)

- **[Repository Audit (`docs/AUDIT.md`)](docs/AUDIT.md)** — full script inventory & README claim verification matrix
- **[Claim-Gated Results (`docs/RESULTS.md`)](docs/RESULTS.md)** — verified comparisons, fairness warnings & matrix status
- **[Limitations & Unverified Items (`docs/LIMITATIONS.md`)](docs/LIMITATIONS.md)** — explicit scope, confounds & unverified items
- **[Reproduce Guide (`docs/reproduce.md`)](docs/reproduce.md)** — exact steps to rerun tests, gates & CI workflows from a clean clone
- **[10-Question Defense Sheet (`docs/INTERVIEW.md`)](docs/INTERVIEW.md)** — concise interview defense of every design decision
- **[Engineering Decisions](docs/ENGINEERING_DECISIONS.md)** | **[Technical Report](docs/TECHNICAL_REPORT.md)** | **[Resume Bullets](docs/RESUME_BULLETS.md)** | **[30 Interview Q&As](docs/INTERVIEW_QA_30.md)**
- **[Citation (`CITATION.cff`)](CITATION.cff)** | **[Contributing (`CONTRIBUTING.md`)](CONTRIBUTING.md)**
- **[Interactive Dashboard (`dashboard/index.html`)](dashboard/index.html)** — primary web view (GitHub Pages workflow in [`.github/workflows/deploy_pages.yml`](.github/workflows/deploy_pages.yml); no `.exe` required)

## Optional Extra: Windows Desktop Launcher (`VLSI-Timing-Closure-v3.exe`)

A lightweight, **zero-dependency native Windows desktop launcher** (`v3.0.0`, built with Windows' built-in `csc.exe`, real .NET `FileVersion`/`ProductVersion = 3.0.0.0`) is included under [`desktop/`](desktop/):

- **[`desktop/VLSI-Timing-Closure-v3.exe`](desktop/VLSI-Timing-Closure-v3.exe)** — prebuilt v3.0.0 launcher (NOT code-signed; SHA-256 published in release notes)
- **[`desktop/Launcher.cs`](desktop/Launcher.cs)** — auditable C# source code (searches parent dirs for `dashboard/`, `docs/`, and `verified_outputs/`, warns clearly if missing, targets `verified_outputs\stage2_simd_mac\best_6_final.gds` cleanly)
- **[`desktop/build_exe.ps1`](desktop/build_exe.ps1)** — one-command rebuild script

```powershell
powershell -ExecutionPolicy Bypass -File desktop\build_exe.ps1
.\desktop\VLSI-Timing-Closure-v3.exe
```

> *Note:* The Windows `.exe` runs the interactive dashboard, visualizations, reports, GDSII file launcher, and cloud job submission UI **locally**. Actual RTL-to-GDSII synthesis/P&R/STA (`Yosys`, `OpenROAD`, `OpenSTA`, `CUGR`) executes in the cloud on **GitHub Actions** when triggered from the **New Design & Run Optimization** tab — keeping your PC free of WSL/Docker/Linux EDA installs.

## Interactive Dashboard & Reusable Custom RTL Flow

Open `dashboard/index.html` directly (or launch `VLSI-Timing-Closure-v3.exe`) to explore all **7 tabs**:
1. **Overview & PPA** — Baseline vs. candidate KPIs, comparison table, diagnostics & winning knobs
2. **Optimization Iterations** — all 5 real runs, Pareto frontier & feature importance *(gated: `n >= 20` runs required; suppressed for `n = 5`)*
3. **Critical Paths (Setup/Hold)** — synchronous `clk` / async `rst_n` filter, `18 → 0` violating endpoints & slack histogram
4. **Congestion & Routing** — full CUGR `[INFO GRT-0130]` metal-layer usage (Base vs. Opt + Stage 1), wirelength, vias, DRC & antenna repairs
5. **GDSII Layouts & Charts** — all 7 verified comparison graphs & 6 OpenROAD/KLayout chip renders
6. **Stage 1: `pipelined_alu8`** — verified flow bring-up design (`+3.790 ns` WNS, `0` DRC, `1.38 MB` GDSII)
7. **New Design & Run Optimization** — upload any `.v`/`.sv` (+ optional `.sdc`), pick `sky130hd` / `nangate45` / `asap7`, trigger the real [`.github/workflows/custom_design_opt.yml`](.github/workflows/custom_design_opt.yml) backend using a session-only GitHub PAT (never embedded in code), monitor live steps, and download generated GDSII/netlists/reports.
   - **Verified End-to-End Test:** [`sample_pipelined_fir4`](custom_runs/sample_pipelined_fir4/outputs/) ([Run `50507362607`](https://github.com/saicharan4227-sketch/pd-project/actions/runs/50507362607), `success` in `5m 56s`, `0` DRC, `0` CUGR overflow, Pareto frontier `['iter00_baseline', 'iter02_doe_seed']`).

## Three-Layer Architecture (`autonomy-v2`)

- **Layer A — Flow-Parameter Optimizer (`scripts/optimizer/`):** YAML search space (`search_space.yaml`), 6 strategies behind one interface (`default`, `random`, `sobol`, `gp_ei`, `tpe`, `successive_halving`), hard feasibility constraints (`DRC=0`, antenna clean, `hold WNS >= 0`), and feasible-only Pareto front (`pareto.py`).
- **Layer B — Diagnosis-Driven ECO Engine (`scripts/eco/`):** OpenSTA path extraction & rule-based classifier (`classifier.py`), `repair_timing` action planner with `set_dont_use`/`set_dont_touch` rules, rollback on timing/legality/area/equivalence failure (`planner.py`), and post-CTS Tcl wrapper (`flows/tcl/eco_extract_and_apply.tcl`).
- **Layer C — Claim Gate (`scripts/verify/` & `schemas/`):** Draft-07 JSON schema validators (`metrics.schema.json`, `provenance.schema.json`), provenance capture (`provenance.py`), and `compare_runs.py` fairness/noise/confound checker enforced in [`.github/workflows/ci_tests.yml`](.github/workflows/ci_tests.yml).

## Repository Structure

```text
├── schemas/             # JSON Schemas (metrics.schema.json, provenance.schema.json)
├── scripts/
│   ├── optimizer/       # Layer A: YAML search space, 6 strategies, feasibility & Pareto
│   ├── eco/             # Layer B: path classifier, ECO planner & rollback loop
│   └── verify/          # Layer C: schema validator, provenance & compare_runs claim gate
├── tests/               # Unit & acceptance tests (10/10 passing via unittest)
├── rtl/                 # Clean-room MIT Verilog-2001 RTL, self-checking testbenches & SDCs
├── flows/               # ORFS config.mk + OpenROAD/OpenSTA/ECO Tcl scripts
├── dashboard/           # Primary interactive 7-tab web dashboard (GitHub Pages ready)
├── desktop/             # Optional Windows EXE launcher (v2.0.0), C# source & build script
├── verified_outputs/    # Raw GDSII files, STA/GRT logs, layout PNGs & comparison charts
├── docs/                # AUDIT, RESULTS, LIMITATIONS, reproduce, INTERVIEW & legacy reports
└── .github/workflows/   # ci_tests, autonomy_v2_matrix, deploy_pages & custom_design_opt
```

## License

MIT License — see [LICENSE](LICENSE).
