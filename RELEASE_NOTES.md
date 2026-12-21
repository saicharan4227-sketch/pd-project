# Release Notes (`RELEASE_NOTES.md`)

**SiliconClosure Studio — Version 4.0.0 Professional**
**Branch:** `siliconclosure-v4` (branched locally from `origin/autonomy-v3` @ `1553632`)
**Author:** Saicharan | **License:** MIT

## Highlights

- Transitions the project from a web-dashboard + thin C# launcher into a **native installed Windows desktop EDA workstation** built with PySide6, SQLite, PyInstaller, and a self-contained Windows Setup EXE.
- Fixes every major engineering bug identified in the `PROJECT_AUDIT.md` review, including CLI execution stubs, negative-slack feasibility acceptance, the `pipelined_fir4.v` 3-vs-4-cycle pipeline alignment bug, stage-count double counting, silent Tcl `catch {}` blocks, and ignored subprocess exit codes.
- Connects cleanly to the local Docker ORFS runtime (`siliconclosure-studio:1.1.0`, OpenROAD `26Q4-3723-ge545fa7c8a`, Yosys `0.68+post`) while remaining fully usable offline for project review, timing analysis, layout inspection, and report exports.

## Honest Disclosure

- **Not code-signed:** Windows SmartScreen may show an unknown publisher warning.
- **Not commercial signoff:** Pre-silicon open-source PDK flow only; power values are OpenSTA estimates (not measured silicon power).
- **Hardware & test scope:** Verified on Windows 10 (7.69 GB RAM host); clean Win10/Win11 VM installer testing was not available in this session. Magic/Netgen LVS and Icarus Verilog are not bundled in the local Docker image.
