#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
github_cloud_runner.py
Zero-local-git GitHub REST API automation helper.
Pushes the local project directory directly to GitHub via the Git Data API,
triggers the GitHub Actions RTL-to-GDSII workflow, monitors run progress,
and downloads real artifacts (GDSII, PNGs, reports, dashboard data).

Requires env var GITHUB_TOKEN (fine-grained or classic PAT with repo + workflow scopes).
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import time
import zipfile
from pathlib import Path
from typing import Dict, List, Optional

import requests

API = "https://api.github.com"
IGNORE_DIRS = {".git", "__pycache__", "results", "node_modules", ".pytest_cache"}
IGNORE_EXTS = {".pyc", ".pyo", ".tmp"}


class GitHubClient:
    def __init__(self, token: str) -> None:
        self.s = requests.Session()
        self.s.headers.update({
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        })

    def get_user(self) -> Dict:
        r = self.s.get(f"{API}/user", timeout=30)
        r.raise_for_status()
        return r.json()

    def ensure_repo(self, owner: str, repo: str, private: bool = False, description: str = "") -> Dict:
        r = self.s.get(f"{API}/repos/{owner}/{repo}", timeout=30)
        if r.status_code == 200:
            print(f"[gh] Repository {owner}/{repo} already exists.")
            return r.json()
        r = self.s.post(
            f"{API}/user/repos",
            json={"name": repo, "private": private, "description": description, "auto_init": True},
            timeout=30,
        )
        r.raise_for_status()
        print(f"[gh] Created repository {owner}/{repo} (private={private}).")
        time.sleep(2)
        return r.json()

    def push_directory(self, owner: str, repo: str, root: Path, branch: str, message: str) -> str:
        # Resolve current branch HEAD
        ref_r = self.s.get(f"{API}/repos/{owner}/{repo}/git/ref/heads/{branch}", timeout=30)
        if ref_r.status_code != 200:
            raise RuntimeError(f"Cannot fetch branch {branch}: {ref_r.status_code} {ref_r.text}")
        base_commit_sha = ref_r.json()["object"]["sha"]
        c_r = self.s.get(f"{API}/repos/{owner}/{repo}/git/commits/{base_commit_sha}", timeout=30)
        c_r.raise_for_status()
        base_tree_sha = c_r.json()["tree"]["sha"]

        files: List[Path] = []
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(root)
            if any(part in IGNORE_DIRS for part in rel.parts):
                continue
            if p.suffix.lower() in IGNORE_EXTS:
                continue
            files.append(p)

        tree_items = []
        for p in files:
            rel_posix = p.relative_to(root).as_posix()
            raw = p.read_bytes()
            b64 = base64.b64encode(raw).decode("ascii")
            br = self.s.post(
                f"{API}/repos/{owner}/{repo}/git/blobs",
                json={"content": b64, "encoding": "base64"},
                timeout=60,
            )
            br.raise_for_status()
            blob_sha = br.json()["sha"]
            mode = "100755" if rel_posix.endswith(".py") else "100644"
            tree_items.append({"path": rel_posix, "mode": mode, "type": "blob", "sha": blob_sha})

        tr = self.s.post(
            f"{API}/repos/{owner}/{repo}/git/trees",
            json={"base_tree": base_tree_sha, "tree": tree_items},
            timeout=60,
        )
        tr.raise_for_status()
        new_tree_sha = tr.json()["sha"]

        cr = self.s.post(
            f"{API}/repos/{owner}/{repo}/git/commits",
            json={"message": message, "tree": new_tree_sha, "parents": [base_commit_sha]},
            timeout=60,
        )
        cr.raise_for_status()
        new_commit_sha = cr.json()["sha"]

        ur = self.s.patch(
            f"{API}/repos/{owner}/{repo}/git/refs/heads/{branch}",
            json={"sha": new_commit_sha},
            timeout=30,
        )
        ur.raise_for_status()
        print(f"[gh] Pushed {len(tree_items)} files in commit {new_commit_sha[:8]}")
        return new_commit_sha

    def dispatch_workflow(self, owner: str, repo: str, workflow_file: str, ref: str, inputs: Dict[str, str]) -> None:
        r = self.s.post(
            f"{API}/repos/{owner}/{repo}/actions/workflows/{workflow_file}/dispatches",
            json={"ref": ref, "inputs": inputs},
            timeout=30,
        )
        r.raise_for_status()
        print(f"[gh] Dispatched workflow {workflow_file} with inputs={inputs}")

    def wait_for_run(self, owner: str, repo: str, workflow_file: str, timeout_s: int = 3600) -> Dict:
        time.sleep(5)
        t0 = time.time()
        run_id: Optional[int] = None
        while time.time() - t0 < timeout_s:
            r = self.s.get(
                f"{API}/repos/{owner}/{repo}/actions/workflows/{workflow_file}/runs?per_page=5",
                timeout=30,
            )
            r.raise_for_status()
            runs = r.json().get("workflow_runs", [])
            if runs:
                latest = runs[0]
                run_id = latest["id"]
                status = latest["status"]
                concl = latest["conclusion"]
                print(f"[gh] Run #{latest['run_number']} (id={run_id}) status={status} conclusion={concl} elapsed={int(time.time()-t0)}s")
                if status == "completed":
                    return latest
            time.sleep(20)
        raise TimeoutError(f"Workflow run {run_id} did not complete within {timeout_s}s")

    def download_artifacts(self, owner: str, repo: str, run_id: int, out_dir: Path) -> List[Path]:
        r = self.s.get(f"{API}/repos/{owner}/{repo}/actions/runs/{run_id}/artifacts", timeout=30)
        r.raise_for_status()
        artifacts = r.json().get("artifacts", [])
        extracted: List[Path] = []
        out_dir.mkdir(parents=True, exist_ok=True)
        for art in artifacts:
            name = art["name"]
            url = art["archive_download_url"]
            dr = self.s.get(url, timeout=180)
            dr.raise_for_status()
            dest = out_dir / name
            dest.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(io.BytesIO(dr.content)) as zf:
                zf.extractall(dest)
            print(f"[gh] Downloaded & extracted artifact '{name}' -> {dest}")
            extracted.append(dest)
        return extracted

    def fetch_failed_logs(self, owner: str, repo: str, run_id: int) -> str:
        r = self.s.get(f"{API}/repos/{owner}/{repo}/actions/runs/{run_id}/jobs", timeout=30)
        r.raise_for_status()
        out = []
        for job in r.json().get("jobs", []):
            if job.get("conclusion") == "failure":
                lr = self.s.get(f"{API}/repos/{owner}/{repo}/actions/jobs/{job['id']}/logs", timeout=60)
                if lr.status_code == 200:
                    lines = lr.text.splitlines()[-120:]
                    out.append(f"=== FAILED JOB: {job['name']} ===\n" + "\n".join(lines))
        return "\n\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["push", "run", "status", "download", "full"])
    ap.add_argument("--repo", default="vlsi-ai-timing-closure")
    ap.add_argument("--owner", default=None)
    ap.add_argument("--private", action="store_true")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--workflow", default="rtl_to_gds_ai_opt.yml")
    ap.add_argument("--iterations", default="6")
    ap.add_argument("--clock-period", default="6.5")
    ap.add_argument("--run-id", type=int, default=None)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parents[1] / "results")
    args = ap.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("ERROR: GITHUB_TOKEN env var not set.", file=sys.stderr)
        sys.exit(2)

    gh = GitHubClient(token)
    owner = args.owner or gh.get_user()["login"]

    if args.action in ("push", "full"):
        repo_info = gh.ensure_repo(
            owner=owner,
            repo=args.repo,
            private=args.private,
            description="AI-Assisted Timing Closure & PPA Optimization Framework for VLSI Physical Design (OpenROAD/OpenSTA/Yosys/Sky130HD)",
        )
        branch = repo_info.get("default_branch", args.branch)
        gh.push_directory(owner, args.repo, args.root, branch, "Update VLSI AI timing closure framework")
        if args.action == "push":
            print(f"[gh] Repo URL: https://github.com/{owner}/{args.repo}")
            return

    if args.action in ("run", "full"):
        gh.dispatch_workflow(
            owner,
            args.repo,
            args.workflow,
            args.branch,
            {"iterations": str(args.iterations), "clock_period": str(args.clock_period)},
        )
        run = gh.wait_for_run(owner, args.repo, args.workflow)
        if run["conclusion"] != "success":
            print("[gh] Workflow failed! Tail of logs:")
            print(gh.fetch_failed_logs(owner, args.repo, run["id"]))
            sys.exit(1)
        gh.download_artifacts(owner, args.repo, run["id"], args.out_dir)
        print(f"[gh] Complete! Artifacts saved to {args.out_dir}")
        return

    if args.action == "status":
        r = gh.s.get(f"{API}/repos/{owner}/{args.repo}/actions/runs?per_page=5", timeout=30)
        r.raise_for_status()
        for run in r.json().get("workflow_runs", []):
            print(f"#{run['run_number']} id={run['id']} status={run['status']} conclusion={run['conclusion']} {run['html_url']}")
        return

    if args.action == "download":
        if not args.run_id:
            print("ERROR: --run-id required for download", file=sys.stderr)
            sys.exit(2)
        gh.download_artifacts(owner, args.repo, args.run_id, args.out_dir)


if __name__ == "__main__":
    main()
