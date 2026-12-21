# SiliconClosure Studio v5.0.0 — Engineering Edition Release Notes

**Release Date:** 2026-12-21
**Branch:** `siliconclosure-v5` (branched from `v4.0-checkpoint` / `dfb6066`)

## Highlights (v4.0 → v5.0 Feature Comparison)

| Area | v4.0 Professional | v5.0 Engineering Edition |
| :--- | :--- | :--- |
| **Layout Viewer** | Die/Core/Cells rectangles from `cell_coords.csv` | Real `DIEAREA`, `ROW`, categorized cells (`std`/`ff`/`buf`/`inv`/`macro`), IO pins, `VDD`/`VSS` PDN grid, routed `li1`/`met1`–`met5` wires, vias, DRC markers, layer toggles, net highlight, cross-probe, auto-fit, KLayout `Render GDS` |
| **Timing & Paths** | OpenROAD `26Q4` format mismatch (`stages=0`, `cell_dly=0`, empty steps) | Full `26Q4` + classic OpenSTA parsing, auto-selected path steps, launch clock latency, uncertainty, coordinate cross-probe, embedded Slack Histogram |
| **Congestion & Routing** | Text/table only | Real CUGR table + embedded horizontal metal-layer usage bar chart + DRC markers |
| **Optimization** | Menu redirected to PPA tab | Dedicated **Optimization Workspace** (Start/Pause/Resume/Cancel, real ORFS runs, Bayesian RBF-EI search, fixed-footprint cap, live Pareto scatter, JSON export) |
| **Verification** | Commercial report importer only | Integrated open-source verification runner (`PASS`/`FAIL`/`NOT RUN`/`UNAVAILABLE`/`UNSUPPORTED`) + KLayout GDSII integrity + commercial importer |
| **Tools Menu** | Re-Probe only | All 15 items genuinely wired |
| **Settings** | Theme toggle only | Persistent validated `settings.json` (20+ settings, 2 CPU threads / 2 GB RAM defaults, Restore Defaults) |
| **Benchmarks & Tests** | `pipelined_alu8`, `pipelined_fir4`, `up_counter8` | Added clean-room `router_1x3`, `spi_controller`, deliberate `0.5 ns` failing timing test, 3-trial fixed-footprint Bayesian opt, and `test_v5_engineering.py` (37/37 automated tests pass) |

## Verified Live Checks (`sky130hd`, OpenROAD `26Q4-3723-ge545fa7c8a`)
- `up_counter8` (`10.0 ns`): `309` real DEF wires (`70` PDN + `239` signal/clock), `342` vias, `WNS_s=+8.1068 ns`, `DRC=0`, KLayout GDSII integrity `PASS`
- `up_counter8` (**deliberate fail** `0.5 ns`): `exit_code=2`, `WNS_s=-0.8105 ns`, `TNS_s=-10.3667 ns`, `16` setup violating endpoints, `timing_closed=False`
- `router_1x3` (`10.0 ns`): `WNS_s=+7.0579 ns`, `Fmax=339.9 MHz`, `DWL=3,834 µm`, `DRC=0`, `timing_closed=True`
- `spi_controller` (`10.0 ns`): `WNS_s=+6.5235 ns`, `Fmax=287.64 MHz`, `DWL=3,653 µm`, `DRC=0`, `timing_closed=True`
- `up_counter8` fixed-footprint 3-trial Bayesian opt: `baseline +6.6899 ns` → `bayesian_rbf_ei +6.7157 ns` (`+0.0258 ns`, identical `359.09 µm²` std-cell / `3,136.0 µm²` die area, `0` DRC)

## Known Limitations
See [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md). Power values are vectorless pre-silicon OpenSTA estimates (not measured silicon power). Not foundry-certified signoff. Installer EXE is not code-signed.
