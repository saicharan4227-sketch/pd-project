# AI-Assisted Timing Closure and PPA Optimization Framework for Advanced VLSI Physical Design

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PDK: Sky130HD](https://img.shields.io/badge/PDK-SkyWater%20130nm%20(sky130hd)-cyan.svg)](#)
[![EDA: OpenROAD / OpenSTA / Yosys](https://img.shields.io/badge/EDA-OpenROAD%20%7C%20OpenSTA%20%7C%20Yosys-green.svg)](#)
[![CI: Passing](https://img.shields.io/badge/GitHub%20Actions-Run%20%232%20Passed-brightgreen.svg)](https://github.com/saicharan4227-sketch/pd-project/actions/runs/50495884417)

An end-to-end, **100% cloud-executed** RTL-to-GDSII physical design and Bayesian PPA (Power, Performance, Area) optimization framework built on **Yosys, OpenROAD (`26Q4`), OpenSTA, CUGR, TritonRoute, KLayout, and SkyWater 130nm (`sky130hd`)** — with **zero local EDA software installed**.

> **Engineering Integrity Notice**
> - Every metric, chart, report, and GDSII image in this repository comes directly from **verified GitHub Actions runs** ([Run #2 `50495884417`](https://github.com/saicharan4227-sketch/pd-project/actions/runs/50495884417)).
> - Power numbers reported by OpenSTA are **pre-silicon vectorless estimates** (Liberty `tt_025C_1v80` + default switching activity) — **not** measured silicon power.
> - Layouts are open-source PDK implementation studies — **not** manufactured or taped-out silicon.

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

### CUGR Global Routing Congestion & ML Feature Importance
| Metal Layer Congestion | ML Feature Importance |
| :---: | :---: |
| ![Congestion Layers](verified_outputs/charts/04_congestion_layers.png) | ![Feature Importance](verified_outputs/charts/06_feature_importance.png) |

### Real Physical Chip Layouts (OpenROAD & KLayout GDSII)
| Stage 1: `pipelined_alu8` | Stage 2: `simd_mac_engine` (AI-Optimized) | KLayout Streamed GDSII |
| :---: | :---: | :---: |
| ![ALU8 Layout](verified_outputs/layouts/stage1_alu8_layout_full.png) | ![SIMD Optimized Layout](verified_outputs/layouts/simd_optimized_layout_full.png) | ![SIMD KLayout GDSII](verified_outputs/layouts/simd_optimized_gds_klayout.png) |

---

## Documentation & Career Deliverables

- **[Technical Project Report](docs/TECHNICAL_REPORT.md)** — complete methodology, real reports, critical paths, congestion, and honest trade-offs
- **[Engineering Decisions](docs/ENGINEERING_DECISIONS.md)** — rationale for every major PD, EDA, ML, and cloud architecture choice
- **[Resume Bullet Points](docs/RESUME_BULLETS.md)** — tailored for NVIDIA, Qualcomm, Synopsys, Infineon, AMD, and Power Integrations
- **[30 Technical Interview Q&As](docs/INTERVIEW_QA_30.md)** — deep STA, P&R, CTS, routing, power, and AI-for-EDA preparation
- **[Interactive Dashboard](dashboard/index.html)** — open locally via `file://` (works completely offline with populated `dashboard/data/results.js` & `dashboard/assets/`)

## Repository Structure

```text
├── rtl/                 # Clean-room MIT Verilog-2001 RTL, self-checking testbenches & SDCs
├── flows/               # ORFS sky130hd config.mk + OpenROAD/OpenSTA/ECO Tcl scripts
├── scripts/             # AI optimizer (GP-EI), report parser, charts, KLayout renderer, cloud runner
├── dashboard/           # Standalone interactive HTML/CSS/JS dashboard (+ real data & assets)
├── verified_outputs/    # Real GDSII files, STA/GRT/sim logs, layout PNGs & comparison charts
├── docs/                # Technical report, engineering decisions, resume bullets, 30 interview Q&As
└── .github/workflows/   # Cloud RTL-to-GDSII + AI optimization CI workflow (openroad/orfs:latest)
```

## License

MIT License — see [LICENSE](LICENSE).
