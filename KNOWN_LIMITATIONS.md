# Known Limitations (`KNOWN_LIMITATIONS.md`)

**SiliconClosure Studio v6.0 Engineering Edition (Stabilized)**

1. **Not Commercial Foundry Signoff:** Uses open-source PDKs (`sky130hd`, `sky130hs`, `nangate45`, `asap7`, `gf180`, `ihp-sg13g2`). Not qualified for manufacturing tape-out or commercial signoff (`UNSUPPORTED`).
2. **Pre-Silicon Power Estimates Only:** Power numbers are OpenSTA vectorless estimates (unless VCD/SAIF activity is provided), NOT measured silicon power.
3. **Host Hardware Constraint:** Tested on **ASUS VivoBook (Intel Core i3-1215U, 7.69 GB usable RAM, ~1.92 GB Docker VM RAM)**. Large SoC designs (PicoRV32/Ibex/CVA6) exceed safe local Docker memory unless Docker VM RAM is increased to ≥ 6–16 GB.
4. **Magic Physical DRC Version Incompatibility:** Ubuntu 26.04 ships `magic 8.3.105` (2020), which exits `rc=139` loading modern `open_pdks` `sky130A.tech` format 35 (requires Magic `>= 8.3.413`). Honestly reported as `ERROR` — never faked as `PASS`.
5. **Netgen LVS Integration Scope:** Real Tim Edwards VLSI **`Netgen 1.5.291`** is compiled and verified (`PASS` on match / `FAIL` on mismatch). Full layout-extracted chip-level LVS still depends on Magic `>= 8.3.413` SPICE extraction from `6_final.gds`.
6. **GTKWave & Verilator:** Optional host/container tools not bundled; Icarus Verilog (`12.0-3`) generates real `sim.vcd` waveforms that can be opened in external GTKWave or waveform viewers.
7. **GDSII Interactive Viewer Architecture:** Renders high-resolution KLayout PNG raster mapped onto the exact GDSII physical `dbbox` inside a zoomable, pannable `QGraphicsView` (accurate `Fit`, `Reset View`, cursor-centered zoom, and physical µm Ruler). True per-polygon GDSII layer visibility/selection delegates to Vector DEF/CSV mode or native KLayout GUI.
8. **Code Signing & Clean VM Testing:** Installer EXE is compiled with Windows `.NET csc.exe` (not code-signed; clean Windows 10/11 VM test unavailable).
9. **Coverage Metric:** `pytest-cov` line-by-line coverage % was not installed/measured in this environment.
