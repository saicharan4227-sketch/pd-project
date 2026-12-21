# Changelog (`CHANGELOG.md`)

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
