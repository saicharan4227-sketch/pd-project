# Technical Project Report

**Title:** AI-Assisted Timing Closure and PPA Optimization Framework for Advanced VLSI Physical Design
**Repository:** https://github.com/saicharan4227-sketch/pd-project
**PDK / Corner:** SkyWater 130nm High-Density (`sky130hd`, `sky130_fd_sc_hd__tt_025C_1v80`)
**EDA Toolchain:** Icarus Verilog, Yosys, OpenROAD `26Q4-3723-ge545fa7c8a` (CUGR + TritonRoute + OpenDB), OpenSTA, KLayout
**Cloud Execution:** GitHub Actions (`ubuntu-latest`, container `openroad/orfs:latest`) — **0 local software installed**
**Verified Run:** [Run #2 (`50495884417`)](https://github.com/saicharan4227-sketch/pd-project/actions/runs/50495884417) — **Success** (`29m 37s`, reproducible bit-for-bit with Run #1 `50491471337`)

> **Engineering Integrity Statement**
> - All timing, area, cell count, wirelength, via, congestion, and DRC figures below come directly from real OpenROAD/OpenSTA/Yosys cloud executions.
> - Power numbers reported by OpenSTA are **pre-silicon vectorless estimates** (Liberty models + default switching activity), **not** measured silicon power.
> - These implementations are open-source PDK physical design studies — **not** manufactured or taped-out silicon.

---

## 1. Executive Summary

This project delivers an automated, end-to-end RTL-to-GDSII physical design and Bayesian PPA (Power, Performance, Area) optimization pipeline executed completely in the cloud via GitHub Actions. Following a two-stage verification methodology:

1. **Stage 1 (`pipelined_alu8`, 10.0 ns target):** Validated functional simulation (19/19 tests passed), synthesis, floorplanning, PDN generation, placement, CTS, routing, antenna checking, post-route SPEF STA, and GDSII stream-out (`1.38 MB`), closing cleanly with `WNS_setup = +3.790 ns`, `WNS_hold = +0.252 ns`, `0` DRC violations, and `0` CUGR routing overflow.
2. **Stage 2 (`simd_mac_engine`, 6.5 ns target = 153.85 MHz):** A 4-lane 16-bit signed SIMD Multiply-Accumulate & DSP engine (7/7 tests passed) with intentionally aggressive baseline timing constraints. Starting from a timing-violating baseline (**`WNS_setup = -0.4422 ns`**, **`TNS_setup = -2.3414 ns`**, `Fmax = 144.05 MHz`), our **Matérn-2.5 Gaussian Process + Expected Improvement** Bayesian optimizer closed timing completely in 5 total trials (**`iter04_gaussian`**):
   - **Setup WNS:** `-0.4422 ns` → **`+0.0730 ns`** (**+0.5152 ns slack recovery**)
   - **Setup TNS:** `-2.3414 ns` → **`0.0000 ns`** (**100% elimination of negative slack**)
   - **Achieved Fmax:** `144.05 MHz` → **`155.59 MHz`** (**+8.0%**)
   - **Hold WNS:** `+0.2424 ns` → **`+0.1999 ns`** (clean, 0 hold violations)
   - **Setup Clock Skew (incl. 0.25 ns uncertainty):** `0.2994 ns` → **`0.2891 ns`** (pure spatial skew: `49.4 ps` → `39.0 ps`, **−21.1%**)
   - **Standard-Cell Area:** `98,339.32 µm²` → **`98,309.29 µm²`** (**−0.03%**)
   - **Estimated Total Power (pre-silicon):** `21.525 mW` → `22.005 mW` (**+2.23% trade-off**; −0.80% vs. best DOE seed `iter03_doe_seed` at `22.182 mW`)
   - **DRC / DRV / Hold / Overflow:** **`0 / 0 / 0 / 0`**
   - **Pareto Frontier:** `['iter00_baseline', 'iter04_gaussian']`

---

## 2. Design Architecture & Verification

### 2.1 Functional Simulation (Icarus Verilog)
Both RTL modules are clean-room MIT-licensed Verilog-2001 designs verified prior to synthesis:
- `pipelined_alu8_tb`: **`19 tests run, 0 errors`** (`$finish` at 406 ns)
- `simd_mac_engine_tb`: **`7 tests run, 0 errors`** (`$finish` at 336 ns)

### 2.2 Stage 2 Microarchitecture (`simd_mac_engine`)
- **Stage 1:** Registered 64-bit operand capture, 4×64-bit weight register bank read/write, mode & shift decode.
- **Stage 2:** Four parallel signed 16×16 → 32-bit multipliers + lane positivity mask reduction (`s2_pos_mask`) — **primary critical-path & switching-power hotspot**.
- **Stage 3:** Balanced 40-bit reduction adder tree (`dot_sum`), max-pool comparator tree, absolute-sum tree, and 40-bit accumulator feedback (`acc_reg`).
- **Stage 4:** Programmable barrel right-shift with rounding, symmetric 32-bit saturation clamp (`SAT_MAX` / `SAT_MIN`), and output registers.

---

## 3. Verified Implementation Metrics

### 3.1 Stage 1 vs. Stage 2 Summary

| Metric | Stage 1: `pipelined_alu8` (10.0 ns) | Stage 2 Baseline (`iter00_baseline`, 6.5 ns) | Stage 2 AI-Optimized (`iter04_gaussian`, 6.5 ns) | Delta (Opt vs Base) |
| :--- | :---: | :---: | :---: | :---: |
| Setup WNS (ns) | `+3.7900` | `-0.4422` *(VIOLATED)* | **`+0.0730`** *(MET)* | **`+0.5152 ns`** |
| Setup TNS (ns) | `0.0000` | `-2.3414` | **`0.0000`** | **`+2.3414 ns` (100% closed)** |
| Hold WNS (ns) | `+0.2515` | `+0.2424` | `+0.1999` | `-0.0425 ns` *(clean)* |
| Hold TNS (ns) | `0.0000` | `0.0000` | `0.0000` | `0.0000` |
| Setup Skew (pure / w/ 0.25 ns unc.) | `3.4 ps` / `0.2534 ns` | `49.4 ps` / `0.2994 ns` | **`39.0 ps` / `0.2891 ns`** | **`−21.1%` pure skew** |
| Effective Period (ns) | `6.2100` | `6.9422` | **`6.4270`** | **`−0.5152 ns`** |
| Achieved Fmax (MHz) | `161.03` | `144.05` | **`155.59`** | **`+8.0%`** |
| Est. Internal Power (mW)* | `0.367` | `12.179` | `11.700` | `−3.9%` |
| Est. Switching Power (mW)* | `0.247` | `9.346` | `10.300` | `+10.2%` |
| Est. Leakage Power (nW)* | `2.80` | `44.55` | `55.00` | `+23.4%` |
| Est. Total Power (mW)* | `0.614` | `21.525` | `22.005` | `+2.23%` |
| Standard-Cell Area (µm²) | `6,217.21` | `98,339.32` | **`98,309.29`** | **`−30.03 µm²` (−0.03%)** |
| Die Area (µm²) | `15,264.60` | `181,003.45` | `270,254.42` | `+49.3%` *(lower util. trade-off)* |
| Core Area (µm²) | `12,824.80` | `169,471.29` | `255,313.62` | `+50.7%` |
| Final Utilization (%) | `48.48%` | `58.03%` | `38.51%` | `−19.52 pp` |
| Logic Cells | `719` | `8,767` | `11,675` | `+33.2%` *(ABC_AREA=1)* |
| Flip-Flops | `41` | `727` | `727` | `0%` |
| Total Instances (incl. fill/decap/tap) | `2,157` | `24,251` | `40,946` | `+68.8%` |
| Global Wirelength (µm) | `31,581` | `383,384` | `498,890` | `+30.1%` |
| Detailed Wirelength (µm) | `20,226` | `247,320` | `333,474` | `+34.8%` |
| Total Vias | `5,554` | `63,537` | `73,675` | `+16.0%` |
| DRT DRC Violations | `0` | `0` | `0` | Clean |
| DRV Violator Lines (`drv_violators.rpt`) | `0` | `0` | `0` | Clean |
| GDSII File Size | `1.38 MB` | — | `12.86 MB` | Real polygons |

*\*Pre-silicon OpenSTA vectorless estimates (default activity, Liberty `tt_025C_1v80`), NOT measured silicon power.*

### 3.2 Full AI Optimization Trajectory (`simd_mac_engine`, 6.5 ns)

| Run ID | Strategy | Score | Setup WNS (ns) | Setup TNS (ns) | Hold WNS (ns) | Est. Power (mW)* | Std-Cell Area (µm²) | Cells | Detailed WL (µm) | DRC | Runtime (s) | Pareto |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `iter00_baseline` | baseline | `-150.88` | `-0.4422` | `-2.3414` | `+0.2424` | `21.525` | `98,339.32` | `8,767` | `247,320` | `0` | `370.5` | ★ |
| `iter01_doe_seed` | doe_seed | `-229.22` | `-0.6708` | `-2.9484` | `+0.2174` | `23.018` | `101,173.28` | `8,939` | `294,533` | `0` | `283.7` | — |
| `iter02_doe_seed` | doe_seed | `-210.90` | `-0.6281` | `-2.0166` | `+0.2502` | `22.544` | `101,145.76` | `8,864` | `275,932` | `0` | `313.1` | — |
| `iter03_doe_seed` | doe_seed | `+6.16` | `+0.0622` | `0.0000` | `+0.1760` | `22.182` | `98,328.05` | `11,645` | `330,521` | `0` | `321.1` | — |
| **`iter04_gaussian`** | **GP + EI** | **`+7.87`** | **`+0.0730`** | **`0.0000`** | **`+0.1999`** | **`22.005`** | **`98,309.29`** | `11,675` | `333,474` | `0` | `317.0` | **★** |

**Best AI-Selected Physical Design Knobs (`iter04_gaussian`):**
- `CORE_UTILIZATION = 34` (vs. `50`)
- `PLACE_DENSITY = 0.598` (vs. `0.72`)
- `TNS_END_PERCENT = 69` (vs. `50`)
- `SETUP_SLACK_MARGIN = 0.098 ns` (vs. `0.0`)
- `HOLD_SLACK_MARGIN = 0.101 ns` (vs. `0.0`)
- `CELL_PAD_IN_SITES_GLOBAL_PLACEMENT = 2` (vs. `0`)
- `CTS_CLUSTER_SIZE = 26` (vs. `30`)
- `ROUTING_LAYER_ADJUSTMENT = 0.202` (vs. `0.30`)
- `ABC_AREA = 1` (vs. `0`)

---

## 4. Critical Path & Congestion Analysis

### 4.1 Baseline Critical Data-Path Endpoints (`setup_endpoints.rpt`)
The baseline had **18 violating synchronous endpoints** reported in `setup_endpoints.rpt` (20 total in ORFS native summary):
1. `s1_b0[5]$_DFF_PN0_/Q → s2_pos_mask[0]$_DFF_PN0_/D`: **`-0.44 ns` (VIOLATED)** — 16×16 signed multiplier + zero-reduction OR tree.
2. `s1_a0[6]$_DFF_PN0_/Q → s2_p0[30]$_DFF_PN0_/D`: **`-0.44 ns` (VIOLATED)** — multiplier MSB carry path.
3. `s1_b2[4]$_DFF_PN0_/Q → s2_pos_mask[2]$_DFF_PN0_/D`: **`-0.35 ns` (VIOLATED)**
4. `s1_a0[6]$_DFF_PN0_/Q → s2_p0[28]$_DFF_PN0_/D`: **`-0.23 ns` (VIOLATED)**
5. `s1_b3[3]$_DFF_PN0_/Q → s2_pos_mask[3]$_DFF_PN0_/D`: **`-0.15 ns` (VIOLATED)**
6. `s2_p0[9]/p2[8] → s3_val[35,37,39]/acc_reg[35]`: **`-0.12 ns` to `-0.07 ns` (VIOLATED)** — 40-bit reduction adder + accumulator feedback.

In **`iter04_gaussian`**, **all 80 worst reported endpoints passed (`0` violations)**, with the worst endpoint improving to `s2_p0[31] → s3_val[0]` at **`+0.07 ns` (MET)**.

> *Note on STA Analysis:* `report_checks` captures asynchronous reset (`rst_n`) recovery paths as well as synchronous clock-to-clock data paths; separating `setup_endpoints.rpt` isolates the true microarchitectural data-path bottlenecks from async reset distribution.

### 4.2 CUGR Global Routing Layer Usage (`[INFO GRT-0130]`)
Both designs achieved **`0.00` total global routing overflow**, well below the 75% congestion threshold:

| Layer | Dir | Stage 1 (`pipelined_alu8`) Usage (%) | Stage 2 Baseline (`iter00_baseline`) Usage (%) | Stage 2 AI-Optimized (`iter04_gaussian`) Usage (%) |
| :--- | :---: | :---: | :---: | :---: |
| `li1` | V | `0.00%` | `0.00%` | `0.00%` |
| `met1` | H | `36.90%` | **`37.58%`** *(peak)* | `32.49%` *(−5.09 pp)* |
| `met2` | V | **`40.96%`** *(peak)* | `36.61%` | **`33.97%`** *(peak, −2.64 pp)* |
| `met3` | H | `7.75%` | `10.03%` | `7.42%` *(−2.61 pp)* |
| `met4` | V | `7.29%` | `9.52%` | `7.18%` *(−2.34 pp)* |
| `met5` | H | `0.00%` | `3.07%` | `1.26%` *(−1.81 pp)* |
| **Total** | — | `26.98%` | `26.70%` | **`23.48%` (−3.22 pp)** |

During Stage 2 baseline global routing, OpenROAD detected **8 antenna violations** and automatically repaired all of them using **5 metal-layer jumpers + 4 antenna diodes** (`0` net/pin violations). On `iter04_gaussian`, **9 initial antenna violations** were automatically repaired using **5 jumpers + 11 diodes** (`0` final violations). Re-running `iter04_gaussian` independently (`50503404396`) matched Run #2 **bit-for-bit** (`global_wirelength = 498,890 µm`, `detailed_wirelength = 333,474 µm`, `vias = 73,675`, `DRC = 0`).

---

## 5. Key Engineering Insights & Honest Trade-offs

1. **Why `ABC_AREA=1` Unlocked Timing Closure:** Random Forest feature importance ranked `ABC_AREA` #1 and `CORE_UTILIZATION` #2. Mapping the four 16×16 multipliers with area-driven ABC decomposition produced smaller, finer-grained gates (`8,767 → 11,675` cells, slightly *lower* total cell area `98,339 → 98,309 µm²`), cutting cell internal power (`12.18 → 11.70 mW`) and breaking the `-0.44 ns` `s2_pos_mask` critical path.
2. **Honest Area & Wirelength Trade-off:** Lowering `CORE_UTILIZATION` (`50% → 34%`) eliminated setup violations and reduced spatial clock skew (`49.4 → 39.0 ps`), **at the cost of +49.3% die area (`181k → 270k µm²`), +34.8% detailed wirelength (`247 → 333 mm`), and +2.23% estimated switching-dominated total power (`21.53 → 22.01 mW`).** That is why **`iter00_baseline` and `iter04_gaussian` both sit on the Pareto frontier.**
3. **Why Bayesian Optimization Outperformed Random DOE Seeds:** Two aggressive placement-spreading seeds (`iter01`, `iter02` with `ABC_AREA=0`) *degraded* WNS (`-0.67 ns`, `-0.63 ns`) because spreading without restructuring lengthened RC wire delays across the multipliers. After observing `iter03` (`ABC_AREA=1`), the GP-EI surrogate immediately locked onto the `ABC_AREA=1` region and refined `CORE_UTILIZATION`, `PLACE_DENSITY`, `TNS_END_PERCENT`, and `CTS_CLUSTER_SIZE` to achieve the **best WNS (`+0.073 ns`), smallest cell area (`98,309 µm²`), lower estimated power than `iter03` (`22.005` vs `22.182 mW`), and highest composite score (`+7.87`).**

---

## 6. Limitations & Next Steps Toward Production Signoff

- **Single-corner TT analysis:** Expand to MCMM (`SS/TT/FF` corners, cold & hot for FinFET temperature inversion).
- **Vectorless power:** Annotate OpenSTA with gate-level VCD/SAIF switching activity from real MAC workloads.
- **Physical signoff:** Add full KLayout/Magic DRC + Netgen LVS checks and OpenROAD PDN IR-drop (`analyze_power_grid`) to CI.
- **Node scope:** `sky130hd` (130nm planar) demonstrates methodology cleanly; advanced 5nm/3nm FinFET/GAA effects (multi-patterning, extreme BEOL RC dominance, POCV/SOCV) require foundry PDKs.
