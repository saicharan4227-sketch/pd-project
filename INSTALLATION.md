# Installation Guide (`INSTALLATION.md`)

**SiliconClosure Studio v5.0 Engineering Edition**

## Option 1 — Windows Installer (Recommended)

1. Download or locate `02_Windows_Installer/SiliconClosure-Studio-5.0-Setup.exe`.
2. Verify integrity using `02_Windows_Installer/SHA256SUMS.txt` (`Get-FileHash SiliconClosure-Studio-5.0-Setup.exe -Algorithm SHA256`).
3. Double-click `SiliconClosure-Studio-5.0-Setup.exe` (note: executable is **not code-signed**, so Windows SmartScreen may ask for confirmation).
4. Choose your install directory (default: `%LOCALAPPDATA%\Programs\SiliconClosure Studio 5.0` — no administrator privileges required).
5. Leave Desktop / Start Menu shortcuts checked and click **Install SiliconClosure Studio 5.0**.
6. Launch from the Desktop shortcut (or run `SiliconClosure-Studio-5.0.exe --open-project up_counter8`). All user projects are stored separately in `%USERPROFILE%\SiliconClosureProjects` and preserved across upgrades and uninstalls.

## Option 2 — Portable Application

Extract `03_Portable_Application/SiliconClosure-Studio-5.0-Portable.zip` anywhere and launch `SiliconClosure-Studio-5.0.exe`.

## EDA Runtime Setup (Optional for Live Runs)

SiliconClosure Studio opens immediately in **Offline Mode** (project browser, historical reference inspection, DEF/CSV layout viewer, STA path browser, report exporter, commercial correlation importer) even if no EDA runtime is installed.

To run **live RTL-to-GDSII flows** locally, the Runtime Manager auto-detects backends in priority order:
1. Native `openroad` and `yosys` binaries on `PATH`.
2. WSL2 Linux distro with `openroad` and `yosys` installed (`wsl --install`).
3. **Docker Desktop** with `siliconclosure-studio:1.1.0` (verified on this workstation with `openroad 26Q4-3723-ge545fa7c8a`, `Yosys 0.68+post`, `klayout` Python module, and `kepler-formal`).

Minimum recommended disk space: **>= 5 GB free** for active runs (plus ~7.5 GB if storing the Docker ORFS image).
Recommended Docker VM RAM: **2 GB** for Level 1–2 designs (`up_counter8`, `pipelined_alu8`, `pipelined_fir4`, `router_1x3`, `spi_controller`), **6–8+ GB** for larger RISC-V cores.
Default compute setting in `SettingsDialog`: **2 CPU threads, sequential heavy jobs** (tuned for 8 GB RAM laptops).

## Safe Uninstall

Run `Uninstall-SiliconClosure-5.0.bat` in the install folder to remove shortcuts. Your projects in `%USERPROFILE%\SiliconClosureProjects` remain untouched.
