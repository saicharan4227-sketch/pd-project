# User Manual (`USER_MANUAL.md`)

**SiliconClosure Studio v4.0 Professional**

## Getting Started

1. Launch **SiliconClosure Studio 4.0** from the Desktop shortcut (or run `python SiliconClosure/desktop/main.py` from the source tree).
2. Check the **Runtime & Diagnostics** tab to verify host CPU/RAM profile and detected EDA backend (`native`, `wsl2`, `docker`, or `none` offline mode).
3. To inspect preserved historical runs immediately, expand **Historical References (Read-Only)** in the left Project Explorer and double-click `pipelined_alu8` or `simd_mac_engine`. Historical runs are explicitly tagged `[HISTORICAL REFERENCE]` and are never presented as new user runs.

## Creating a New Project (10-Step Wizard)

Click **New Project** (`Ctrl+N`) to open the wizard:
- **Beginner Mode:** supply project name, `.v`/`.sv` RTL files, top module (auto-detected), and target clock period. A documented starter SDC constraint file is generated automatically when none is supplied.
- **Advanced Mode:** additionally specify platform (`sky130hd`, `sky130hs`, `nangate45`, `asap7`, `gf180`, `ihp-sg13g2`), custom SDC/Liberty/LEF files, utilization, placement density, fixed-footprint lock (`DIE_AREA`/`CORE_AREA`), optimization objective, max die-area growth policy (default `2.0%`), and mandatory verification gates.

Step 10 runs real pre-flight validation (`validate_design_inputs`) checking syntax balance, duplicate modules, missing files, unresolved references, and SDC clock definitions.

## Running Implementation Flows

Select your project in Project Explorer, then use the top toolbar:
- **Synth**, **Floorplan**, **Place**, **CTS**, **Route**, or **Full RTL→GDS**
- Live logs stream in the bottom **Execution Logs & Command Console** dock without freezing the GUI.
- Click **Cancel** at any time to terminate the active EDA process cleanly.

## Interactive Layout Viewer & Cross-Probing

- Load any run's `cell_coords.csv` or `6_final.def` (automatically loaded after a flow completes, or manually via **Open Layout**).
- Mouse wheel to zoom, drag to pan, **Fit** to frame the entire die, **Ruler** to measure micron distances between two points, **Find instance...** to search and highlight cells.
- Toggle visibility for **Die**, **Core**, **Std Cells**, **Flip-Flops**, and **Macros**.
- In **Timing & Paths**, click any critical timing path row to display its step-by-step pin/cell/fanout/slew/delay breakdown and highlight the corresponding physical cells in red inside the Layout Viewer!

## Exporting Reports

Click **Export** (`Ctrl+E`) to export the active run in:
- Standalone offline **HTML** (opens via `file://` in Chrome/Edge with no server or internet)
- **PDF** (`reportlab`)
- **CSV**
- **JSON**
- **Plain Text**
- **Excel `.xlsx`** (`openpyxl`)

## CLI Usage (`ptc`)

```powershell
python -m ptc.cli doctor
python -m ptc.cli validate
python -m ptc.cli compare --baseline base.json --candidate opt.json --max-area-growth 2.0 --strict
python -m ptc.cli run --top pipelined_alu8 --rtl rtl/pipelined_alu8/pipelined_alu8.v --sdc rtl/pipelined_alu8/constraint.sdc --platform sky130hd --clock 10.0
```
Exit codes: `0` = timing closed & feasible, `2` = flow ran but not closed, `3` = tool/runtime/validation error, `4` = schema/claim-gate failure.
