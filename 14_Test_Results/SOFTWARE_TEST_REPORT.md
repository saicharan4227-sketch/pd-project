# Software Test Report (`SOFTWARE_TEST_REPORT.md`)

**SiliconClosure Studio v4.0 Professional**
**Test Date:** 2026-12-20 | **Platform:** Windows 10 (Python `3.11.9`, `.venv`)

## Automated Test Suites

| Suite | Command | Result | Key Coverage |
| :--- | :--- | :---: | :--- |
| Legacy Unit & Gate Tests | `python -m unittest discover -s tests -v` | **15/15 PASS** (`0.439s`) | Optimizer strategies, feasibility ranking, ECO rollback, injected-fault classifier, claim-gate die-area confound, JSON schemas, `claim_audit.py`, `ablation_report.py`, `benchmark_stats.py`, `ptc autoclose` exit codes |
| SiliconClosure v4.0 Pytest Suite | `pytest SiliconClosure/tests/test_siliconclosure_v4.py -v` | **9/9 PASS** (`1.69s`) | Cycle-accurate FIR verification (fixed vs legacy buggy), strict feasibility rejecting negative setup + 2% area policy + fixed footprint, ECO 2% cap & `introduced_hold_violation`, pin deduplication & corrupted JSON handling, missing/empty/unbalanced/Unicode/space-path design import failures, SQLite lifecycle + archive/restore, pure-NumPy GP/EI + `ModelPerformanceMonitor` auto-disable + MCMM matrix, DEF/CSV parser + 6-format report exporter + commercial correlation importer, HW resource estimator |
| CLI Environment & Validation | `ptc doctor` & `ptc validate` | **PASS** | Host HW profiling, live Docker runtime probe, schema validation of all 3 reference JSONs, `claim_audit.py` |
| End-to-End Live EDA Runs | `ptc run` (Docker ORFS) | **3/3 PASS** (`exit_code=0`) | `pipelined_alu8` (`10 ns` & true `6 ns` exact reproductions), corrected `pipelined_fir4` (`8 ns`) |
| Headless PySide6 GUI Smoke Test | `QT_QPA_PLATFORM=offscreen` | **PASS** | 6 central tabs, menus, docks, title `SiliconClosure Studio — 4.0.0 Professional`; fixed `closeEvent` worker cleanup |
| Frozen PyInstaller EXE Smoke Test | `dist/SiliconClosure-Studio-4.0/SiliconClosure-Studio-4.0.exe` | **PASS** | `FROZEN_EXE_ALIVE=True`, stopped cleanly after 5s with no missing DLL/import errors |
| Setup Installer Build | `SiliconClosure/installer/build_release.ps1` | **PASS** | `SiliconClosure-Studio-4.0-Setup.exe` (`68.65 MB`), SHA-256 generated |

## Untested Environments (Explicitly Disclosed)

- Clean Windows 10 VM install test: **Not available** in this session.
- Clean Windows 11 VM install test: **Not available** in this session.
- Native `iverilog`/`vvp` simulation of `pipelined_fir4_tb.v`: **Not installed** locally (`pipelined_fir4` verified mathematically/cycle-accurately in pytest).
- Magic/Netgen LVS and commercial EDA tool execution: **Unavailable** on this workstation.
- Large SoC (Level 3–4) stress testing: **Deferred** (host has `7.69 GB` total RAM, Docker VM `~1.92 GB`).
