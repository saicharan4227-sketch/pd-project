# Resume Bullet Points (Truth-Checked Against Verified Artifacts)

Every claim below matches `docs/RESULTS.md`, `verified_outputs/stage1_alu8/metrics.json`, `verified_outputs/stage2_simd_mac/baseline_metrics.json`, and `verified_outputs/stage2_simd_mac/best_metrics.json`.
Power values are **vectorless OpenSTA pre-silicon estimates** (Liberty `tt_025C_1v80`), not measured silicon power.

---

### Physical Design / Timing Closure / EDA Automation (SKY130)
- **Built a reproducible, cloud-executed RTL-to-GDSII timing closure and PPA framework** (`Yosys`, `OpenROAD 26Q4`, `OpenSTA`, `CUGR`, `TritonRoute`, `KLayout`, `sky130hd`, GitHub Actions) verified on `pipelined_alu8` (`719` logic cells, `41` FFs, `1.38 MB` GDSII) and a 4-lane 16-bit signed `simd_mac_engine` (`11,675` logic cells, `727` FFs, `12.86 MB` GDSII).
- **Closed setup timing on `simd_mac_engine` at a `6.5 ns` target** from `WNS = -0.4422 ns` / `TNS = -2.3414 ns` (`144.05 MHz`) to `WNS = +0.0730 ns` / `TNS = 0.0000 ns` (`155.59 MHz`) with `0` DRC, `0` DRV, `0` CUGR overflow, and `0` hold violations — **explicitly documenting the trade-off** (`die area +49.3%` from `CORE_UTILIZATION (input)` `50% → 34%`, `final utilization (post-route)` `58.03% → 38.51%`, est. total power `21.525 → 22.005 mW`, and noting hardcoded seed `iter03_doe_seed` already closed at `+0.0622 ns`).
- **Engineered claim-integrity and ECO automation guards** in Python/Tcl (`JSON Schema` validation, provenance tracking, `compare_runs.py` fairness/noise/confound checker, `claim_audit.py` CI gate, 6-strategy optimizer interface with hard feasibility-first ranking, and a rule-based post-CTS ECO planner with automatic rollback on regression/illegal placement/area overrun/equivalence failure).
