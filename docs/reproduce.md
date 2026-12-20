# Reproducing the Headline Results (`docs/reproduce.md`)

All EDA execution runs in GitHub Actions using the `openroad/orfs:latest` container — zero local Ubuntu, WSL, Docker, or EDA installation is required.

## 1. Verify Existing Artifacts & Claim Gates Locally (Python 3.11+)

```bash
git clone https://github.com/saicharan4227-sketch/pd-project.git
cd pd-project
pip install numpy scipy scikit-learn pyyaml jsonschema

# 1. Run Layer A / B / C unit & acceptance tests
python -m unittest discover -s tests -v

# 2. Validate archived metrics JSON against schema
python scripts/verify/validate_schema.py \
  --schema schemas/metrics.schema.json \
  verified_outputs/stage1_alu8/metrics.json \
  verified_outputs/stage2_simd_mac/baseline_metrics.json \
  verified_outputs/stage2_simd_mac/best_metrics.json

# 3. Print claim-gated comparison table & fairness warnings
python scripts/verify/compare_runs.py \
  --baseline verified_outputs/stage2_simd_mac/baseline_metrics.json \
  --candidate verified_outputs/stage2_simd_mac/best_metrics.json \
  --strict
```

## 2. Rerun the Stage 1 + Stage 2 SKY130 Headline Run in GitHub Actions

1. Fork or open your copy of `saicharan4227-sketch/pd-project`.
2. Navigate to **Actions → RTL-to-GDSII AI Timing Closure & PPA Optimization → Run workflow**.
3. Use `iterations = 5`, `clock_period = 6.5` (matches Run #2 `50495884417`).
4. Inspect the downloaded `eda-results-bundle` artifact or committed `verified_outputs/`.

## 3. Run the Parallel Multi-Seed Benchmark Matrix (`autonomy-v2`)

1. Navigate to **Actions → Autonomy-v2 Parallel Benchmark Matrix → Run workflow**.
2. Set `budget` (default `2` full ORFS runs per non-default strategy cell across `default`, `random`, `gp_ei` × 5 seeds × `pipelined_alu8` and ORFS `gcd` when present).
3. Download matrix artifacts (`matrix-<design>-<strategy>-s<seed>`) containing both `metrics.json` and `provenance.json`.
