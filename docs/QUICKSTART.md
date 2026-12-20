# 10-Minute Quickstart (`docs/QUICKSTART.md`)

```bash
git clone -b autonomy-v3 https://github.com/saicharan4227-sketch/pd-project.git
cd pd-project
pip install -e .

# Check environment (OpenROAD is optional locally; cloud CI runs inside ORFS)
ptc doctor

# Run claim audit + JSON Schema validation + unit tests
ptc validate
python -m unittest discover -s tests -v

# Audit real baseline vs candidate (catches +49.3% die area confound automatically)
ptc compare \
  --baseline verified_outputs/stage2_simd_mac/baseline_metrics.json \
  --candidate verified_outputs/stage2_simd_mac/best_metrics.json \
  --strict
```

To run real RTL-to-GDSII experiments in the cloud (no local EDA needed), trigger **Phase 2 Factorial Ablation** (`.github/workflows/ablation_v3.yml`) or **Autonomy-v2 Parallel Benchmark Matrix** (`.github/workflows/autonomy_v2_matrix.yml`) from GitHub's **Actions** tab.
