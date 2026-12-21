# Changelog (`CHANGELOG.md`)

## Version 6.0.0 Engineering Edition (`siliconclosure-v6`) — 2026-12-21

### Fixed
- **Confirmed KLayout `Render GDS` `errno=2` Failure (`V6-01`)**: `main_window.py` passed `out_png = gds.parent / "klayout_render.png"` to `render_gds_preview_png()`, causing duplicate Windows bind mounts (`-v <same_dir>:/gds -v <same_dir>:/out`) on Docker Desktop/WSL2 that made `/gds/6_final.gds` fail with `ENOENT`. Fixed by deduplicating identical resolved host mounts in `RuntimeManager.run_container_bash()`, passing paths via environment variables (spaces/Unicode safe), verifying existence & size inside the container before `load_layout`, and loading PDK `.lyp` layer properties (`sky130hd.lyp`).
- **Confirmed Optimizer Area-Bloat Bug (`V6-02` & `V6-03`)**: Fixed `improved=True` being set when setup WNS gained `+35.4 ps` while standard-cell area grew `+7.32%` (`359.09 → 385.37 µm²`) at fixed die area. Added independent `max_stdcell_area_growth_pct` (`2.0%`) and `max_power_growth_pct` (`5.0%`), dimensionless baseline-normalized relative scoring in `constrained_pareto_select()`, candidate config deduplication (`skipped_duplicate`), and explicit `Rejection Reason` column in `tbl_opt`.
- **`STA REPORT ERROR: NONE` Diagnostic Bug (`V6-04`)**: Filtered `NONE` from `=== REPORT_ERRORS ===` parsing in `scripts/parse_reports.py` and GUI display.
- **CUGR Congestion Precision & Honesty (`V6-05`)**: Preserved float precision + `wire_demand`/`via_demand`, changed unreported H/V overflow columns from fake `0` to `None` (`N/A`), and relabeled `max_layer_usage_pct` as **Max Avg Layer Usage** (distinct from localized GCell congestion).
- **Fmax Provenance (`V6-06`)**: Tagged `fmax_is_estimated=True` and `fmax_basis` (`not clock-sweep validated`), relabeling `Est. Fmax*` across GUI & all 6 exports.
- **Settings & Verification Defaults (`V6-07`–`V6-12`)**: Defaulted `require_zero_unconstrained=True`; added `Browse...`, `Test Connection`, `Magic`/`Netgen` paths, `preferred_backend`, and `max_stdcell_area_growth_pct` in `SettingsDialog`; fixed native KLayout launch quoting (`subprocess.Popen`); wired active `Settings` policy into `_load_metrics_dict`; added pre-migration SQLite `.db.bak_pre_migration` backup; standardized status enums (`PASS`/`FAIL`/`NOT RUN`/`UNAVAILABLE`/`UNSUPPORTED`/`ERROR`); removed silent returns on missing active run; added Docker OOM (`exit 137`) diagnostic message.

### Added
- **Docker Verification Runtime `siliconclosure-studio:2.0.0`** (`04_EDA_Runtime/Dockerfile.v6`, `+11.8 MB` download / `+34 MB` disk): installs real **`iverilog 12.0-3`**, **`z3 4.13.3`**, and **`magic 8.3.105`** while deliberately excluding Ubuntu's `netgen` finite-element mesh generator so VLSI LVS is never misreported.
- **Real Icarus Verilog Simulation Runner** (`run_iverilog_simulation()`): verified live against `rtl/samples/pipelined_fir4.v` + `pipelined_fir4_tb.v` (`PASS`, `rc=0`).
- **v6.0 Engineering Audit & Regression Suite**: `PROJECT_AUDIT_V6.md`, `SiliconClosure/tests/test_v6_release.py` (now **15/15 `unittest` + 31/31 `pytest` = 46/46 PASS**), and raw-report traceability matrix (`verified_outputs/v6_validation/traceability_matrix_up_counter8.json`, 7/7 exact match).

## Version 5.0.0 Engineering Edition (`siliconclosure-v5`) — 2026-12-21

### Added
- **Engineering-Grade Real DEF/LEF Vector Layout Viewer** (`SiliconClosure/visualization/def_parser.py`, `SiliconClosure/desktop/layout_viewer.py`): renders actual `DIEAREA`, `ROW` placement rows & exact `core_bbox`, categorized standard cells (`std`/`ff`/`buf`/`inv`/`macro`/`tap_fill`), IO `PINS`, `SPECIALNETS` (`VDD`/`VSS` power grid), real routed Manhattan wires (`li1`, `met1`–`met5` layer visibility toggles), vias, OpenROAD DRT DRC violation markers, net highlighting, critical-path cross-probing, instance search, ruler, auto-fit on open/resize, and `Vector DEF/CSV` ↔ `GDSII Image` switch with live KLayout rendering (`Render GDS`).
- **Dedicated Optimization Workspace** (`SiliconClosure/optimization/workspace_runner.py`, `SiliconClosure/desktop/main_window.py`): Start / Pause / Resume / Cancel controls, objective selector (`balanced_ppa`, `timing`, `area`, `power`), iteration budget, max die-area growth cap, fixed-footprint mode, Bayesian RBF-EI search executing real Docker/ORFS candidates, live Pareto scatter plot, strict rejection of violating candidates, and JSON export.
- **Persistent Validated Settings Manager** (`SiliconClosure/settings/manager.py`, `SettingsDialog` in `SiliconClosure/desktop/dialogs.py`): 20+ persistent validated settings in `settings.json` with laptop-friendly defaults (`cpu_threads=2`, `memory_limit_gb=2.0`, `sequential_jobs=True`), backend parameter forwarding, recent projects list, and Restore Defaults.
- **Integrated Open-Source Verification Runner** (`SiliconClosure/verification/runner.py`): real checks with strict `PASS`, `FAIL`, `NOT RUN`, `UNAVAILABLE`, and `UNSUPPORTED` statuses (Yosys structural check, setup/hold timing, unconstrained endpoints, electrical DRV, OpenROAD DRT DRC, antenna check, KLayout GDSII integrity, Yosys RTL↔Synth check attempt, plus honest reporting of missing `iverilog`, `magic`, `netgen`, and commercial foundry signoff).
- **Embedded Matplotlib Engineering Charts** (`MplChartWidget`): Setup Slack Histogram, CUGR Metal Layer Usage (%) horizontal bar chart, and live Optimization Pareto frontier.
- **Artifacts Browser & Full 15-Item Tools Menu**: browse/open real GDSII, DEF, ODB, LEF, SDC, SPEF, netlists, reports, and logs directly from `Tools` menu or project explorer; `--open-project <name>` CLI launch flag.
- **Clean-Room Educational RTL Benchmarks**: added `rtl/samples/router_1x3.{v,sdc}` and `rtl/samples/spi_controller.{v,sdc}`.
- **v5.0 Engineering Test Suite**: added `SiliconClosure/tests/test_v5_engineering.py` (settings validation, OpenROAD `26Q4` timing path parsing, DEF wire/via/PDN/DRC parsing, honest verification statuses, optimization encoding/penalties, and deliberate bad-design/constraint rejection).

### Fixed
- **OpenROAD `26Q4` Timing Path Parsing** (`SiliconClosure/timing/path_browser.py`, `scripts/eco/classifier.py`): fixed parsing of modern `[Fanout] [Cap] Slew Delay Time (^|v) pin (cell)` column order, launch clock latency, clock uncertainty, backslash-escaped cell coordinate lookups, and separator toggling — eliminating bogus `stages=0` / `cell_delay=0` / `net_delay=0` / empty step breakdowns.
- **DEF `+ ROUTED` Regex Bug** (`SiliconClosure/visualization/def_parser.py`): fixed `\b` before `\+` (which dropped the first `+ ROUTED` segment of nets and `SPECIALNETS` after newlines), recovering 56 additional real routed segments on `up_counter8` (253 → 309 total: 70 PDN + 239 signal/clock wires, 342 vias).
- **OpenROAD DRT DRC Parser** (`SiliconClosure/visualization/def_parser.py`): handled optional `=` in `bbox = ( x, y ) - ( x, y ) on Layer <L>`.
- **GUI Table & Tab Polish** (`SiliconClosure/desktop/main_window.py`): escaped literal `&&` in tab titles, switched `tbl_steps`/`tbl_cong`/`tbl_opt` to `ResizeToContents` to stop header clipping, auto-selected critical path row `0` on open, and fixed `LayoutViewerWidget` auto-fit on initial `showEvent`/`resizeEvent`.
- **Stage-Specific Validation** (inherited from `v4.0-checkpoint` `dfb6066`): `schemas/stage_metrics.schema.json` + `SiliconClosure/timing/stage_validation.py` supporting `synth`, `floorplan`, `place`, `cts`, `grt`, `route`, and strict `finish` stages with `N/A` display for unavailable metrics.

## Version 4.0.0 Professional (`siliconclosure-v4`) — 2026-12-20

### Added
- Native **PySide6 (Qt 6)** desktop workstation (`SiliconClosure/desktop/`) with 16 top-level menus, dockable panels, Dark/Light themes, responsive `QThread` workers, 10-step New Project Wizard (Beginner & Advanced modes), and console dock.
- Genuine **interactive DEF / OpenDB `cell_coords.csv` Layout Viewer** (`QGraphicsView`) with zoom, pan, fit, layer toggles, search, micron coordinate readout, distance ruler, and timing-path cross-probing.
- **SQLite ProjectStore** (`SiliconClosure/database/store.py`) with isolated project/run directories, SHA-256 input/config hashing, duplicate, archive (`.zip`), and restore.
- **Automatic local RuntimeManager** (`SiliconClosure/runtime/manager.py`) detecting Native → WSL2 → Docker (`siliconclosure-studio:1.1.0`), hardware RAM/CPU/disk profiling, and cancellation.
- **Real end-to-end flow orchestrator** (`SiliconClosure/application/flow_runner.py`) with fixed-floorplan (`DIE_AREA`/`CORE_AREA`) support.
- **Multi-format report exporter** (`SiliconClosure/reporting/exporter.py`) producing standalone offline HTML, PDF, CSV, JSON, TXT, and `.xlsx`.
- **Unified multi-status feasibility engine** (`SiliconClosure/timing/feasibility.py`), detailed OpenSTA path browser & MCMM scenario matrix (`SiliconClosure/timing/path_browser.py`).
- **Hybrid AI optimization engine** (`SiliconClosure/optimization/engine.py`) with pure-NumPy RBF GP surrogate, Expected Improvement, constrained Pareto selection, and `ModelPerformanceMonitor` auto-disable.
- **Commercial EDA correlation importer** (`SiliconClosure/verification/checker.py`).
- **Windows Setup Installer** (`02_Windows_Installer/SiliconClosure-Studio-4.0-Setup.exe`) & portable package (`03_Portable_Application/SiliconClosure-Studio-4.0-Portable.zip`) with SHA-256 checksums.
- Complete **Engineering Audit** (`PROJECT_AUDIT.md`), **Implementation Progress Tracker** (`IMPLEMENTATION_PROGRESS.md`), and comprehensive `pytest` suite (`SiliconClosure/tests/test_siliconclosure_v4.py`).

### Fixed
- **CLI Stubs:** Replaced `ptc run`, `ptc optimize`, and `ptc eco` placeholders with real `RuntimeManager` execution.
- **Timing Feasibility:** Fixed `compare_runs.py` and `pareto.py` so negative setup slack can no longer pass `feasible=True` or enter the Pareto front; tightened default max die-area growth policy from `5%` to `2%`.
- **FIR Pipeline Alignment:** Fixed `rtl/samples/pipelined_fir4.v` (4-cycle valid alignment, valid-gated tap shift register, registered coefficient capture) and added self-checking `rtl/samples/pipelined_fir4_tb.v`.
- **Parser & Tcl Hardening:** Deduplicated instance stage counts across pins/PDKs; removed silent `catch {}` blocks from `post_route_sta.tcl` and `render_layout.tcl`; added `EXTRACTION_MODE`, `UNCONSTRAINED_ENDPOINTS`, `REPORT_ERRORS`, and `cell_coords.csv` export; hardened `ai_optimizer.py` and `run_benchmark_experiment.py` subprocess exit code checks.
- **GUI Shutdown:** Added `closeEvent` thread cleanup in `SiliconClosureMainWindow`.

## Version 3.0.0 (`autonomy-v3`) — Prior
- Added `ptc` CLI gates, `claim_audit.py`, `ablation_report.py`, `benchmark_stats.py`, and CI Python 3.10–3.12 matrix.

## Version 2.0.0 (`autonomy-v2`) — Prior
- Added JSON schemas, provenance tracking, Layer A/B/C verification scripts, and v2 launcher.
