# Honest Limitations & Unverified Items (`docs/LIMITATIONS.md`)

1. **Process node scope:** `sky130hd` is a **130 nm planar** open-source PDK. Results do not represent FinFET/GAA effects (multi-patterning, extreme BEOL resistance, temperature inversion, POCV/SOCV). The word "Advanced" has been removed from the project title.
2. **Power estimation accuracy:** Every power value is a **vectorless OpenSTA estimate** using Liberty `tt_025C_1v80` tables and default activity — not VCD/SAIF-annotated and not measured silicon power.
3. **Single-corner timing:** Post-route STA currently checks only the typical corner (`tt_025C_1v80`), not full MCMM (`SS/TT/FF`, cold/hot).
4. **Die-area confound in Run #2:** On `simd_mac_engine`, `iter04_gaussian` closed timing (`-0.4422 → +0.0730 ns`), **but die area grew +49.3%** (`181,003 → 270,254 µm²`, utilization `58.03% → 38.51%`). Without matched-utilization or multi-seed random controls, we do not claim Bayesian search outperformed random search or utilization relaxation.
5. **Statistical significance of legacy feature importance:** The legacy `06_feature_importance.png` chart was fit on only 5 observations across 9 features (`n=5, p=9`) and must not be cited as causal evidence.
6. **Multi-seed benchmark matrix pending execution:** `.github/workflows/autonomy_v2_matrix.yml` (`default`/`random`/`gp_ei` × 5 seeds) is implemented and committed on `autonomy-v2`, but full multi-seed medians/spreads are not populated until those CI matrix runs finish and are archived.
7. **Stage-count double-counting caveat in regex parser:** `extract_paths_from_opensta` counts `(sky130_...)` cell annotations per line, which can include both input and output pins of a cell (inflating raw stage counts relative to unique gate count).
8. **No commercial-tool parity claim:** This project applies public ideas (flow-knob search, post-CTS timing-driven ECO, rollback checks) using open-source tools on SKY130. It does not claim parity with Synopsys DSO.ai/Fusion Compiler or Cadence Certus/Innovus/Tempus.
9. **Not tape-out / signoff clean:** Full foundry signoff (KLayout/Magic full-deck DRC, Netgen LVS, PDN static/dynamic IR drop, EM, crosstalk SI, formality/LEC) is outside the current CI scope.
10. **Items not verified locally in this working copy:**
    - `verified_outputs/stage2_simd_mac/baseline_5_2_route.log` (baseline DRC=0 recorded in `optimization_summary.json` / CI log, raw DRT log absent locally).
    - `custom_runs/sample_pipelined_fir4/outputs/` (exists on GitHub `main` commit `3e90d6d`, not mirrored in local folder).
    - Live GitHub Pages deployment URL (`deploy_pages.yml` requires enabling Pages → GitHub Actions in repository settings once merged).
    - Live `repair_timing` equivalence check option on the exact `openroad/orfs:latest` image (must be verified inside CI before relying on it in production ECO runs).
    - Whether `gcd` and `ibex` exist under `designs/sky130hd/` in the pinned `openroad/orfs:latest` digest (matrix workflow detects and marks `unavailable_in_orfs` loudly if absent).
