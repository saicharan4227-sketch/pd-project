# Known Limitations (`KNOWN_LIMITATIONS.md`)

**SiliconClosure Studio v4.0 Professional**

1. **Not Commercial Foundry Signoff:** Uses open-source PDKs (`sky130hd`, `sky130hs`, `nangate45`, `asap7`, `gf180`, `ihp-sg13g2`). `sky130hd` is a 130 nm planar open-source PDK; `asap7` is a predictive educational PDK. Not qualified for tape-out or manufacturing signoff.
2. **Pre-Silicon Power Estimates Only:** Power numbers come from OpenSTA Liberty switching/internal/leakage models (vectorless default activity unless the user supplies VCD/SAIF). Never measured silicon power.
3. **Host Hardware Constraint:** Current test workstation has **7.69 GB total RAM** (`~1.92 GB` allocated to Docker Desktop VM). Level 1–2 designs (`pipelined_alu8`, `pipelined_fir4`, `gcd`, `spi`) execute cleanly; large SoC designs (Ibex, CVA6, BlackParrot, macro-heavy subsystems) exceed safe local Docker memory unless Docker VM RAM is increased to ≥ 6–16 GB.
4. **Tools Not Bundled in Local Runtime (`siliconclosure-studio:1.1.0`):**
   - Standalone `sta` binary (OpenSTA is embedded inside `openroad`).
   - Icarus Verilog (`iverilog` / `vvp`) & Verilator (Verilog testbenches are included and `pipelined_fir4` was verified with a cycle-accurate Python model + legacy mismatch check, but native `iverilog` execution requires installing it or running in CI).
   - Magic & Netgen LVS (LVS reports explicitly show `UNAVAILABLE`).
   - Commercial EDA tools (Innovus, Tempus, ICC2, Fusion Compiler, PrimeTime, Calibre) — optional report importer only.
5. **WSL2 Runtime Not Installed:** `wsl --status` confirms WSL2 is not installed on the current host; local execution automatically selects the live Docker Desktop backend (`siliconclosure-studio:1.1.0`).
6. **Installer Environment & Code Signing:**
   - `SiliconClosure-Studio-4.0-Setup.exe` is built using Windows' built-in .NET Framework `csc.exe` self-extracting wizard because Inno Setup (`iscc`) and NSIS (`makensis`) were not installed on the host.
   - Installer and executable are **NOT code-signed** (Windows SmartScreen may display an "Unknown publisher" warning).
   - Tested on the current **Windows 10** host only; clean Windows 10 and Windows 11 VM install tests were **not available** in this session.
7. **Historical `simd_mac_engine` Confound:** The historical `iter04_gaussian` closure grew die area by `+49.31%` over baseline while changing multiple parameters simultaneously. Controlled multi-seed fixed-footprint runs require additional compute budget (see `PROJECT_AUDIT.md` #21).
8. **Advanced STA Modes:** OCV / AOCV / POCV, crosstalk/SI/noise analysis, and static IR/EM compliance require qualified characterization libraries/power limits not supplied in default open-source single-corner runs.
9. **Local vs Remote GitHub Branches:** All v4.0 changes reside on local branch `siliconclosure-v4` branched from `origin/autonomy-v3` (`1553632`); `main` and remote PRs were not overwritten or force-pushed.
10. **Layout Viewer Scope:** The native PySide6 interactive layout viewer renders real Die, Core, Std Cells, Flip-Flops, Macros, ruler measurements, and cross-probed timing paths from `cell_coords.csv` / `.def` files (plus KLayout/OpenROAD raster snapshots). Full routed metal polygon/via streaming GDS rendering is delegated to KLayout Python / OpenROAD GUI snapshots.
