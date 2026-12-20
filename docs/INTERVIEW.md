# 10-Question Defense Sheet (`docs/INTERVIEW.md`)

Use this sheet to defend every engineering decision in `pd-project` (`autonomy-v2`) with honesty and senior-level rigor.

---

### 1. Why did `iter04_gaussian` close timing on `simd_mac_engine` — was it really "AI"?
Be honest first: **die area grew +49.3%** (`181,003 → 270,254 µm²`) because `CORE_UTILIZATION` dropped `50% → 34%`, AND `ABC_AREA=1` restructured the 16×16 multipliers into smaller gates (`8,767 → 11,675` cells, slightly *lower* std-cell area `-0.03%`). Our claim gate (`compare_runs.py`) explicitly flags `+49.3% die area` as a fairness/trade-off warning. To prove AI beat random search, you need matched-budget, ≥5-seed controls (`autonomy_v2_matrix.yml`), which is why we refuse to claim superiority without them.

### 2. Why is your old Random Forest feature-importance plot invalid?
It fit 150 trees on **5 runs and 9 features** (`n=5, p=9`). With fewer samples than features, tree splits memorize noise and cannot distinguish `ABC_AREA` from `CORE_UTILIZATION` statistically. It is kept only as an audited legacy artifact and flagged in `docs/AUDIT.md`.

### 3. Why separate hard feasibility constraints from the scalar objective?
With soft penalties inside a weighted sum, an optimizer can "game" the reward — e.g., winning with `+2.0 ns` slack while having `5` DRC violations or `-0.05 ns` hold slack. In `scripts/optimizer/pareto.py`, infeasible runs (`DRC > 0`, `antenna > 0`, `hold WNS < 0`) are strictly demoted below *every* feasible run and excluded from the Pareto front (verified by unit test).

### 4. Explain the difference between "feasible" and "timing-closed" in your code.
- **Feasible:** `DRC == 0`, `final_antenna_violations == 0` (when reported), and `hold WNS >= 0` (hold violations are frequency-independent and fatal).
- **Closed:** feasible **AND** `setup WNS >= 0`.

### 5. Why use provenance JSON and JSON Schema validation gates?
Without provenance (`git_commit_sha`, `orfs_commit`, `openroad_version`, `platform`, `design`, `clock_period_ns`, `random_seed`, exact config), a number cannot be reproduced or traced. Schema gates enforce "fail loudly": a deliberately corrupted `metrics.json` exits non-zero in CI instead of silently rendering blank bars or fake zeros in the dashboard.

### 6. How does your diagnosis-driven ECO engine (`scripts/eco/`) work?
It parses post-CTS/post-route OpenSTA paths for fanout, slew, cap, wire delay share, logic stages, and clock skew; classifies root causes with documented thresholds; maps causes to **≥3 `repair_timing` option sets** (plus `set_dont_use`/`set_dont_touch` rules); checks placement legality and equivalence; and **automatically rolls back** any ECO that worsens timing, exceeds the area budget, breaks legality, or fails equivalence checking.

### 7. Why is `compare_runs.py`'s `< 5 ps` noise guard important?
Small placement/routing perturbations easily swing slack by 1–4 ps with zero real architectural gain. Treating `|ΔWNS| < 5 ps` as "no change" prevents over-interpreting noise as improvement.

### 8. How does OpenSTA vectorless power differ from real silicon power?
OpenSTA uses static Liberty energy lookup tables with uniform default toggle rates. It omits workload-dependent switching bursts, real glitching, dynamic IR drop, and process corners. Measured power requires silicon lab characterization (or, pre-silicon, VCD/SAIF-annotated dynamic analysis).

### 9. How does this project relate to Synopsys DSO.ai, Cadence Certus, and ORFS-agent?
It borrows **publicly documented ideas** — searching flow recipes across multi-objective trade-offs (DSO.ai), post-CTS timing-driven ECO with parallel CI execution (Certus), and budget-matched GP-EI/AutoTuner benchmarking (ORFS-agent, arXiv:2506.08332) — implemented purely with open-source tools on SKY130. It does **not** claim parity with commercial engines.

### 10. What would you run next if you had unlimited CI compute?
1. Run the full `autonomy_v2_matrix.yml` across `pipelined_alu8`, `simd_mac_engine`, `sample_pipelined_fir4`, `gcd`, and `ibex` × `default`/`random`/`sobol`/`gp_ei`/`tpe`/`successive_halving` × 5 seeds on **both** `sky130hd` and `nangate45`.
2. Add utilization-matched controls to separate `ABC_AREA` vs. utilization headroom cleanly.
3. Wire live `repair_timing` equivalence checking and gate-level VCD power annotation in CI.
4. Add full KLayout/Magic DRC + Netgen LVS + OpenROAD `analyze_power_grid` IR-drop checks.
