# Decisions Log (`docs/DECISIONS.md`)

- **2026-12-20 — Remove "Advanced" from title:** `sky130hd` is 130 nm planar; keeping "Advanced" overstated the node.
- **2026-12-20 — Suppress 5-run feature importance:** `n = 5` runs across `9` knobs (`n < p`) is statistically invalid. Threshold set to `n >= 20` evaluations.
- **2026-12-20 — Correct `power.rpt` rounding drift:** Old report rounded `11.68394 → 11.700 mW` and `10.32129 → 10.300 mW`. Fixed and enforced by `claim_audit.py`.
- **2026-12-20 — Classifier discrimination guard (`max_identical_label_fraction = 0.80`):** On `simd_mac_engine` baseline, 20/20 worst paths received identical labels (`weak_driver`, `deep_logic`). Added guard to warn & fall back to generic `repair_timing` rather than pretending the classifier discriminated causes.
- **2026-12-20 — Single `AUTHORS` file:** Standardized copyright/citation author to `Saicharan` across `AUTHORS`, `LICENSE`, `CITATION.cff`, and `pyproject.toml`.
- **2026-12-20 — Optional Windows launcher v3.0.0:** Real .NET `AssemblyFileVersion("3.0.0.0")`; explicitly marked **not code-signed**; SHA-256 published in release notes.
