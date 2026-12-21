# AI & Optimization Framework (`AI_OPTIMIZATION.md`)

**SiliconClosure Studio v4.0 Professional**

## Hybrid Optimization Architecture

Implemented across `SiliconClosure/optimization/engine.py`, `scripts/optimizer/`, and `scripts/ai_optimizer.py`:

- **Deterministic baseline & rule-based controls:** fixed baseline, uniform random search, quasi-random Sobol/Halton sequences, and DOE seed configs.
- **Surrogate-assisted search:** pure-NumPy RBF Gaussian Process surrogate + Expected Improvement (`rbf_surrogate_predict`, `expected_improvement`) requiring zero optional ML packages; plus optional `scikit-learn` Matérn-2.5 GP / RandomForest UCB and Optuna TPE in `scripts/optimizer/strategies.py`.
- **Selectable Objectives:** `timing`, `area`, `power`, `balanced_ppa`, `min_runtime`, `min_disturbance`.
- **Constrained Pareto Frontier:** `constrained_pareto_select` strictly admits only `timing_closed` and `physically_feasible` runs with complete `(effective_period_ns, die_area_um2, total_power_w, detailed_wirelength_um)` vectors. Violating runs never enter the Pareto frontier.
- **Model Performance Monitor (`ModelPerformanceMonitor`):** tracks consecutive misses against the reference baseline/control and automatically disables any surrogate model that underperforms 3 consecutive times.

## Confound Control & Scientific Honesty

Historical `simd_mac_engine` optimization (`verified_outputs/stage2_simd_mac/`) improved setup WNS from `-0.442246 ns` to `+0.072966 ns`, **but**:
- Die area expanded by **+49.31%** (`181,003.45 µm²` → `270,254.42 µm²`).
- `iter03_doe_seed` (`ABC_AREA=1`, `CORE_UTILIZATION=35`) had already closed timing at `+0.062165 ns`.
- Therefore, SiliconClosure Studio v4.0 **does not claim** AI outperformed random search or single-knob tuning without multi-seed controlled experiments. Both `flow_runner.py` and `ptc run/optimize` support explicit `--die-area` / `--core-area` fixed-footprint locking to isolate algorithmic gains from floorplan expansion.
