# Verification Report (`VERIFICATION_REPORT.md`)

**SiliconClosure Studio v4.0 Professional**

| Check | `alu8_10ns_v4_live` | `alu8_6ns_true_v4_live` | `fir4_fixed_8ns_v4_live` | Notes |
| :--- | :---: | :---: | :---: | :--- |
| Pre-flight Design Validation | PASS | PASS | PASS | Syntax balance, top module, SDC clock |
| Yosys Synthesis | PASS | PASS | PASS | `Yosys 0.68+post` |
| OpenROAD P&R / CTS / GRT / DRT | PASS | PASS | PASS | `26Q4-3723-ge545fa7c8a` |
| Post-Route SPEF Extraction | `POST_ROUTE_SPEF` | `POST_ROUTE_SPEF` | `POST_ROUTE_SPEF` | Actual RC parasitics read |
| Actual SDC Clock Verification | `10.0 ns` (matched) | `6.0 ns` (matched) | `8.0 ns` (matched) | Verified via `ACTUAL_CLOCK_PERIOD_NS` (`BF-12`) |
| Setup Timing (`WNS>=0, TNS=0`) | **PASS** (`+3.7900 ns`) | **PASS** (`+0.3031 ns`) | **PASS** (`+2.1442 ns`) | `0` setup violating endpoints |
| Hold Timing (`WNS>=0, TNS=0`) | **PASS** (`+0.2515 ns`) | **PASS** (`+0.2519 ns`) | **PASS** (`+0.2477 ns`) | `0` hold violating endpoints |
| Unconstrained Endpoints | `0` | `0` | `0` | From `check_setup -verbose` |
| Electrical DRV Violators | `0` | `0` | `0` | Max slew / cap / fanout |
| Global Route Overflow (CUGR) | `0` | `0` | `0` | Zero congested GCells |
| Detailed Route DRC (OpenROAD DRT) | `0` | `0` | `0` | Clean DRT |
| STA Report Errors (`post_route_sta.tcl`) | `0` warnings | `0` warnings | `0` warnings | No silent `catch {}` blocks |
| Physical Coordinate Export (`cell_coords.csv`) | PASS (`47 KB`) | PASS | PASS | Real OpenDB instance coordinates |
| LVS (Magic / Netgen) | **UNAVAILABLE** | **UNAVAILABLE** | **UNAVAILABLE** | Not bundled in local Docker image |
| Icarus Verilog RTL Simulation | **UNAVAILABLE** | **UNAVAILABLE** | **UNAVAILABLE** | Not installed locally; FIR verified via Python cycle-accurate model + `pipelined_fir4_tb.v` provided |
| Commercial Signoff (PrimeTime/Tempus/Calibre) | **UNAVAILABLE** | **UNAVAILABLE** | **UNAVAILABLE** | Pre-silicon open-source PDK flow only |

## Power Estimate Disclaimer

All power values in `BENCHMARK_RESULTS.md` and exported reports are **vectorless pre-silicon OpenSTA estimates** (default toggle activity, `sky130_fd_sc_hd__tt_025C_1v80.lib`). They are **NOT** activity-based (VCD/SAIF) or measured silicon power.
