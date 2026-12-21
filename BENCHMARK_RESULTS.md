# Benchmark Results (`BENCHMARK_RESULTS.md`)

**SiliconClosure Studio v5.0 Engineering Edition**
**Runtime:** Local Docker Desktop `29.10.2` (`siliconclosure-studio:1.1.0`, `OpenROAD 26Q4-3723-ge545fa7c8a`, `Yosys 0.68+post`)
**Host Hardware:** Windows, ASUS VivoBook (Intel Core i3-1215U, 8 CPUs logical, `7.69 GB` host RAM, `~1.92 GB` Docker VM RAM)
**PDK:** SkyWater `sky130hd` (`sky130_fd_sc_hd__tt_025C_1v80.lib` — 130 nm planar open-source PDK)

*All power values below are vectorless pre-silicon OpenSTA estimates, NOT measured silicon power.*

## Live v5.0 Local RTL-to-GDSII Executions (`POST_ROUTE_SPEF`)

| Design | Clock (ns) | Setup WNS (ns) | Setup TNS (ns) | Hold WNS (ns) | Fmax (MHz) | Die Area (µm²) | Std-Cell Area (µm²) | Util (%) | Detailed WL (µm) | Vias | DRT DRC | Est. Power (mW)* | Exit / Closed |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `up_counter8` (v4/v5 ref, `full_20261221_100216_99d0`) | `10.0` | `+8.106762` | `0.0` | `+0.369146` | `528.2` | `3,136.0` | `359.09` | `20.35` | `659.0` | `268` | `0` | `0.059211` | `0` / **YES** |
| `up_counter8` (**deliberate fail**, `0.5 ns`) | `0.5` | **`-0.810484`** | **`-10.366674`** | `+0.051075` | `763.08` | `3,136.0` | — | — | — | — | — | — | **`2` / NO** (`16` ep) |
| `router_1x3` (clean-room MIT) | `10.0` | `+7.057919` | `0.0` | `+0.405571` | `339.9` | `12,100.0` | `1,973.14` | `21.25` | `3,834.0` | `1,042` | `0` | `0.418268` | `0` / **YES** |
| `spi_controller` (clean-room MIT) | `10.0` | `+6.523484` | `0.0` | `+0.391789` | `287.64` | `12,100.0` | `1,936.86` | `20.86` | `3,653.0` | `1,190` | `0` | `0.338502` | `0` / **YES** |

### Real 3-Trial Fixed-Footprint Bayesian Optimization (`up_counter8`, `56×56 µm`, `10.0 ns`)

| Trial | Strategy | `PLACE_DENSITY` | `ABC_AREA` | `ROUTING_LAYER_ADJUSTMENT` | Setup WNS (ns) | Hold WNS (ns) | Std-Cell Area (µm²) | Est. Power (µW)* | DRC | Reward | Closed |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0` | `baseline` | `0.550` | `0` | default | `+6.6899` | `+0.3800` | `359.09` | `61.04` | `0` | `159.9443` | **YES** |
| `1` | `rule_seed` | `0.470` | `1` | default | `+6.7085` | `+0.3773` | `385.37` | `62.04` | `0` | `159.8816` | **YES** |
| `2` | `bayesian_rbf_ei` | `0.602` | `0` | `0.275` | **`+6.7157`** | `+0.3721` | **`359.09`** | `61.48` | `0` | **`160.5890`** | **YES** |

Result: `improved_over_baseline = True` (`+0.0258 ns` setup WNS at **identical die area `3,136.0 µm²` and identical std-cell area `359.09 µm²`**, `0` DRC across all trials). *Raw JSON: [`verified_outputs/v5_validation/up_counter8_opt_3trial.json`](verified_outputs/v5_validation/up_counter8_opt_3trial.json).*

*Note on area definitions:* **Die Area** is the full chip bounding box (`DIEAREA`). **Core Area** is the placement/row region inside the die margins (`CORE_AREA`). **Std-Cell / Design Area** is the sum of placed standard-cell footprints (`design_area_um2` reported by OpenROAD). **Utilization (%)** = `design_area_um2 / core_area_um2 × 100`.

## Live v4.0 Local RTL-to-GDSII Executions (`POST_ROUTE_SPEF`)

| Design | Target / Actual Clock | Setup WNS (ns) | Setup TNS (ns) | Hold WNS (ns) | Hold TNS (ns) | Fmax (MHz) | Die Area (µm²) | Std-Cell Area (µm²) | Util (%) | Detailed WL (µm) | Vias | Peak CUGR (%) | OVF | DRT DRC | Uncon. EP | Est. Total Power (mW)* | Timing Closed |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `pipelined_alu8` (`alu8_10ns_v4_live`) | `10.0` / `10.0` ns | `+3.789966` | `0.0` | `+0.251538` | `0.0` | `161.03` | `15,264.60` | `6,217.21` | `48.48` | `20,226` | `5,554` | `40.96` | `0` | `0` | `0` | `0.613505` | **YES** |
| `pipelined_alu8` (`alu8_6ns_true_v4_live`) | `6.0` / `6.0` ns | `+0.303126` | `0.0` | `+0.251909` | `0.0` | `175.53` | `15,264.60` | `6,378.62` | `49.74` | `21,853` | `5,697` | `43.35` | `0` | `0` | `0` | `1.087817` | **YES** |
| `pipelined_fir4` (fixed v4, `fir4_fixed_8ns_v4_live`) | `8.0` / `8.0` ns | `+2.144233` | `0.0` | `+0.247700` | `0.0` | `170.77` | `82,567.15` | `32,467.39` | `41.98` | `66,870` | `19,082` | `25.16` | `0` | `0` | `0` | `6.493590` | **YES** |

### Note on Invalidated First `6.0 ns` Attempt (`alu8_6ns_v4_live`)

The initial `alu8_6ns_v4_live` invocation passed `--clock 6.0` before `BF-12` was fixed. Because `rtl/pipelined_alu8/constraint.sdc` hardcoded `set clk_period 10.0`, OpenSTA actually constrained `10.0 ns` and `parse_reports.py` computed a mismatched `452.48 MHz`. This defect was caught by SHA-1 comparison, fixed in `constraint.sdc`, `post_route_sta.tcl` (`ACTUAL_CLOCK_PERIOD_NS`), and `parse_reports.py`, and re-run as `alu8_6ns_true_v4_live` (`actual_clock_period_ns = 6.0`).

## Exact Historical Reference Reproduction Comparison

| Reference | Prompt Reference | Live v4.0 Measurement | Delta |
| :--- | :---: | :---: | :---: |
| `pipelined_alu8` `10 ns` Setup WNS | `+3.789966 ns` | `+3.7899657818151904 ns` | `0.000000 ns` (**Exact match**) |
| `pipelined_alu8` `10 ns` Hold WNS | `+0.251538 ns` | `+0.25153788097720503 ns` | `0.000000 ns` (**Exact match**) |
| `pipelined_alu8` `6 ns` Setup WNS | `+0.303126 ns` | `+0.3031255332540116 ns` | `0.000000 ns` (**Exact match**) |
| `pipelined_alu8` `6 ns` Hold WNS | `+0.251909 ns` | `+0.25190872323349356 ns` | `0.000000 ns` (**Exact match**) |

## Preserved Historical `simd_mac_engine` Reference (Read-Only)

| Run | Clock | Setup WNS (ns) | Setup TNS (ns) | Hold WNS (ns) | Die Area (µm²) | Est. Power (mW)* | Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `iter00_baseline` | `6.5 ns` | `-0.442246` | `-2.341373` | `+0.242384` | `181,003.45` | `21.525` | Violates setup (NOT timing closed) |
| `iter03_doe_seed` | `6.5 ns` | `+0.062165` | `0.0` | n/a locally | n/a locally | `22.182` | `ABC_AREA=1`, `CORE_UTILIZATION=35` |
| `iter04_gaussian` | `6.5 ns` | `+0.072966` | `0.0` | `+0.199869` | `270,254.42` (**+49.31%**) | `22.005` | Confounded with `+49.31%` die-area growth |

## Benchmarks Not Executed Locally (Resource / Scope Limits)

Due to host RAM (`7.69 GB` total, `~1.92 GB` Docker VM RAM), Level 3–4 designs (`PicoRV32`, `Ibex`, `SERV`, `CVA6`, `BlackParrot`, macro-heavy SoCs) and multi-seed controlled `simd_mac_engine` fixed-footprint sweeps were **NOT executed locally**. Fixed-footprint `--die-area` / `--core-area` controls are implemented in `flow_runner.py` and `ptc run/optimize` for higher-memory hosts or GitHub Actions runners.
