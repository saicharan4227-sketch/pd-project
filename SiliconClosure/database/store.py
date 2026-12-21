# SPDX-License-Identifier: MIT
"""
SiliconClosure/database/store.py — SQLite project & run management store.

Every project has an isolated working directory on disk and every execution
receives a unique run_id. Original inputs and completed historical runs are
preserved immutably. All reported metrics record SHA-256 hashes of inputs and
configurations for reproducibility.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS projects (
    project_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    root_dir TEXT NOT NULL,
    mode TEXT NOT NULL DEFAULT 'beginner',
    platform TEXT NOT NULL DEFAULT 'sky130hd',
    top_module TEXT NOT NULL,
    clock_period_ns REAL NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    config_json TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    label TEXT,
    stage TEXT NOT NULL DEFAULT 'finish',
    strategy TEXT,
    status TEXT NOT NULL,
    timing_closed INTEGER NOT NULL DEFAULT 0,
    physically_feasible INTEGER NOT NULL DEFAULT 0,
    verification_completed INTEGER NOT NULL DEFAULT 0,
    clock_period_ns REAL,
    wns_setup_ns REAL,
    tns_setup_ns REAL,
    wns_hold_ns REAL,
    tns_hold_ns REAL,
    achieved_fmax_mhz REAL,
    die_area_um2 REAL,
    design_area_um2 REAL,
    total_power_w REAL,
    drt_violations INTEGER,
    overflow_total INTEGER,
    extraction_mode TEXT,
    input_sha256 TEXT,
    config_sha256 TEXT,
    run_dir TEXT NOT NULL,
    metrics_json TEXT,
    created_at TEXT NOT NULL,
    elapsed_s REAL,
    FOREIGN KEY(project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS eco_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    action_name TEXT NOT NULL,
    cause TEXT,
    tcl_cmd TEXT,
    decision TEXT NOT NULL,
    reason TEXT,
    wns_before_ns REAL,
    wns_after_ns REAL,
    area_before_um2 REAL,
    area_after_um2 REAL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES runs(run_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS audit_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id TEXT,
    level TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_dict(obj: Dict[str, Any]) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def default_workspace_root() -> Path:
    return Path.home() / "SiliconClosureProjects"


class ProjectStore:
    """SQLite-backed isolated project repository."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        self.db_path = db_path or (default_workspace_root() / "siliconclosure.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA_SQL)
            # Safe schema migration with automatic backup before ALTER TABLE
            cols = {row["name"] for row in conn.execute("PRAGMA table_info(runs)").fetchall()}
            if "stage" not in cols:
                bak = self.db_path.with_suffix(".db.bak_pre_migration")
                if self.db_path.is_file() and not bak.is_file():
                    shutil.copy2(self.db_path, bak)
                conn.execute("ALTER TABLE runs ADD COLUMN stage TEXT NOT NULL DEFAULT 'finish'")

    def create_project(
        self,
        *,
        name: str,
        top_module: str,
        platform: str = "sky130hd",
        clock_period_ns: float = 10.0,
        mode: str = "beginner",
        base_dir: Optional[Path] = None,
        config: Optional[Dict[str, Any]] = None,
        input_files: Optional[List[Path]] = None,
    ) -> Dict[str, Any]:
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name.strip()).strip("_") or "project"
        project_id = f"{safe_name}_{uuid.uuid4().hex[:8]}"
        root_dir = (base_dir or self.db_path.parent) / project_id
        inputs_dir = root_dir / "inputs"
        runs_dir = root_dir / "runs"
        reports_dir = root_dir / "reports"
        for d in (inputs_dir, runs_dir, reports_dir):
            d.mkdir(parents=True, exist_ok=True)

        copied_inputs: List[str] = []
        for src in input_files or []:
            if src.is_file():
                dst = inputs_dir / src.name
                shutil.copy2(src, dst)
                copied_inputs.append(str(dst))

        cfg = dict(config or {})
        if copied_inputs:
            cfg["input_files"] = copied_inputs
        cfg["input_hashes"] = {Path(p).name: sha256_file(Path(p)) for p in copied_inputs if Path(p).is_file()}
        now = _utc_now()

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO projects (
                    project_id, name, root_dir, mode, platform, top_module,
                    clock_period_ns, created_at, updated_at, config_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (project_id, name, str(root_dir), mode, platform, top_module, float(clock_period_ns), now, now, json.dumps(cfg)),
            )
            conn.execute(
                "INSERT INTO audit_events (project_id, level, message, created_at) VALUES (?, ?, ?, ?)",
                (project_id, "INFO", f"Created project '{name}' (top={top_module}, platform={platform})", now),
            )
        return self.get_project(project_id)  # type: ignore[return-value]

    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM projects WHERE project_id = ?", (project_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["config"] = json.loads(d.pop("config_json") or "{}")
        return d

    def list_projects(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM projects ORDER BY updated_at DESC").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["config"] = json.loads(d.pop("config_json") or "{}")
            out.append(d)
        return out

    def allocate_run_dir(self, project_id: str, label: str = "run") -> tuple[str, Path]:
        proj = self.get_project(project_id)
        if not proj:
            raise KeyError(f"Unknown project_id: {project_id}")
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        safe_lbl = "".join(c if c.isalnum() or c in "-_" else "_" for c in label)[:24] or "run"
        run_id = f"{safe_lbl}_{stamp}_{uuid.uuid4().hex[:4]}"
        run_dir = Path(proj["root_dir"]) / "runs" / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        return run_id, run_dir

    def record_run(
        self,
        *,
        project_id: str,
        run_id: str,
        run_dir: Path,
        status: str,
        metrics: Dict[str, Any],
        label: str = "",
        strategy: str = "baseline",
        elapsed_s: Optional[float] = None,
        config: Optional[Dict[str, Any]] = None,
        input_sha256: str = "",
        stage: Optional[str] = None,
    ) -> None:
        t = metrics.get("timing") or {}
        a = metrics.get("area") or {}
        p = metrics.get("power") or {}
        r = metrics.get("routing") or {}
        c = metrics.get("congestion") or {}
        f = metrics.get("feasibility") or {}
        run_stage = stage or metrics.get("stage") or "finish"
        now = _utc_now()
        cfg_hash = sha256_dict(config or metrics.get("params") or {})

        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO runs (
                    run_id, project_id, label, stage, strategy, status,
                    timing_closed, physically_feasible, verification_completed,
                    clock_period_ns, wns_setup_ns, tns_setup_ns, wns_hold_ns, tns_hold_ns,
                    achieved_fmax_mhz, die_area_um2, design_area_um2, total_power_w,
                    drt_violations, overflow_total, extraction_mode,
                    input_sha256, config_sha256, run_dir, metrics_json, created_at, elapsed_s
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id, project_id, label, run_stage, strategy, status,
                    int(bool(f.get("timing_closed", f.get("closed", False)))),
                    int(bool(f.get("physically_feasible", f.get("feasible", False)))),
                    int(bool(f.get("verification_completed", False))),
                    metrics.get("clock_period_ns"),
                    t.get("wns_setup_ns"), t.get("tns_setup_ns"),
                    t.get("wns_hold_ns"), t.get("tns_hold_ns"),
                    t.get("achieved_fmax_mhz"),
                    a.get("die_area_um2"), a.get("design_area_um2"),
                    p.get("total_power_w"),
                    r.get("drt_violations"), c.get("total_overflow"),
                    t.get("extraction_mode"),
                    input_sha256, cfg_hash, str(run_dir),
                    json.dumps(metrics), now, elapsed_s,
                ),
            )
            conn.execute("UPDATE projects SET updated_at = ? WHERE project_id = ?", (now, project_id))

    def list_runs(self, project_id: str) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM runs WHERE project_id = ? ORDER BY created_at DESC",
                (project_id,),
            ).fetchall()
        out = []
        for row in rows:
            d = dict(row)
            d["metrics"] = json.loads(d.pop("metrics_json") or "{}")
            out.append(d)
        return out

    def record_eco_action(self, run_id: str, action: Dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO eco_actions (
                    run_id, action_name, cause, tcl_cmd, decision, reason,
                    wns_before_ns, wns_after_ns, area_before_um2, area_after_um2, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    action.get("option", ""),
                    action.get("cause", ""),
                    action.get("tcl", ""),
                    action.get("action", ""),
                    action.get("reason", ""),
                    action.get("wns_before_ns"),
                    action.get("candidate_wns_setup_ns"),
                    action.get("area_before_um2"),
                    action.get("candidate_area_um2"),
                    _utc_now(),
                ),
            )

    def duplicate_project(self, project_id: str, new_name: str) -> Dict[str, Any]:
        orig = self.get_project(project_id)
        if not orig:
            raise KeyError(f"Unknown project_id: {project_id}")
        in_files = [Path(p) for p in orig["config"].get("input_files", []) if Path(p).is_file()]
        return self.create_project(
            name=new_name,
            top_module=orig["top_module"],
            platform=orig["platform"],
            clock_period_ns=orig["clock_period_ns"],
            mode=orig["mode"],
            base_dir=Path(orig["root_dir"]).parent,
            config=orig["config"],
            input_files=in_files,
        )

    def archive_project(self, project_id: str, out_zip: Path) -> Path:
        proj = self.get_project(project_id)
        if not proj:
            raise KeyError(f"Unknown project_id: {project_id}")
        root = Path(proj["root_dir"])
        out_zip.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("project_manifest.json", json.dumps(proj, indent=2))
            for fp in sorted(root.rglob("*")):
                if fp.is_file():
                    zf.write(fp, fp.relative_to(root).as_posix())
        return out_zip

    def restore_project(self, archive_zip: Path, dest_dir: Optional[Path] = None) -> Dict[str, Any]:
        with zipfile.ZipFile(archive_zip, "r") as zf:
            manifest = json.loads(zf.read("project_manifest.json").decode("utf-8"))
            in_files: List[Path] = []
            tmp_dir = (dest_dir or self.db_path.parent) / f"_restore_{uuid.uuid4().hex[:6]}"
            tmp_dir.mkdir(parents=True, exist_ok=True)
            zf.extractall(tmp_dir)
            for p in (tmp_dir / "inputs").glob("*") if (tmp_dir / "inputs").is_dir() else []:
                if p.is_file():
                    in_files.append(p)
            new_proj = self.create_project(
                name=f"{manifest['name']}_restored",
                top_module=manifest["top_module"],
                platform=manifest["platform"],
                clock_period_ns=manifest["clock_period_ns"],
                mode=manifest.get("mode", "beginner"),
                base_dir=dest_dir or self.db_path.parent,
                config=manifest.get("config", {}),
                input_files=in_files,
            )
            shutil.rmtree(tmp_dir, ignore_errors=True)
            return new_proj

    def log_event(self, project_id: Optional[str], level: str, message: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO audit_events (project_id, level, message, created_at) VALUES (?, ?, ?, ?)",
                (project_id, level, message, _utc_now()),
            )
