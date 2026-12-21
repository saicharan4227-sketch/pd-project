# Timing Closure Engine (`TIMING_CLOSURE_ENGINE.md`)

**SiliconClosure Studio v4.0 Professional**

## Multi-Status Acceptance Architecture

Implemented in `SiliconClosure/timing/feasibility.py`, every evaluated run reports **seven separate engineering statuses**:

| Status Flag | Condition |
| :--- | :--- |
| `execution_completed` | Non-null `wns_setup_ns`, `wns_hold_ns`, and `drt_violations` parsed from real tool outputs. |
| `timing_improved` | Setup WNS improved over baseline by more than the `5 ps` noise threshold (`WNS_NOISE_THRESHOLD_NS = 0.005`). |
| `physically_feasible` | `drt_violations == 0`, `final_antenna_violations == 0` (when reported), `wns_hold_ns >= 0`, placement legal, no newly introduced setup/hold violations, and fixed-footprint / power budget respected. |
| `timing_closed` | `physically_feasible` AND `wns_setup_ns >= 0` AND `tns_setup_ns == 0` AND `tns_hold_ns == 0` AND `0` setup/hold violating endpoints. |
| `verification_completed` | `execution_completed` plus all enabled mandatory verification flags (`require_spef`, `require_lvs`, `require_equivalence`, `require_zero_unconstrained`). |
| `all_configured_checks_passed` | `timing_closed` AND `verification_completed` AND zero policy warnings (e.g., die-area growth `<= 2.0%` default). |
| `signoff_qualification_unavailable` | Always `True` for open-source pre-silicon flows (honesty gate — never claims foundry signoff). |

## ECO Loop & Immutable Checkpoint Rollback

Implemented in `scripts/eco/planner.py` and `flows/tcl/eco_extract_and_apply.tcl`:
1. Snapshot the input `.odb` checkpoint immutably (never mutate baseline).
2. Read Liberty, ODB, SDC, and SPEF (explicitly logs `POST_ROUTE_SPEF` vs `PRE_ROUTE_ESTIMATED` warning if SPEF is absent).
3. Run root-cause classification (`high_fanout`, `wire_dominated`, `weak_driver`, `deep_logic`, `clock_skew`) with unique-instance pin deduplication and the `>80%` identical-label discrimination guard (`check_discrimination`).
4. Apply candidate `repair_timing` / buffering / sizing / pin-swap / hold-buffer options.
5. Legalize (`detailed_placement`) and verify (`check_placement -verbose`).
6. Check area growth against the default `2.0%` cap (configurable).
7. Roll back immediately on: equivalence failure, illegal placement, area-budget breach, setup regression, hold regression, newly introduced setup/hold violation, or tool execution error.

## Detailed Timing Path Browser & MCMM Matrix

- `SiliconClosure/timing/path_browser.py` parses `report_checks -format full_clock_expanded -fields {slew cap input_pin fanout}` into per-step pin/cell/fanout/slew/incremental/cumulative tables and joins real OpenDB physical `(x_um, y_um)` coordinates from `cell_coords.csv` for Layout Viewer cross-probing.
- `evaluate_mcmm_matrix` evaluates only real configured scenarios. Missing, pending, or failed mandatory scenarios immediately block `mcmm_closed`.
