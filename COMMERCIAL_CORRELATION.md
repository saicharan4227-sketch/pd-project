# Commercial EDA Correlation Framework (`COMMERCIAL_CORRELATION.md`)

**SiliconClosure Studio v4.0 Professional**

## Supported Report Imports

`SiliconClosure/verification/checker.py` (`import_commercial_report`, `correlate_with_commercial`) enables users with properly licensed commercial EDA tools to import genuine summary reports from:

- Cadence Innovus
- Cadence Tempus
- Synopsys ICC2
- Synopsys Fusion Compiler
- Synopsys PrimeTime
- Siemens Calibre

Accepted inputs: structured `.json` or plain-text `.rpt` / `.txt` summaries. Unparsed fields remain explicitly `None` (never defaulted to zero or fabricated).

## Computed Correlation Metrics

- Setup WNS / TNS (ns) — absolute & relative difference
- Hold WNS / TNS (ns) — absolute & relative difference
- Std-cell area (µm²) — absolute & relative difference
- Total power (W) — absolute & relative difference (note activity model consistency!)
- Detailed wirelength (µm) — absolute & relative difference
- DRC violations — exact count difference

## Current Correlation Status

**NOT PERFORMED — Commercial EDA licenses unavailable on this workstation.**

SiliconClosure Studio v4.0 does NOT fabricate commercial reference numbers and does NOT claim commercial signoff parity or silicon accuracy without validated correlation against qualified reference tools using identical libraries, RC models, and constraints.
