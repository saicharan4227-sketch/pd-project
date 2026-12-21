# SiliconClosure Studio 6.0 — Final QA Report (`FINAL_QA_REPORT.md`)

**Date:** 2026-12-21  
**Host:** ASUS VivoBook, Intel Core i3-1215U, `7.69 GB` usable RAM, Docker VM `~1.92 GB`, Windows  
**Runtime Image:** `siliconclosure-studio:2.1.0` (`OpenROAD 26Q4-3723-ge545fa7c8a`, `Yosys 0.68+post`, `KLayout Python`, `Icarus Verilog 12.0-3`, `Z3 4.13.3`, `Magic 8.3.105`, `Netgen 1.5.291`)

## Automated Test Suite Summary
- `python -m unittest discover -s tests -v`: **15 / 15 PASS**
- `pytest SiliconClosure/tests/ -v`: **35 / 35 PASS**
  - `test_siliconclosure_v4.py`: 9/9 PASS
  - `test_stage_validation.py`: 6/6 PASS
  - `test_v5_engineering.py`: 7/7 PASS
  - `test_v6_release.py`: 9/9 PASS
  - `test_v6_stabilize.py`: 4/4 PASS
- **Total Automated Tests:** **50 / 50 PASS**
- `python -m ptc.cli validate` (`claim_audit`): **PASS**

## Live Verification Acceptance Matrix (`up_counter8`, `sky130hd`)
- **10 / 13 checks live `PASS`**: Yosys Structural Check, Setup Timing, Hold Timing, Unconstrained Endpoints, Electrical DRV, OpenROAD DRT DRC, Antenna Check, KLayout GDSII Integrity, **Yosys RTL↔Synth Equivalence (`8/8 proven, 0 unproven`)**, **Icarus Verilog Simulation (`up_counter8_tb.v`, 260 cycles + VCD)**.
- **1 / 13 `NOT RUN` (tool verified ready!)**: Tim Edwards VLSI `Netgen 1.5.291` LVS (positive `PASS` and negative `FAIL` smoke-verified separately on `inv_pair`).
- **1 / 13 `ERROR` (honestly reported)**: Magic `8.3.105` physical DRC (`rc=139` loading modern `open_pdks` `sky130A.tech`).
- **1 / 13 `UNSUPPORTED`**: Commercial foundry signoff.

## Negative Failure-Detection Tests (No False PASS!)
| Negative Test | Expected | Actual |
| :--- | :---: | :---: |
| `up_counter8` @ `0.5 ns` clock | `FAIL` / `exit_code=2` | `exit_code=2`, `WNS_s=-0.8105 ns`, `16` violators, `timing_closed=False` |
| `up_counter8_bad` (`count + 8'd2`) in Yosys equiv | `FAIL` | `RC=1`, `2 unproven $equiv cells` (`count[1]`, `count[0]`) |
| `up_counter8_bad` (`count + 8'd2`) in Icarus Verilog | `FAIL` | `FAIL` reported cleanly |
| `inv_pair` mismatch in Netgen `1.5.291` LVS | `FAIL` | `FAIL` (`Netgen LVS: Netlists do not match`) |
| Optimizer `+7.32%` std-cell area bloat on fixed die | Rejected | Rejected (`stdcell_area_growth=+7.319%`), baseline ranked `#1` |
| Missing / empty GDSII file | Rejected | `False` with actionable error message |
| Corrupted metrics / invalid RTL / missing clock | Rejected | Caught loudly in validator / schema gate |

## Backups & Rollback
- Git checkpoint tags: `v4.0-checkpoint`, `v5.0-checkpoint`, `v6.0-stabilize-start`
- Database & settings backup: `C:\Users\saich\SiliconClosureProjects\_backups_v6_stabilize\`
- Previous `SiliconClosure Studio 5.0` install preserved intact for rollback.
