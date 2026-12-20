# Major Engineering Decisions & Architectural Trade-offs

This document explains every major engineering choice in the **AI-Assisted Timing Closure and PPA Optimization Framework for VLSI Physical Design (SKY130)**, framed as a senior PD/EDA engineer would justify it in design reviews and interviews.

---

## 1. Two-Stage Design Progression (`pipelined_alu8` → `simd_mac_engine`)
- **Decision:** Validate the complete RTL-to-GDSII pipeline on a compact 2-stage 8-bit pipelined ALU before running multi-iteration optimization on a 4-lane 16-bit signed SIMD MAC & DSP engine.
- **Why:** In production physical design, debugging PDK, SDC, Liberty, or flow-script bugs on a large block wastes hours of compute. A tiny verified design exposes integration issues (Yosys elaboration, pin/PDN placement, CTS, SPEF extraction, KLayout stream-out) in ~1–2 minutes, while `simd_mac_engine` introduces genuine timing pressure (parallel 16×16 multipliers, 40-bit reduction tree, saturating accumulator feedback, barrel shifter) and routing congestion.
- **Note on Clean-Room IP:** Existing classroom Verilog labs in the local workspace carried proprietary training copyright headers and were deliberately excluded; both designs in this repository are original MIT-licensed RTL with self-checking testbenches.

## 2. Cloud Execution via GitHub Actions + `openroad/orfs:latest`
- **Decision:** Run Yosys, OpenROAD, OpenSTA, KLayout, and Icarus Verilog inside the official `openroad/orfs:latest` container on GitHub Actions `ubuntu-latest` runners, with zero local EDA/WSL/Docker installation.
- **Why:** Reproducibility and zero workstation bloat. GitHub Actions provides free CI minutes (especially generous on GitHub Student Developer Pack / Pro and unlimited on public repositories), pinned container environments, automatic artifact archiving, and clean separation of compute from the developer's laptop.
- **Trade-off:** Standard GitHub-hosted runners have modest CPU/RAM (2–4 cores, 16 GB RAM), which suits blocks from a few hundred to tens of thousands of cells in `sky130hd` well, though full SoC-scale runs would require larger runners or hierarchical partitioning.

## 3. PDK Selection: SkyWater 130nm (`sky130hd`)
- **Decision:** Target the open-source SkyWater `sky130_fd_sc_hd` standard cell library integrated natively in ORFS.
- **Why:** Industry-recognized open PDK with realistic Liberty timing/power tables, LEF/DEF rules, parasitic extraction, KLayout DRC/layer maps, and GDSII stream-out.
- **Limitation Explicitly Stated:** `sky130hd` is a mature 130nm planar node — it does not capture FinFET/GAA effects (quantum confinement, self-heating, multi-patterning EUV DRC, extreme BEOL wire resistance dominance of 3nm–5nm nodes). However, the physical design closure methodology, STA graph analysis, and ML surrogate optimization generalize directly to advanced nodes.

## 4. Constraint Strategy: Intentional Baseline Timing Pressure
- **Decision:** Set `simd_mac_engine`'s target clock period to `6.5 ns` with `0.25 ns` setup uncertainty, `0.10 ns` hold uncertainty, and conservative baseline knobs (`CORE_UTILIZATION=50`, `PLACE_DENSITY=0.72`, `TNS_END_PERCENT=50`, `CELL_PAD_IN_SITES_GLOBAL_PLACEMENT=0`).
- **Why:** A trivially relaxed clock (e.g., 50 ns) produces zero violations on the first try, hiding the value of timing closure and optimization. Moderate timing pressure reveals realistic setup/hold slack, clock skew, wireload, and congestion trade-offs for the optimizer to improve.

## 5. Multi-Objective AI Optimization: Gaussian Process + Expected Improvement
- **Decision:** Use a Matérn-2.5 Gaussian Process Regressor (with `RandomForestRegressor` fallback) trained on real OpenROAD/OpenSTA run metrics to maximize Expected Improvement (EI) over a composite PPA score, plus strict Pareto frontier extraction.
- **Why:** Each full RTL-to-GDSII run takes minutes (expensive black-box function evaluation). Grid search scales exponentially ($O(k^d)$) across 9 knobs; Bayesian Optimization is sample-efficient, models non-linear interactions (e.g., `CORE_UTILIZATION` × `PLACE_DENSITY` × `ROUTING_LAYER_ADJUSTMENT`), balances exploration vs. exploitation via posterior uncertainty ($\sigma$), and requires only a handful of runs.
- **Why Random Forest Importance Is Gated (`n >= 20`):** On small datasets (`n = 5, p = 9`), tree-based feature importance overfits noise and is statistically invalid. In `autonomy-v3`, permutation feature importance with confidence intervals is suppressed whenever `n < 20` evaluations.

## 6. Composite Reward Function & Physical Feasibility Guardrails
- **Decision:** Weight setup WNS/TNS and hold WNS highest, apply heavy penalties to DRT DRC violations and GRT overflows, and reward relative power/area reductions versus baseline. Also enforce `PLACE_DENSITY ≥ CORE_UTILIZATION/100 + 0.10` during candidate decoding.
- **Why:** Without hard/soft feasibility guardrails, an optimizer cheats by collapsing area or power while breaking timing or generating hundreds of routing DRCs. Enforcing density headroom prevents illegal or hopelessly congested placement runs before wasting CI minutes.

## 7. Signoff-Style Post-Route OpenSTA Extraction (with SPEF)
- **Decision:** Run a dedicated `flows/tcl/post_route_sta.tcl` script loading `6_final.odb`, `6_final.sdc`, Liberty files, and routed `6_final.spef` parasitics.
- **Why:** Pre-route wireload/placement estimates often diverge sharply from post-route RC delays on high-fanout and multiplier nets. Extracting setup/hold WNS, TNS, top-20 critical paths, clock skew, DRV violators, area, and power from the routed database ensures honest apples-to-apples comparison.

## 8. Power Reporting Integrity (Estimated vs. Measured Silicon Power)
- **Decision:** Explicitly label all OpenSTA power numbers as **pre-silicon estimates (default switching activity, Liberty models)**.
- **Why:** Without gate-level VCD/SAIF activity files from realistic workloads, vectorless power analysis assumes uniform toggle rates (often 10–25%), which can differ substantially from real silicon power. Senior interviewers at NVIDIA, Qualcomm, AMD, Infineon, and Power Integrations immediately flag candidates who confuse estimated STA power with measured silicon power.

## 9. Visualization Strategy: Dual OpenROAD + KLayout Rendering
- **Decision:** Capture both OpenROAD GUI snapshots (placement/routing/power heatmaps via `xvfb-run -a openroad -gui`) and KLayout batch GDSII renders (`render_gds_klayout.py`).
- **Why:** OpenROAD gives analytical PD heatmaps during debugging; KLayout renders the actual streamed-out `6_final.gds` polygon stack. Having both guarantees at least one verified layout visual even if a headless OpenGL driver hiccups in CI.

## 10. Zero-Fabrication Dashboard Architecture
- **Decision:** Ship a standalone HTML/CSS/JS dashboard (`dashboard/index.html`) that loads `data/results.js` (or user-selected `results.json`) and displays an honest "Awaiting Cloud EDA Run" state when unpopulated.
- **Why:** Works offline via `file://` with no local server installation, keeps zero fake metrics in git, and makes the downloadable package self-contained for recruiters and interviewers.

## 11. Zero-Local-Install GitHub Automation (`github_cloud_runner.py`)
- **Decision:** Automate repo creation, commits (Git Data API), `workflow_dispatch`, run monitoring, log retrieval, and artifact download using Python `requests` only.
- **Why:** Strictly satisfies the constraint of installing zero additional software (`git`, `gh`, Docker, WSL, Ubuntu) on the user's laptop.
