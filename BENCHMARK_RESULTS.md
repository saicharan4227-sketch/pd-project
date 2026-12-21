# Benchmark Results (`BENCHMARK_RESULTS.md`)

**SiliconClosure Studio v4.0 Professional**
**Runtime:** Local Docker Desktop `29.10.2` (`siliconclosure-studio:1.1.0`, `OpenROAD 26Q4-3723-ge545fa7c8a`, `Yosys 0.68+post`)
**Host Hardware:** Windows 10, 8 CPUs, `7.69 GB` host RAM (`~1.92 GB` Docker VM RAM), `247.7 GB` free disk
**PDK:** SkyWater `sky130hd` (`sky130_fd_sc_hd__tt_025C_1v80.lib` — 130 nm planar open-source PDK)

*All power values below are vectorless pre-silicon OpenSTA estimates, NOT measured silicon power.*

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
