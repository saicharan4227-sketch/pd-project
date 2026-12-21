# SiliconClosure Studio v6.0.0 — Engineering Edition Release Notes

**Release Date:** 2026-12-21  
**Branch:** `siliconclosure-v6` (checkpoint tag: `v5.0-checkpoint` → `6887633`)

## Critical Fixes (v5.0 → v6.0)
- **Fixed `Render GDS` `errno=2` Docker duplicate bind-mount bug (`V6-01`)**: verified live on 3 real `6_final.gds` files with PDK-colored `sky130hd.lyp` rendering (`docs/screenshots/up_counter8_gds_v6_pdk.png`).
- **Fixed Optimizer `improved=True` area-bloat bug (`V6-02`/`V6-03`)**: independent `max_stdcell_area_growth_pct=2.0%` + `max_power_growth_pct=5.0%` caps, baseline-normalized dimensionless scoring using `design_area_um2`, candidate deduplication, and explicit `Rejection Reason` column.
- **Fixed `STA REPORT ERROR: NONE`, CUGR decimal truncation / fake H/V `0` overflow, Fmax provenance labeling, native KLayout launch quoting, silent empty-run returns, and Settings strict defaults (`require_zero_unconstrained=True`)**.
- **Added automatic SQLite `.db.bak_pre_migration` backup before schema migrations**.
- **Added `siliconclosure-studio:2.0.0` runtime (`04_EDA_Runtime/Dockerfile.v6`)**: integrates real **`iverilog 12.0-3`**, **`z3 4.13.3`**, and **`magic 8.3.105`** (+11.8 MB download) while deliberately avoiding Ubuntu's FEM `netgen` mesh generator.

## Verification Evidence
- `python -m unittest discover -s tests -v`: **15/15 PASS**
- `pytest SiliconClosure/tests/ -v`: **31/31 PASS** (total **46/46 PASS**)
- `python -m ptc.cli validate`: **PASS**
- Independent raw-report traceability check (`up_counter8`): **7/7 exact match** (`0.000000` delta)
- Same-directory KLayout GDSII render (`sky130hd.lyp`): **3/3 PASS** (previously failed `errno=2`)
- Live Icarus Verilog `12.0` simulation (`pipelined_fir4_tb.v`): **PASS** (`rc=0`)
- Automated GUI control inventory: **16 menus, 51 actions, 0 empty actions, `chk_uncon=True`, Save/Cancel verified**

## Honest Remaining Limitations
- `Magic` binary is installed (`8.3.105`), awaiting a compatible `sky130A.tech` PDK rule deck for physical DRC (`NOT RUN`).
- `Yosys` gate-level RTL↔Synth equivalence on `sky130hd` requires behavioral Verilog cell models at `/opt/pdk_models/` (`UNAVAILABLE`).
- Tim Edwards VLSI `netgen-lvs` is **not** installed (Ubuntu's `netgen` package is a FEM mesh generator and was intentionally excluded) → `UNAVAILABLE`.
- Commercial foundry signoff remains `UNSUPPORTED`.
- Windows installer EXE is built with `.NET csc.exe` (not code-signed; clean Windows 10/11 VM test unavailable).
