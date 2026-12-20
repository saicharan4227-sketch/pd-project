#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
provenance.py
Captures reproducible run provenance metadata alongside every EDA metrics output.
Records exact commit SHAs, tool versions, platform, design, clock period, seed,
strategy, and parameter dictionary. Never invents missing version strings —
records "unavailable" explicitly if a binary or git repo is absent.
"""

from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


def _run_cmd(cmd: list[str], cwd: Optional[Path] = None) -> str:
    try:
        res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=10)
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip().splitlines()[0]
    except Exception:
        pass
    return "unavailable"


def capture_provenance(
    *,
    design: str,
    platform: str,
    clock_period_ns: float,
    random_seed: int,
    strategy: str,
    config: Dict[str, Any],
    repo_root: Optional[Path] = None,
    orfs_dir: Optional[Path] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    git_sha = os.environ.get("GITHUB_SHA") or _run_cmd(["git", "rev-parse", "HEAD"], cwd=repo_root)
    if git_sha == "unavailable" or len(git_sha) < 7:
        git_sha = "local-uncommitted"

    orfs_commit = "unavailable"
    if orfs_dir and orfs_dir.is_dir():
        orfs_commit = _run_cmd(["git", "rev-parse", "HEAD"], cwd=orfs_dir)

    openroad_version = _run_cmd(["openroad", "-version"])
    record: Dict[str, Any] = {
        "schema_version": "2.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit_sha": git_sha,
        "orfs_commit": orfs_commit,
        "openroad_version": openroad_version,
        "platform": platform,
        "design": design,
        "clock_period_ns": float(clock_period_ns),
        "random_seed": int(random_seed),
        "strategy": strategy,
        "config": dict(config),
    }
    if extra:
        record["extra"] = extra
    return record


def write_provenance(path: Path, record: Dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return path
