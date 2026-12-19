# AI-Assisted Timing Closure and PPA Optimization Framework for Advanced VLSI Physical Design

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PDK: Sky130HD](https://img.shields.io/badge/PDK-SkyWater%20130nm%20(sky130hd)-cyan.svg)](#)
[![EDA: OpenROAD / OpenSTA / Yosys](https://img.shields.io/badge/EDA-OpenROAD%20%7C%20OpenSTA%20%7C%20Yosys-green.svg)](#)
[![CI: GitHub Actions](https://img.shields.io/badge/Cloud%20CI-GitHub%20Actions-purple.svg)](.github/workflows/rtl_to_gds_ai_opt.yml)

An end-to-end, **100% cloud-executed** RTL-to-GDSII physical design and machine-learning-guided PPA (Power, Performance, Area) optimization framework built on **Yosys, OpenROAD, OpenSTA, KLayout, and SkyWater 130nm (`sky130hd`)**.

> **Engineering Integrity Notice**
> - All power numbers reported by OpenSTA are **pre-silicon estimates** (Liberty models + default switching activity), **not** measured silicon power.
> - Layouts are open-source PDK implementation studies — **not** manufactured or taped-out silicon.
> - Zero metrics, reports, or screenshots are fabricated; all numbers populate strictly from real GitHub Actions EDA runs.

---

## Architecture Overview

```text
Original Verilog RTL + Self-Checking Testbenches
  ├── Stage 1: pipelined_alu8   (2-stage 8-bit registered ALU — flow verification)
  └── Stage 2: simd_mac_engine  (4-lane 16-bit signed SIMD MAC & DSP — timing/congestion stress)
          │
          ▼
GitHub Actions Cloud Runner (ubuntu-latest + openroad/orfs:latest)
  ├── 1. Functional RTL Simulation (Icarus Verilog)
  ├── 2. Yosys Logic Synthesis & Tech Mapping (sky130_fd_sc_hd)
  ├── 3. OpenROAD Floorplan → PDN → Placement → CTS → Timing Repair → GRT/DRT → GDSII
  ├── 4. OpenSTA Post-Route Signoff (SPEF parasitics: Setup/Hold WNS/TNS, Skew, Area, Est. Power)
  ├── 5. AI Optimizer (Gaussian Process + Expected Improvement, Pareto Frontier, Feature Importance)
  ├── 6. Layout Visualization (OpenROAD heatmaps + KLayout GDSII → PNG)
  └── 7. Automated Reports, Comparison Charts & Interactive Browser Dashboard
```

## Repository Structure

| Path | Description |
| :--- | :--- |
| `rtl/pipelined_alu8/` | Stage-1 original Verilog RTL, testbench & SDC |
| `rtl/simd_mac_engine/` | Stage-2 4-lane SIMD MAC & DSP RTL, testbench & SDC |
| `flows/orfs_configs/` | OpenROAD-flow-scripts (`config.mk`) for `sky130hd` |
| `flows/tcl/` | Post-route OpenSTA signoff, targeted ECO repair & headless layout render Tcl |
| `scripts/ai_optimizer.py` | Surrogate-guided Bayesian Optimization (GP + EI, RF fallback) over 9 PD knobs |
| `scripts/parse_reports.py` | Structured JSON parser for real Yosys, OpenROAD & OpenSTA logs/reports |
| `scripts/generate_charts.py` | Matplotlib comparison graphs (trajectory, PPA, Pareto, congestion, slack, power) |
| `scripts/render_gds_klayout.py` | Headless KLayout GDSII → PNG renderer |
| `scripts/build_dashboard_data.py` | Packages real cloud metrics & images into the standalone dashboard |
| `scripts/github_cloud_runner.py` | Zero-local-git GitHub REST API push / trigger / monitor / artifact downloader |
| `dashboard/` | Standalone interactive HTML/CSS/JS dashboard (works offline via `file://`) |
| `.github/workflows/rtl_to_gds_ai_opt.yml` | Full cloud RTL-to-GDSII + AI optimization CI pipeline |
| `docs/ENGINEERING_DECISIONS.md` | Every major architectural & EDA engineering decision explained |
| `docs/INTERVIEW_QA_30.md` | 30 deep PD/STA/EDA-AI interview Q&As (NVIDIA, Qualcomm, Synopsys, Infineon, AMD, PI) |

## Measured Results (Populated After Cloud Run)

*Run the GitHub Actions workflow (`rtl_to_gds_ai_opt.yml`) to populate verified timing, power, area, congestion, DRC, and optimization results below.*

| Metric | Stage 1: `pipelined_alu8` | Stage 2 Baseline (`simd_mac_engine`) | Stage 2 AI-Optimized (`simd_mac_engine`) |
| :--- | :---: | :---: | :---: |
| Setup WNS (ns) | *pending cloud run* | *pending cloud run* | *pending cloud run* |
| Setup TNS (ns) | *pending cloud run* | *pending cloud run* | *pending cloud run* |
| Hold WNS (ns) | *pending cloud run* | *pending cloud run* | *pending cloud run* |
| Achieved Fmax (MHz) | *pending cloud run* | *pending cloud run* | *pending cloud run* |
| Est. Total Power (mW) | *pending cloud run* | *pending cloud run* | *pending cloud run* |
| Design Area (µm²) | *pending cloud run* | *pending cloud run* | *pending cloud run* |
| GRT Overflow / Peak Usage | *pending cloud run* | *pending cloud run* | *pending cloud run* |
| DRT DRC Violations | *pending cloud run* | *pending cloud run* | *pending cloud run* |

## Cloud Execution (Zero Local EDA Installation)

All EDA tools run inside `openroad/orfs:latest` on **GitHub Actions** (`ubuntu-latest`):

```bash
# Optional helper using only Python `requests` (no git/gh required on laptop)
export GITHUB_TOKEN=<your-fine-grained-PAT>
python scripts/github_cloud_runner.py full --repo vlsi-ai-timing-closure --iterations 6 --clock-period 6.5
```

Or trigger directly from the **Actions** tab on GitHub → *RTL-to-GDSII AI Timing Closure & PPA Optimization* → **Run workflow**.

## Interactive Dashboard

Open `dashboard/index.html` directly in any browser (works offline via `file://` once `dashboard/data/results.js` and `dashboard/assets/` are unpacked from the downloaded GitHub Actions artifact, or click **Load results.json**).

## License

MIT License — see [LICENSE](LICENSE).
