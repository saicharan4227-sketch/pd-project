# Contributing to `pd-project`

Thank you for contributing. This repository enforces strict reproducibility and claim-integrity gates:

1. **Work on a feature branch** — never force-push to `main` or rewrite history.
2. **Never fabricate metrics or edit report JSON by hand.** Every number must originate from an OpenROAD/OpenSTA/Yosys/KLayout run artifact accompanied by `provenance.json`.
3. **Run unit tests and schema checks before opening a PR:**
   ```bash
   python -m unittest discover -s tests -v
   python scripts/verify/validate_schema.py \
     --schema schemas/metrics.schema.json \
     verified_outputs/stage1_alu8/metrics.json \
     verified_outputs/stage2_simd_mac/baseline_metrics.json \
     verified_outputs/stage2_simd_mac/best_metrics.json
   ```
4. **Always run `compare_runs.py` before writing any comparison claim:**
   ```bash
   python scripts/verify/compare_runs.py \
     --baseline verified_outputs/stage2_simd_mac/baseline_metrics.json \
     --candidate verified_outputs/stage2_simd_mac/best_metrics.json \
     --strict
   ```
   Include all fairness warnings (e.g., die-area growth > 5%, clock period changes, noise < 5 ps) in your PR description.
5. **Distinguish estimated power from measured silicon power.** Do not claim tape-out or parity with commercial tools.
