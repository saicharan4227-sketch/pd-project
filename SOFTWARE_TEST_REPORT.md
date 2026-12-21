# Software Test Report (`SOFTWARE_TEST_REPORT.md`)

**SiliconClosure Studio v5.0.0 Engineering Edition** — 2026-12-21

## Automated Test Results

| Suite | Command | Result | Scope |
| :--- | :--- | :---: | :--- |
| Core Layer A/B/C & v3 Gates | `python -m unittest discover -s tests -v` | **15 / 15 PASS** | Optimizer strategies, feasibility rejection, ECO rollback, classifier precision/recall, schema validation, claim-gate fairness, `claim_audit.py` |
| Studio v4/v5 Engineering Suite | `pytest SiliconClosure/tests/ -v` | **22 / 22 PASS** | `pipelined_fir4` streaming test, strict feasibility, ECO 2% cap, SQLite lifecycle + migration, stage-specific validation, `SettingsManager`, OpenROAD `26Q4` path parser, DEF wire/via/PDN/DRC parser, honest verification statuses, optimization encoding/penalties, bad-input rejection, real `up_counter8` DEF |
| Repository Claim Audit | `python -m ptc.cli validate` | **PASS** | Verifies provenance, schema compliance, and prohibited claims across repo |

## Live Integration & GUI Tests

| Test | Environment | Result | Evidence |
| :--- | :--- | :---: | :--- |
| `up_counter8` Integrated Verification | Docker `siliconclosure-studio:1.1.0` | **8 PASS / 4 UNAVAILABLE / 1 UNSUPPORTED** | [`verified_outputs/v5_validation/up_counter8_verify.json`](verified_outputs/v5_validation/up_counter8_verify.json) |
| Deliberate Failing Constraint (`up_counter8 @ 0.5 ns`) | Docker ORFS | **Detected loudly (`exit_code=2`, `timing_closed=False`, `WNS_s=-0.8105 ns`, `16` violators)** | [`verified_outputs/v5_validation/up_counter8_fail_0p5ns_summary.json`](verified_outputs/v5_validation/up_counter8_fail_0p5ns_summary.json) |
| `router_1x3` End-to-End RTL-to-GDSII | Docker ORFS | **PASS (`exit_code=0`, `DRC=0`, `WNS_s=+7.0579 ns`)** | [`verified_outputs/v5_validation/router_1x3_summary.json`](verified_outputs/v5_validation/router_1x3_summary.json) |
| `spi_controller` End-to-End RTL-to-GDSII | Docker ORFS | **PASS (`exit_code=0`, `DRC=0`, `WNS_s=+6.5235 ns`)** | [`verified_outputs/v5_validation/spi_controller_summary.json`](verified_outputs/v5_validation/spi_controller_summary.json) |
| Real 3-Trial Fixed-Footprint Optimization (`up_counter8`) | Docker ORFS | **PASS (`improved_over_baseline=True`, `+0.0258 ns`, `0` DRC)** | [`verified_outputs/v5_validation/up_counter8_opt_3trial.json`](verified_outputs/v5_validation/up_counter8_opt_3trial.json) |
| GUI Headless + Real-Display Smoke (`--open-project up_counter8`) | PySide6 6.12.1 on Windows | **PASS (7 tabs, real routed wires, auto-populated path steps & charts)** | [`docs/screenshots/v5_layout_viewer.png`](docs/screenshots/v5_layout_viewer.png) |

## Untested / Unavailable Environments
- Clean Windows 10 / Windows 11 virtual machine installer testing was **not available** in this session.
- `iverilog`, `verilator`, `gtkwave`, `magic`, and `netgen` were **not installed** locally and are reported as `UNAVAILABLE` (not falsely marked passed).
