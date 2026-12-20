#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
claim_audit.py — Truth Pass & Claim Integrity Scanner (autonomy-v3)

Scans README.md, docs/*.md, and dashboard/ source files for:
  1. Banned or unproven promotional phrases.
  2. Known legacy rounding errors (11.70 / 10.30 mW; true: 11.68394 / 10.32129 mW).
  3. References to superseded executable names (VLSI-AI-Timing-Closure.exe).
  4. "feature importance" mentions without an explicit n >= 20 caveat or suppression.
  5. Author-name consistency against single-source AUTHORS file.
  6. Core real metric consistency against verified_outputs/**/*.json.

Exits non-zero loudly on any violation so CI blocks contradictory docs.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]

BANNED_PHRASES: List[Tuple[str, str]] = [
    (r"eliminated 100%", "Overstated single-run claim; cite WNS/TNS and controls instead."),
    (r"outperformed random", "Forbidden without significant multi-seed benchmark in docs/BENCHMARK.md."),
    (r"bayesian optimization outperformed", "Forbidden without multi-seed random control."),
    (r"\bAI closed\b", "Overstated; state exact run config (e.g. ABC_AREA=1 + lower CORE_UTILIZATION)."),
    (r"advanced vlsi", "Remove 'Advanced' — sky130hd is 130 nm planar."),
    (r"production-ready", "Forbidden — not foundry signoff clean."),
    (r"beats synopsys", "Forbidden — never claim commercial tool parity."),
    (r"silicon-proven", "Forbidden — pre-silicon open-source PDK study only."),
    (r"\b11\.700?\s*mW\b", "Known rounding drift; true best_sta_reports/power.rpt internal power is 11.68394 mW (11.684 mW)."),
    (r"\b10\.300?\s*mW\b", "Known rounding drift; true best_sta_reports/power.rpt switching power is 10.32129 mW (10.321 mW)."),
    (r"VLSI-AI-Timing-Closure\.exe", "Superseded launcher name; use VLSI-Timing-Closure-v3.exe."),
]

# Files that legitimately quote banned phrases as audit/rule examples
EXEMPT_FROM_BANNED = {
    "docs/AUDIT.md",
    "docs/CHANGELOG_V3.md",
    "docs/DECISIONS.md",
    "docs/LIMITATIONS.md",
    "docs/INTERVIEW.md",
    "docs/RESULTS.md",
    "CONTRIBUTING.md",
    "scripts/verify/claim_audit.py",
}


def check_author_consistency(root: Path) -> List[str]:
    errs: List[str] = []
    authors_file = root / "AUTHORS"
    if not authors_file.is_file():
        return ["Missing AUTHORS file (single source of truth for author name)."]
    author = authors_file.read_text(encoding="utf-8").strip().splitlines()[0].strip()
    for rel in ["LICENSE", "CITATION.cff", "pyproject.toml"]:
        p = root / rel
        if p.is_file():
            txt = p.read_text(encoding="utf-8", errors="replace")
            if author.lower() not in txt.lower():
                errs.append(f"{rel}: expected author '{author}' from AUTHORS file.")
    return errs


def check_markdown_and_dashboard(root: Path) -> List[str]:
    errs: List[str] = []
    targets: List[Path] = []
    if (root / "README.md").is_file():
        targets.append(root / "README.md")
    if (root / "docs").is_dir():
        targets.extend(sorted((root / "docs").glob("*.md")))
    for rel in ["dashboard/index.html", "dashboard/app.js", "dashboard/custom_runner.js"]:
        p = root / rel
        if p.is_file():
            targets.append(p)

    for fp in targets:
        rel = fp.relative_to(root).as_posix()
        txt = fp.read_text(encoding="utf-8", errors="replace")
        if rel not in EXEMPT_FROM_BANNED:
            for pat, reason in BANNED_PHRASES:
                for m in re.finditer(pat, txt, flags=re.IGNORECASE):
                    line_no = txt[: m.start()].count("\n") + 1
                    errs.append(f"{rel}:{line_no}: matched /{pat}/ — {reason}")
            # Flag unguarded bare "feature importance" mentions claiming significance on n=5
            for m in re.finditer(r"feature importance", txt, flags=re.IGNORECASE):
                ctx = txt[max(0, m.start() - 120) : m.end() + 180].lower()
                if not any(ok in ctx for ok in ["n >= 20", "n>=20", "n &gt;= 20", "insufficient", "disabled", "invalid", "suppressed", "n=5"]):
                    line_no = txt[: m.start()].count("\n") + 1
                    errs.append(f"{rel}:{line_no}: 'feature importance' without n>=20 guard or insufficient-data note.")
    return errs


def check_key_metrics_against_json(root: Path) -> List[str]:
    errs: List[str] = []
    base_p = root / "verified_outputs/stage2_simd_mac/baseline_metrics.json"
    best_p = root / "verified_outputs/stage2_simd_mac/best_metrics.json"
    if not (base_p.is_file() and best_p.is_file()):
        return errs
    base = json.loads(base_p.read_text(encoding="utf-8"))
    best = json.loads(best_p.read_text(encoding="utf-8"))

    # Verify exact grounded figures exist as formatted strings inside README.md
    readme_p = root / "README.md"
    if not readme_p.is_file():
        return errs
    rtxt = readme_p.read_text(encoding="utf-8")
    expected = [
        ("baseline WNS", f"{base['timing']['wns_setup_ns']:.4f}"),
        ("best WNS", f"{best['timing']['wns_setup_ns']:.4f}"),
        ("baseline Fmax", f"{base['timing']['achieved_fmax_mhz']:.2f}"),
        ("best Fmax", f"{best['timing']['achieved_fmax_mhz']:.2f}"),
        ("baseline total est. power (mW)", f"{base['power']['total_power_w']*1e3:.3f}"),
        ("best total est. power (mW)", f"{best['power']['total_power_w']*1e3:.3f}"),
    ]
    for label, token in expected:
        if token not in rtxt:
            errs.append(f"README.md: missing verified {label} value '{token}' (from verified_outputs JSON).")
    return errs


def run_audit(root: Path = REPO_ROOT) -> List[str]:
    errs: List[str] = []
    errs.extend(check_author_consistency(root))
    errs.extend(check_markdown_and_dashboard(root))
    errs.extend(check_key_metrics_against_json(root))
    return errs


def main() -> None:
    errs = run_audit(REPO_ROOT)
    if errs:
        print(f"[claim_audit] FAILED with {len(errs)} violation(s):", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)
    print("[claim_audit] PASS — no banned phrases, rounding drifts, author mismatches, or missing verified numbers.")


if __name__ == "__main__":
    main()
