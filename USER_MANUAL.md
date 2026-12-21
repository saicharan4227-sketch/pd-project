# User Manual (`USER_MANUAL.md`)

**SiliconClosure Studio v5.0 Engineering Edition**

## Getting Started

1. Launch **SiliconClosure Studio 5.0** from the Desktop shortcut (or run `SiliconClosure-Studio-5.0.exe --open-project up_counter8` to jump directly into an existing project).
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

- Load any run's `6_final.def` or `cell_coords.csv` (automatically loaded after a flow completes, or manually via **Open Layout**).
- Mouse wheel to zoom, drag to pan, **Fit** to frame the entire die (auto-fitted on open/resize), **Ruler** to measure micron distances between two points, **Find cell or net...** to search and highlight cells or nets.
- Toggle visibility for **Die**, **Core**, **Rows**, **Cells**, **Pins**, **PDN** (`VDD`/`VSS`), **Vias**, **DRC**, and individual metal layers (`li1`, `met1`–`met5`).
- Switch between **Vector DEF/CSV** and **GDSII Image** (click **Render GDS** to generate an authentic KLayout PNG preview inside Docker).
- In **Timing & Paths**, row `0` auto-selects on open to populate its step-by-step pin/cell/fanout/cap/slew/delay breakdown alongside the **Setup Slack Histogram**, and highlights the physical cells in the Layout Viewer!

## Dedicated Optimization Workspace

Open the **Optimization Workspace** tab to run real Docker/ORFS parameter exploration:
- Select objective (`balanced_ppa`, `timing`, `area`, `power`), trial count, max die-area growth cap, and **Fixed Footprint** lock.
- Click **Start Optimization** (supports **Pause**, **Resume**, and **Cancel**). Every candidate executes a real ORFS run; violating candidates are strictly rejected.
- Export results as reproducible JSON via **Export JSON**.

## Settings & Integrated Verification

- Open **Settings > Preferences...** (or toolbar **Settings**) to configure CPU threads (default `2` for 8 GB RAM laptops), memory warning threshold, Docker image, tool paths, PDK, clock/utilization/density defaults, and storage directories in `settings.json`.
- In **Verification & Correlation**, run live open-source checks (`PASS`/`FAIL`/`NOT RUN`/`UNAVAILABLE`/`UNSUPPORTED`) or import commercial reports (`Innovus`, `Tempus`, `PrimeTime`, `Calibre`).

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
