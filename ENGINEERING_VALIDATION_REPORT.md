# SiliconClosure Studio 6.0 — Engineering Validation Report (`ENGINEERING_VALIDATION_REPORT.md`)

**Date:** 2026-12-21  
**PDK:** SkyWater `sky130hd` (`tt_025C_1v80.lib` — 130 nm open-source planar PDK, pre-silicon study, NOT foundry-certified signoff)

## Independent Raw-Report Traceability Matrix (`up_counter8`, `full_20261221_100216_99d0`)

| Metric | GUI / JSON Value | Raw Report Value | Source Artifact | Abs Delta | Unit | Status |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: |
| Setup WNS | `8.106761713602642` | `8.106761713602642` | `sta_summary.rpt` | `0.0` | `ns` | **PASS** |
| Hold WNS | `0.3691462795481703` | `0.3691462795481703` | `sta_summary.rpt` | `0.0` | `ns` | **PASS** |
| Setup TNS | `0.0` | `0.0` | `sta_summary.rpt` | `0.0` | `ns` | **PASS** |
| Die Area | `3136.0` | `3136.0` | `sta_summary.rpt` | `0.0` | `µm²` | **PASS** |
| Std-Cell Area | `359.09` | `359.09` | `sta_summary.rpt` | `0.0` | `µm²` | **PASS** |
| Est. Total Power* | `5.994608e-05` | `5.994608e-05` | `power.rpt` | `0.0` | `W` | **PASS** |
| Global WL (CUGR) | `993.0` | `993.0` | `5_1_grt.log` | `0.0` | `µm` | **PASS** |

*\*Pre-silicon OpenSTA vectorless estimate (default activity), NOT measured silicon power.*

## Verified Live `sky130hd` RTL-to-GDSII Designs
| Design | Clock (ns) | Setup WNS (ns) | Hold WNS (ns) | Est. Fmax* (MHz) | Std-Cell Area (µm²) | DWL (µm) | DRT DRC | Closed |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `up_counter8` | `10.0` | `+8.1068` | `+0.3691` | `528.2` | `359.09` | `659.0` | `0` | **YES** |
| `up_counter8` (deliberate fail) | `0.5` | `-0.8105` | `+0.0511` | `763.08` | — | — | — | **NO** (`exit 2`) |
| `pipelined_alu8` | `10.0` | `+3.7900` | `+0.2515` | `161.03` | `6,217.21` | `20,226` | `0` | **YES** |
| `pipelined_alu8` | `6.0` | `+0.3031` | `+0.2519` | `175.53` | `6,378.62` | `21,853` | `0` | **YES** |
| `pipelined_fir4` (fixed) | `8.0` | `+2.1442` | `+0.2477` | `170.77` | `32,467.39` | `66,870` | `0` | **YES** |
| `router_1x3` (clean-room) | `10.0` | `+7.0579` | `+0.4056` | `339.9` | `1,973.14` | `3,834` | `0` | **YES** |
| `spi_controller` (clean-room) | `10.0` | `+6.5235` | `+0.3918` | `287.64` | `1,936.86` | `3,653` | `0` | **YES** |

*Synchronous FIFO & larger RISC-V cores (PicoRV32/Ibex) are not claimed completed locally due to `1.92 GB` Docker VM RAM limit.*
