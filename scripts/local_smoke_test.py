#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
local_smoke_test.py — Lightweight local verification runner (<5 seconds).
Respects laptop RAM limits (no heavy ORFS P&R or Docker required).
Validates:
  1. Claim integrity audit (claim_audit.py)
  2. Unit & hardening tests (unittest discover -s tests)
  3. Existing verified_outputs schema validation
  4. Optional Icarus Verilog simulation of pipelined_alu8 & simd_mac_engine if installed
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _run(label: str, cmd: list[str]) -> bool:
    print(f"\n=== [SMOKE] {label} ===")
    proc = subprocess.run(cmd, cwd=REPO_ROOT)
    ok = proc.returncode == 0
    print(f"--- [SMOKE] {label}: {'PASS' if ok else f'FAIL (rc={proc.returncode})'}")
    return ok


def main() -> None:
    py = sys.executable
    all_ok = True
    all_ok &= _run("claim_audit", [py, "scripts/verify/claim_audit.py"])
    all_ok &= _run("unittest_suite", [py, "-m", "unittest", "discover", "-s", "tests", "-v"])
    all_ok &= _run(
        "schema_gate",
        [
            py,
            "scripts/verify/validate_schema.py",
            "--schema",
            "schemas/metrics.schema.json",
            "verified_outputs/stage1_alu8/metrics.json",
            "verified_outputs/stage2_simd_mac/baseline_metrics.json",
            "verified_outputs/stage2_simd_mac/best_metrics.json",
        ],
    )

    if shutil.which("iverilog") and shutil.which("vvp"):
        for name, rtl, tb in [
            ("pipelined_alu8", "rtl/pipelined_alu8/pipelined_alu8.v", "rtl/pipelined_alu8/pipelined_alu8_tb.v"),
            ("simd_mac_engine", "rtl/simd_mac_engine/simd_mac_engine.v", "rtl/simd_mac_engine/simd_mac_engine_tb.v"),
        ]:
            out_vvp = f"out/smoke_{name}.vvp"
            Path("out").mkdir(exist_ok=True)
            all_ok &= _run(f"iverilog_compile_{name}", ["iverilog", "-o", out_vvp, rtl, tb])
            all_ok &= _run(f"vvp_sim_{name}", ["vvp", out_vvp])
    else:
        print("\n=== [SMOKE] iverilog/vvp: NOT EXECUTED (not in local PATH; runs in GitHub Actions CI) ===")

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
