# Changelog (`autonomy-v3`)

## v3.0.0 — Phase 1: Truth Pass & Launcher v3
- Added `AUTHORS`, `scripts/verify/claim_audit.py` (CI-enforced scanner for banned phrases, rounding drifts, `n >= 20` feature-importance guard, author consistency, and README-to-JSON cross-check).
- Rewrote `docs/RESUME_BULLETS.md`, updated `docs/TECHNICAL_REPORT.md` §5, cleaned `docs/INTERVIEW_QA_30.md` Q3, removed 5-run feature-importance plot & static Run #2 badge from `README.md`, disambiguated `CORE_UTILIZATION (input)` vs. `final utilization (post-route)`.
- Rebuilt `desktop/VLSI-Timing-Closure-v3.exe` with real .NET `FileVersion = 3.0.0.0`, `ProductVersion = 3.0.0-autonomy-v3` (SHA-256: `72F43256922FEB7ACC5920556D5792B7C2B9AC0B562CA59FE7673ABC5124D26B`).

## v3.0.0 — Phases 2–6: Ablation, Stats, ECO Guard, `ptc` CLI & Quality
- Added `scripts/analysis/ablation_report.py` + `.github/workflows/ablation_v3.yml` (A0–A6 factorial ablation incl. fixed `DIE_AREA` control).
- Added `scripts/analysis/benchmark_stats.py` (median/IQR, bootstrap 95% CI vs `random`, Mann-Whitney U) + `configs/search_space.yaml` + `configs/eco_thresholds.yaml`.
- Added classifier discrimination guard (`>80%` identical labels → warning + generic fallback) and `ptc` CLI package (`pyproject.toml`, `ptc/cli.py` with exit codes `0/2/3/4` & `decision_log.jsonl`).
- Added `SECURITY.md`, `CODEOWNERS`, `.github/dependabot.yml`, `docs/ARCHITECTURE.md`, `docs/QUICKSTART.md`, `docs/DECISIONS.md`, `docs/STATUS.md`, and `tests/test_v3_gates.py`.
