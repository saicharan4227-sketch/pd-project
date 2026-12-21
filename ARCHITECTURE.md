# Architecture Specification (`ARCHITECTURE.md`)

**SiliconClosure Studio v5.0 Engineering Edition**

## Overview

SiliconClosure Studio v5.0 is a modular, locally executable Windows desktop EDA workstation powered by **PySide6 (Qt 6)**, **SQLite**, **Matplotlib**, and a managed local **OpenROAD-flow-scripts (ORFS)** backend.

```text
SiliconClosure/
├── application/        # End-to-end RTL-to-GDSII flow orchestration (flow_runner.py)
├── desktop/            # Native PySide6 workstation, 10-step wizard, Dark/Light themes, dialogs, DEF wire layout viewer
├── settings/           # Persistent validated settings.json manager (laptop-tuned 2-thread defaults)
├── backend/            # Backend service namespace
├── design_import/      # Multi-file Verilog/SV/SDC/Lib/LEF/SPEF validator & top-module detector
├── synthesis/          # Stage config namespace (Yosys via ORFS)
├── floorplanning/      # Floorplan & fixed DIE_AREA/CORE_AREA support
├── placement/          # Global/detailed placement configuration
├── power_planning/     # PDN stage namespace
├── clock_tree/         # CTS stage namespace
├── routing/            # CUGR global & DRT detailed routing namespace
├── extraction/         # OpenRCX SPEF verification namespace
├── timing/             # Unified feasibility engine, stage_validation.py, OpenROAD 26Q4 path browser & MCMM
├── optimization/       # Hybrid AI engine + dedicated workspace_runner.py (Bayesian RBF-EI over real ORFS runs)
├── verification/       # Integrated open-source verification runner + commercial correlation importer
├── machine_learning/   # Surrogate modeling namespace
├── visualization/      # Real DEF/LEF/CSV/DRC parser (wires, vias, PDN, rows, pins, cell categories)
├── reporting/          # Standalone offline HTML, PDF, CSV, JSON, TXT, XLSX exporter
├── runtime/            # Native → WSL2 → Docker auto-detection, health checks, HW profiling
├── database/           # SQLite ProjectStore, isolated workspaces, SHA-256 hashing, archive/restore
├── benchmarks/         # Benchmark execution namespace
├── tests/              # Comprehensive pytest suite (unit, regression, failure-injection, FIR)
├── installer/          # PyInstaller spec & native Windows Setup Wizard EXE builder
└── documentation/      # Documentation namespace
```

## Preserved Backward-Compatible Assets

- `ptc/cli.py` — Unified CLI (`doctor`, `validate`, `compare`, `run`, `optimize`, `eco`, `autoclose`, `report`)
- `scripts/` — Legacy Layer A/B/C modules (hardened in v4.0)
- `flows/` — ORFS `config.mk` files & hardened Tcl scripts (`post_route_sta.tcl`, `render_layout.tcl`, `eco_extract_and_apply.tcl`)
- `rtl/` — Clean-room MIT designs (`pipelined_alu8`, `simd_mac_engine`, corrected `pipelined_fir4` + TB)
- `schemas/` — JSON Schemas (`metrics.schema.json`, `provenance.schema.json`)
- `verified_outputs/` — Read-only historical reference outputs (never overwritten or presented as new user runs)
- `dashboard/` — Legacy 7-tab offline browser dashboard (preserved)

## Runtime Backend Priority

1. **Native Windows EDA binaries** (`openroad` & `yosys` on `PATH`)
2. **Managed WSL2 Linux distro** with OpenROAD & Yosys installed
3. **Docker Desktop** running `siliconclosure-studio:1.1.0` (`openroad 26Q4-3723-ge545fa7c8a`, `Yosys 0.68+post`, `klayout` Python module, `kepler-formal`, platforms: `sky130hd`, `sky130hs`, `nangate45`, `asap7`, `gf180`, `ihp-sg13g2`, `gt2n`)
4. **Offline Mode** — GUI, SQLite project browser, STA path analysis, DEF/CSV layout viewer, commercial correlation importer, and multi-format report exporter remain fully usable even when no EDA runtime is available.

## Security & Privacy

- User designs remain strictly local inside `%USERPROFILE%\SiliconClosureProjects\<project_id>\` unless explicitly exported or uploaded by the user.
- No tokens or credentials are embedded in source code or desktop binaries.
- Every input file and configuration dictionary is hashed with SHA-256 for reproducible provenance.
