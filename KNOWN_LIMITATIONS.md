# Known Limitations (`KNOWN_LIMITATIONS.md`)

**SiliconClosure Studio v5.0 Engineering Edition**

1. **Not Commercial Foundry Signoff:** Uses open-source PDKs (`sky130hd`, `sky130hs`, `nangate45`, `asap7`, `gf180`, `ihp-sg13g2`). `sky130hd` is a 130 nm planar open-source PDK; `asap7` is a predictive educational PDK. Not qualified for tape-out or manufacturing signoff.
2. **Pre-Silicon Power Estimates Only:** Power numbers come from OpenSTA Liberty switching/internal/leakage models (vectorless default activity unless the user supplies VCD/SAIF). Never measured silicon power.
3. **Host Hardware Constraint:** Current test workstation is an **ASUS VivoBook (Intel Core i3-1215U, 7.69 GB total RAM, ~1.92 GB allocated to Docker Desktop VM)**. Level 1–2 designs (`up_counter8`, `pipelined_alu8`, `pipelined_fir4`, `router_1x3`, `spi_controller`) target sequential execution with `2` CPU threads by default; large SoC designs (Ibex, CVA6, BlackParrot, macro-heavy subsystems) exceed safe local Docker memory unless Docker VM RAM is increased to ≥ 6–16 GB.
4. **Tools Not Bundled in Local Runtime (`siliconclosure-studio:1.1.0`):**
   - Standalone `sta` binary (OpenSTA is embedded inside `openroad`).
   - Icarus Verilog (`iverilog` / `vvp`), Verilator & GTKWave (Verilog testbenches are included, but native execution reports `UNAVAILABLE` until installed locally).
   - Magic & Netgen LVS (reported honestly as `UNAVAILABLE`).
   - Yosys gate-level RTL↔Synth SAT equivalence on `sky130hd` requires behavioral Verilog cell models (reported as `UNAVAILABLE` when absent; skipped >500 cells for 8 GB RAM safety).
   - Commercial EDA tools (Innovus, Tempus, ICC2, Fusion Compiler, PrimeTime, Calibre) — optional report importer only (`UNSUPPORTED` for direct execution).
5. **WSL2 Runtime Not Installed:** `wsl --status` confirms WSL2 is not installed on the current host; local execution automatically selects the live Docker Desktop backend (`siliconclosure-studio:1.1.0`).
6. **Installer Environment & Code Signing:**
   - `SiliconClosure-Studio-5.0-Setup.exe` is built using Windows' built-in .NET Framework `csc.exe` self-extracting wizard because Inno Setup (`iscc`) and NSIS (`makensis`) were not installed on the host.
   - Installer and executable are **NOT code-signed** (Windows SmartScreen may display an "Unknown publisher" warning).
   - Tested on the current **Windows** host only; clean Windows 10 and Windows 11 VM install tests were **not available** in this session.
7. **Historical `simd_mac_engine` Confound:** The historical `iter04_gaussian` closure grew die area by `+49.31%` over baseline while changing multiple parameters simultaneously. Controlled multi-seed fixed-footprint runs require additional compute budget (see `PROJECT_AUDIT.md` #21).
8. **Advanced STA Modes:** OCV / AOCV / POCV, crosstalk/SI/noise analysis, and static IR/EM compliance require qualified characterization libraries/power limits not supplied in default open-source single-corner runs.
9. **Layout Viewer Performance Cap:** For 8 GB RAM responsiveness, the vector DEF viewer caps displayed wire segments at `80,000` by default (showing a warning if reached). Full hierarchical mask rendering uses KLayout Python (`Render GDS`).
