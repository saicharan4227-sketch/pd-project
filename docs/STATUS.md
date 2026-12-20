# `autonomy-v3` Phase Status (`docs/STATUS.md`)

| Phase | Status | Notes / Artifacts |
| :--- | :---: | :--- |
| **Phase 1 — Truth Pass** | **DONE** | `AUTHORS`, `scripts/verify/claim_audit.py` passes exit `0`; contradictions cleaned in `README.md`, `docs/RESUME_BULLETS.md`, `docs/TECHNICAL_REPORT.md`, `docs/INTERVIEW_QA_30.md`, `docs/ENGINEERING_DECISIONS.md`, `dashboard/`; `VLSI-Timing-Closure-v3.exe` (`3.0.0.0`) rebuilt. |
| **Phase 2 — Factorial Ablation (A0–A6)** | **READY / RUNNING** | `scripts/analysis/ablation_report.py` + `.github/workflows/ablation_v3.yml` implemented (tests A0–A6 incl. fixed `DIE_AREA` control). Execution on GitHub Actions will be linked here once finished. |
| **Phase 3 — Fair Multi-Seed Benchmark** | **PARTIAL** | `benchmark_stats.py` (median/IQR, bootstrap 95% CI vs `random`, Mann-Whitney U) + `configs/search_space.yaml` implemented & tested. Full 5-design × 6-strategy × 8-seed ORFS matrix **NOT RUN** yet (free CI runtime budget). |
| **Phase 4 — Real Post-CTS ECO Engine** | **PARTIAL** | `classifier.py` discrimination guard (`>80%` identical labels → warning + fallback) + `planner.py` rollback + `eco_extract_and_apply.tcl` implemented & tested. 100-fault real-netlist injection on 2 designs + live post-CTS `4_cts.odb` CI run **NOT RUN** yet. |
| **Phase 5 — `ptc autoclose` CLI** | **DONE (unit-tested)** | `ptc/cli.py` + `pyproject.toml` with exit codes `0/2/3/4`, `decision_log.jsonl`, `ptc doctor/validate/compare/report/autoclose`. Live OpenROAD execution inside ORFS container pending. |
| **Phase 6 — Product Quality & Security** | **PARTIAL** | Added `SECURITY.md`, `CODEOWNERS`, `dependabot.yml`, `ARCHITECTURE.md`, `QUICKSTART.md`, `DECISIONS.md`, `CHANGELOG_V3.md`, `test_v3_gates.py`, Python 3.10/3.11/3.12 CI. Not yet added: container SHA digest pinning (requires pulling digest from Docker Hub), `hypothesis` property tests, `gitleaks` action. |
| **Phase 7 — Dashboard & GitHub Pages** | **BLOCKED (manual setting)** | `deploy_pages.yml` exists; **Action needed by owner:** merge PR and enable **Settings → Pages → Build and deployment → Source: GitHub Actions**. |
| **Phase 8 — Full Publish & Tag `v3.0.0`** | **BLOCKED (review/merge)** | Awaiting review & merge of `autonomy-v3` PR with all required CI checks green before tagging `v3.0.0`. |

## BLOCKED Items (Owner Action Required)
1. **Enable GitHub Pages:** Repo Settings → Pages → Source: **GitHub Actions** (cannot be enabled from a workflow file alone).
2. **Merge PR & tag `v3.0.0`:** Only after reviewing `autonomy-v3` CI checks and Phase 2 ablation results.
3. **Full Phase 3 / Phase 4 compute budget:** Running 5 designs × 6 strategies × 8 seeds × 8 evals = 1,920 full ORFS runs exceeds typical single-session free CI quotas; run incrementally per design.
