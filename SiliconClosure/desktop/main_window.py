# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/main_window.py — Full Native PySide6 Workstation GUI
for SiliconClosure Studio v4.0 Professional.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QAction, QColor, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QDockWidget,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from SiliconClosure import __app_name__, __version_label__
from SiliconClosure.application.flow_runner import execute_rtl_to_gds
from SiliconClosure.database.store import ProjectStore
from SiliconClosure.desktop.layout_viewer import LayoutViewerWidget
from SiliconClosure.desktop.project_wizard import NewProjectWizard
from SiliconClosure.desktop.theme import DARK_QSS, LIGHT_QSS
from SiliconClosure.reporting.exporter import export_all_formats
from SiliconClosure.runtime.manager import RuntimeManager, detect_system_resources
from SiliconClosure.timing.feasibility import EvaluationPolicy, evaluate_candidate
from SiliconClosure.timing.path_browser import load_cell_coords, parse_detailed_paths
from SiliconClosure.verification.checker import correlate_with_commercial, import_commercial_report, summarize_verification
from SiliconClosure.visualization.def_parser import load_layout_from_coords_csv, load_layout_from_def


def _find_bundled_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parents[2]


class _ProbeWorker(QThread):
    done = Signal(object, object)

    def __init__(self, runtime: RuntimeManager, parent=None) -> None:
        super().__init__(parent)
        self.runtime = runtime

    def run(self) -> None:
        res = detect_system_resources()
        health = self.runtime.probe(deep=True)
        self.done.emit(res, health)


class _FlowWorker(QThread):
    log_line = Signal(str)
    finished_run = Signal(dict)

    def __init__(
        self,
        *,
        runtime: RuntimeManager,
        store: ProjectStore,
        project: Dict[str, Any],
        stop_after: Optional[str] = None,
        label: str = "gui",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.runtime = runtime
        self.store = store
        self.project = project
        self.stop_after = stop_after
        self.label = label

    def run(self) -> None:
        cfg = self.project.get("config") or {}
        rtl_files = [Path(p) for p in cfg.get("input_files", []) if p.lower().endswith((".v", ".sv", ".vh", ".svh"))]
        sdc_candidates = [Path(p) for p in cfg.get("input_files", []) if p.lower().endswith(".sdc")]
        sdc_file = sdc_candidates[0] if sdc_candidates else None
        params = {
            "CORE_UTILIZATION": cfg.get("core_utilization", 45),
            "PLACE_DENSITY": cfg.get("place_density", 0.65),
            "TNS_END_PERCENT": 100,
            "ABC_AREA": 0,
        }
        if cfg.get("DIE_AREA") and cfg.get("CORE_AREA"):
            params["DIE_AREA"] = cfg["DIE_AREA"]
            params["CORE_AREA"] = cfg["CORE_AREA"]
        pol = EvaluationPolicy(
            max_die_area_growth_pct=float(cfg.get("max_area_growth_pct", 2.0)),
            fixed_footprint=bool(cfg.get("fixed_footprint", False)),
            require_spef=bool(cfg.get("require_spef", False)),
            require_zero_unconstrained=bool(cfg.get("require_zero_unconstrained", False)),
        )
        res = execute_rtl_to_gds(
            runtime=self.runtime,
            store=self.store,
            project_id=self.project["project_id"],
            design=self.project["top_module"],
            rtl_files=rtl_files,
            sdc_file=sdc_file,
            platform=self.project["platform"],
            clock_period_ns=float(self.project["clock_period_ns"]),
            params=params,
            label=self.label,
            stop_after=self.stop_after,
            on_line=self.log_line.emit,
            policy=pol,
        )
        self.finished_run.emit(res)


class SiliconClosureMainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.app_root = _find_bundled_root()
        self.setWindowTitle(f"{__app_name__} — {__version_label__}")
        self.resize(1440, 900)
        self.dark_theme = True

        self.store = ProjectStore()
        self.runtime = RuntimeManager()
        self.active_project: Optional[Dict[str, Any]] = None
        self.active_metrics: Optional[Dict[str, Any]] = None
        self.active_baseline: Optional[Dict[str, Any]] = None
        self.active_run_dir: Optional[Path] = None
        self.active_paths = []
        self._flow_worker: Optional[_FlowWorker] = None
        self._probe_worker: Optional[_ProbeWorker] = None
        self._last_health_dict: Dict[str, Any] = {}

        self._build_menus_and_toolbar()
        self._build_central_workspace()
        self._build_docks()
        self._apply_theme()
        self._populate_explorer()
        self._start_runtime_probe()

        # Load historical read-only reference automatically if present (clearly labeled!)
        self._log("INFO", f"Started {__app_name__} {__version_label__}. Open-source pre-silicon workstation (not commercial signoff).")
        self.statusBar().showMessage("Ready — probing local EDA runtime...")

    # ------------------------------------------------------------------ UI setup
    def _build_menus_and_toolbar(self) -> None:
        mb = self.menuBar()
        m_file = mb.addMenu("&File")
        a_new = self._act("New Project...", self._new_project, "Ctrl+N")
        a_open_m = self._act("Open metrics.json...", self._open_metrics_file, "Ctrl+O")
        a_open_def = self._act("Open Layout (.def / cell_coords.csv)...", self._open_layout_file)
        a_export = self._act("Export Reports (HTML/PDF/CSV/JSON/XLSX)...", self._export_reports, "Ctrl+E")
        a_exit = self._act("Exit", self.close, "Ctrl+Q")
        m_file.addActions([a_new, a_open_m, a_open_def, a_export, a_exit])

        m_edit = mb.addMenu("&Edit")
        m_edit.addAction(self._act("Clear Logs", lambda: self.log_view.clear()))

        m_view = mb.addMenu("&View")
        m_view.addAction(self._act("Toggle Dark / Light Theme", self._toggle_theme, "Ctrl+T"))
        m_view.addAction(self._act("Fit Layout View", lambda: self.layout_viewer.fit_view(), "F"))

        m_design = mb.addMenu("&Design")
        m_design.addAction(self._act("Import RTL / SDC Wizard...", self._new_project))

        m_floor = mb.addMenu("&Floorplan")
        m_floor.addAction(self._act("Run Floorplan Stage", lambda: self._run_flow("floorplan", "floorplan")))

        m_place = mb.addMenu("&Placement")
        m_place.addAction(self._act("Run Placement Stage", lambda: self._run_flow("place", "place")))

        m_pwr = mb.addMenu("&Power")
        m_pwr.addAction(self._act("Inspect Power Estimates", lambda: self.tabs.setCurrentIndex(4)))

        m_clk = mb.addMenu("&Clock")
        m_clk.addAction(self._act("Run CTS Stage", lambda: self._run_flow("cts", "cts")))

        m_rt = mb.addMenu("&Routing")
        m_rt.addAction(self._act("Run Global Routing (GRT)", lambda: self._run_flow("grt", "grt")))
        m_rt.addAction(self._act("Run Detailed Routing (DRT)", lambda: self._run_flow("route", "route")))

        m_sta = mb.addMenu("&Timing")
        m_sta.addAction(self._act("Timing & Path Browser", lambda: self.tabs.setCurrentIndex(1)))

        m_opt = mb.addMenu("&Optimization")
        m_opt.addAction(self._act("Optimization & Pareto", lambda: self.tabs.setCurrentIndex(3)))

        m_ver = mb.addMenu("&Verification")
        m_ver.addAction(self._act("Import Commercial Report...", self._import_commercial_report))

        m_rep = mb.addMenu("&Reports")
        m_rep.addAction(a_export)

        m_tools = mb.addMenu("&Tools")
        m_tools.addAction(self._act("Re-Probe EDA Runtime", self._start_runtime_probe))

        m_set = mb.addMenu("&Settings")
        m_set.addAction(self._act("Switch Theme (Dark/Light)", self._toggle_theme))

        m_help = mb.addMenu("&Help")
        m_help.addAction(self._act("About SiliconClosure Studio", self._show_about))

        tb = QToolBar("Main Toolbar")
        tb.setMovable(False)
        self.addToolBar(tb)
        tb.addAction(self._act("New Project", self._new_project))
        tb.addAction(self._act("Open Metrics", self._open_metrics_file))
        tb.addAction(self._act("Open Layout", self._open_layout_file))
        tb.addSeparator()
        tb.addAction(self._act("Synth", lambda: self._run_flow("synth", "synth")))
        tb.addAction(self._act("Floorplan", lambda: self._run_flow("floorplan", "floorplan")))
        tb.addAction(self._act("Place", lambda: self._run_flow("place", "place")))
        tb.addAction(self._act("CTS", lambda: self._run_flow("cts", "cts")))
        tb.addAction(self._act("Global Route", lambda: self._run_flow("grt", "grt")))
        tb.addAction(self._act("Route", lambda: self._run_flow("route", "route")))
        tb.addAction(self._act("Full RTL→GDS", lambda: self._run_flow(None, "full")))
        tb.addSeparator()
        tb.addAction(self._act("Cancel", self._cancel_active))
        tb.addAction(self._act("Export", self._export_reports))
        tb.addAction(self._act("Theme", self._toggle_theme))

    def _act(self, label: str, slot, shortcut: Optional[str] = None) -> QAction:
        a = QAction(label, self)
        a.triggered.connect(slot)
        if shortcut:
            a.setShortcut(QKeySequence(shortcut))
        return a

    def _build_central_workspace(self) -> None:
        self.tabs = QTabWidget()

        # Tab 1: Interactive Layout Viewer
        self.layout_viewer = LayoutViewerWidget(self)
        self.layout_viewer.cell_selected.connect(self._show_selected_object)
        self.tabs.addTab(self.layout_viewer, "Layout Viewer")

        # Tab 2: Timing & Path Browser
        t_tab = QWidget()
        tl = QVBoxLayout(t_tab)
        self.lbl_timing_kpi = QLabel("No metrics loaded yet.")
        self.lbl_timing_kpi.setStyleSheet("font-weight:bold; padding:6px; color:#58a6ff;")
        tl.addWidget(self.lbl_timing_kpi)
        self.tbl_paths = QTableWidget(0, 7)
        self.tbl_paths.setHorizontalHeaderLabels(["Startpoint", "Endpoint", "Group", "Slack (ns)", "Stages", "Cell Dly", "Net Dly"])
        self.tbl_paths.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_paths.itemSelectionChanged.connect(self._on_path_selected)
        tl.addWidget(self.tbl_paths)
        self.tbl_steps = QTableWidget(0, 6)
        self.tbl_steps.setHorizontalHeaderLabels(["Pin", "Cell / Net", "Fanout", "Slew (ns)", "Incr (ns)", "Cum (ns)"])
        self.tbl_steps.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_steps.setMaximumHeight(220)
        tl.addWidget(self.tbl_steps)
        self.tabs.addTab(t_tab, "Timing & Paths")

        # Tab 3: Congestion & Routing
        c_tab = QWidget()
        cl = QVBoxLayout(c_tab)
        self.lbl_cong = QLabel("No routing/congestion data loaded.")
        cl.addWidget(self.lbl_cong)
        self.tbl_cong = QTableWidget(0, 6)
        self.tbl_cong.setHorizontalHeaderLabels(["Layer", "Dir", "Resource", "Demand", "Usage %", "Overflow"])
        self.tbl_cong.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        cl.addWidget(self.tbl_cong)
        self.tabs.addTab(c_tab, "Congestion & Routing")

        # Tab 4: Optimization & Pareto / Comparison
        o_tab = QWidget()
        ol = QVBoxLayout(o_tab)
        self.lbl_opt = QLabel("Strict acceptance policy: setup/hold WNS >= 0, TNS = 0, 0 DRC, max 2.0% die-area growth default.")
        ol.addWidget(self.lbl_opt)
        self.tbl_metrics = QTableWidget(0, 3)
        self.tbl_metrics.setHorizontalHeaderLabels(["Metric", "Current Run", "Baseline / Status"])
        self.tbl_metrics.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        ol.addWidget(self.tbl_metrics)
        self.tabs.addTab(o_tab, "PPA & Feasibility")

        # Tab 5: Verification & Commercial Correlation
        v_tab = QWidget()
        vl = QVBoxLayout(v_tab)
        self.lbl_pwr_disc = QLabel("Power classification: UNAVAILABLE")
        vl.addWidget(self.lbl_pwr_disc)
        self.tbl_ver = QTableWidget(0, 3)
        self.tbl_ver.setHorizontalHeaderLabels(["Check", "Status", "Value / Note"])
        self.tbl_ver.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        vl.addWidget(self.tbl_ver)
        btn_corr = QPushButton("Import Commercial EDA Report (Innovus / Tempus / PrimeTime / Calibre)...")
        btn_corr.clicked.connect(self._import_commercial_report)
        vl.addWidget(btn_corr)
        self.tabs.addTab(v_tab, "Verification & Correlation")

        # Tab 6: Runtime & Diagnostics
        r_tab = QWidget()
        rl = QVBoxLayout(r_tab)
        self.txt_runtime = QTextEdit()
        self.txt_runtime.setReadOnly(True)
        btn_probe = QPushButton("Re-Run Runtime Health Check")
        btn_probe.clicked.connect(self._start_runtime_probe)
        rl.addWidget(self.txt_runtime)
        rl.addWidget(btn_probe)
        self.tabs.addTab(r_tab, "Runtime & Diagnostics")

        self.setCentralWidget(self.tabs)

    def _build_docks(self) -> None:
        # Left Dock: Project Explorer & Historical References
        d_left = QDockWidget("Project Explorer", self)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("Projects / Runs / References")
        self.tree.itemDoubleClicked.connect(self._on_tree_double_click)
        d_left.setWidget(self.tree)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, d_left)

        # Right Dock: Properties & Recommendations
        d_right = QDockWidget("Properties & Recommendations", self)
        rw = QWidget()
        rl = QVBoxLayout(rw)
        self.props_text = QTextEdit()
        self.props_text.setReadOnly(True)
        self.props_text.setPlaceholderText("Select a cell in the Layout Viewer or load a project/run.")
        rl.addWidget(QLabel("Selected Object / Run Summary:"))
        rl.addWidget(self.props_text, 2)
        self.rec_text = QTextEdit()
        self.rec_text.setReadOnly(True)
        rl.addWidget(QLabel("Diagnostics & Recommendations:"))
        rl.addWidget(self.rec_text, 1)
        d_right.setWidget(rw)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, d_right)

        # Bottom Dock: Execution Logs & Console
        d_bot = QDockWidget("Execution Logs & Command Console", self)
        bw = QWidget()
        bl = QVBoxLayout(bw)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        bl.addWidget(self.progress)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(4000)
        bl.addWidget(self.log_view)
        cmd_row = QHBoxLayout()
        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("Console command (e.g. doctor, fit, help)...")
        self.cmd_input.returnPressed.connect(self._run_console_cmd)
        btn_run_cmd = QPushButton("Run")
        btn_run_cmd.clicked.connect(self._run_console_cmd)
        cmd_row.addWidget(self.cmd_input)
        cmd_row.addWidget(btn_run_cmd)
        bl.addLayout(cmd_row)
        d_bot.setWidget(bw)
        d_bot.setMinimumHeight(180)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, d_bot)

    # ------------------------------------------------------------------ Actions
    def _apply_theme(self) -> None:
        self.setStyleSheet(DARK_QSS if self.dark_theme else LIGHT_QSS)

    def _toggle_theme(self) -> None:
        self.dark_theme = not self.dark_theme
        self._apply_theme()

    def _log(self, level: str, msg: str) -> None:
        self.log_view.appendPlainText(f"[{level}] {msg}")

    def _populate_explorer(self) -> None:
        self.tree.clear()
        proj_root = QTreeWidgetItem(self.tree, ["My SQLite Projects"])
        for p in self.store.list_projects():
            p_item = QTreeWidgetItem(proj_root, [f"{p['name']} ({p['top_module']} / {p['platform']})"])
            p_item.setData(0, Qt.ItemDataRole.UserRole, {"kind": "project", "data": p})
            for r in self.store.list_runs(p["project_id"]):
                st = (r.get("stage") or "finish").upper()
                if r["status"] != "ok":
                    tag = f"{st} {r['status'].upper()}"
                elif st == "FINISH":
                    tag = "CLOSED" if r["timing_closed"] else "UNCLOSED"
                else:
                    tag = f"{st} OK"
                r_item = QTreeWidgetItem(p_item, [f"[{tag}] {r['run_id']}"])
                r_item.setData(0, Qt.ItemDataRole.UserRole, {"kind": "run", "data": r})

        ref_root = QTreeWidgetItem(self.tree, ["Historical References (Read-Only)"])
        ref_candidates = [
            ("pipelined_alu8 (10 ns, sky130hd)", self.app_root / "verified_outputs/stage1_alu8/metrics.json", self.app_root / "verified_outputs/layouts/stage1_alu8_gds_klayout.png"),
            ("simd_mac_engine baseline (6.5 ns)", self.app_root / "verified_outputs/stage2_simd_mac/baseline_metrics.json", self.app_root / "verified_outputs/layouts/simd_baseline_gds_klayout.png"),
            ("simd_mac_engine iter04_gaussian (+49.3% die)", self.app_root / "verified_outputs/stage2_simd_mac/best_metrics.json", self.app_root / "verified_outputs/layouts/simd_optimized_gds_klayout.png"),
        ]
        for label, m_path, img_path in ref_candidates:
            if m_path.is_file():
                it = QTreeWidgetItem(ref_root, [label])
                it.setData(0, Qt.ItemDataRole.UserRole, {"kind": "ref", "metrics": m_path, "image": img_path})
        self.tree.expandAll()

    def _on_tree_double_click(self, item: QTreeWidgetItem, _col: int) -> None:
        meta = item.data(0, Qt.ItemDataRole.UserRole)
        if not meta:
            return
        if meta["kind"] == "project":
            self.active_project = meta["data"]
            self._log("INFO", f"Active project: {self.active_project['name']} ({self.active_project['root_dir']})")
            self.props_text.setPlainText(json.dumps(self.active_project, indent=2))
        elif meta["kind"] == "run":
            r = meta["data"]
            self.active_run_dir = Path(r["run_dir"])
            self._load_metrics_dict(r["metrics"], is_reference=False)
            self._try_load_layout_in_dir(self.active_run_dir / "outputs")
        elif meta["kind"] == "ref":
            m_path: Path = meta["metrics"]
            img_path: Path = meta["image"]
            data = json.loads(m_path.read_text(encoding="utf-8"))
            self.active_run_dir = m_path.parent
            if "best_metrics" in m_path.name:
                b_path = m_path.parent / "baseline_metrics.json"
                self.active_baseline = json.loads(b_path.read_text(encoding="utf-8")) if b_path.is_file() else None
            else:
                self.active_baseline = None
            self._load_metrics_dict(data, is_reference=True)
            if img_path.is_file():
                self.layout_viewer.load_image(img_path, caption=f"[HISTORICAL REFERENCE] {img_path.name}")

    def _start_runtime_probe(self) -> None:
        self.statusBar().showMessage("Probing local EDA runtime...")
        self._probe_worker = _ProbeWorker(self.runtime, self)
        self._probe_worker.done.connect(self._on_probe_done)
        self._probe_worker.start()

    def _on_probe_done(self, res, health) -> None:
        self._last_health_dict = health.to_dict()
        lines = [
            f"=== Host System Resources ===",
            f"OS          : {res.os_name}",
            f"CPUs        : {res.cpu_count} (recommended threads: {res.recommended_threads})",
            f"RAM         : {res.ram_total_gb:.2f} GB total / {res.ram_avail_gb:.2f} GB available",
            f"Disk Free   : {res.disk_free_gb:.1f} GB",
            f"HW Profile  : {res.profile_name}",
            f"Capacity    : {res.max_recommended_design}",
            "",
            f"=== Local EDA Runtime Health ===",
            f"Backend     : {health.backend} ({'AVAILABLE' if health.available else 'UNAVAILABLE'})",
            f"Docker Img  : {health.docker_image or 'N/A'}",
            f"Docker RAM  : {health.docker_mem_gb or 'N/A'} GB",
            f"OpenROAD    : {health.openroad_version}",
            f"Yosys       : {health.yosys_version}",
            f"KLayout Py  : {'available' if health.klayout_py_available else 'unavailable'}",
            f"kepler-form : {'available' if health.kepler_formal_available else 'unavailable'}",
            f"Icarus V    : {'available' if health.iverilog_available else 'unavailable'}",
            f"Magic / LVS : {'available' if health.magic_available else 'unavailable'} / {'available' if health.netgen_available else 'unavailable'}",
            f"Platforms   : {', '.join(health.platforms) or 'none'}",
            "",
            "=== Warnings / Diagnostics ===",
        ]
        for w in res.warnings + health.diagnostics:
            lines.append(f"- {w}")
        self.txt_runtime.setPlainText("\n".join(lines))
        self.statusBar().showMessage(
            f"Runtime: {health.backend} | OpenROAD: {health.openroad_version} | HW: {res.profile_name}"
        )
        self._log("RUNTIME", f"Backend={health.backend} OpenROAD={health.openroad_version} RAM={res.ram_total_gb:.1f}GB")

    def _new_project(self) -> None:
        plats = self._last_health_dict.get("platforms") or None
        wiz = NewProjectWizard(available_platforms=plats, parent=self)
        if wiz.exec():
            cfg = wiz.result_config
            if not cfg.get("top_module"):
                QMessageBox.warning(self, "Missing Top Module", "Please enter or auto-detect a top module name.")
                return
            in_files = list(cfg.get("rtl_files", []))
            if cfg.get("sdc_file"):
                in_files.append(cfg["sdc_file"])
            proj = self.store.create_project(
                name=cfg["name"],
                top_module=cfg["top_module"],
                platform=cfg["platform"],
                clock_period_ns=cfg["clock_period_ns"],
                mode=cfg["mode"],
                base_dir=cfg["base_dir"],
                config={k: (str(v) if isinstance(v, Path) else v) for k, v in cfg.items() if k not in ("rtl_files", "sdc_file")},
                input_files=in_files,
            )
            self.active_project = proj
            self._populate_explorer()
            self._log("PROJECT", f"Created isolated project '{proj['name']}' -> {proj['root_dir']}")
            self.props_text.setPlainText(json.dumps(proj, indent=2))

    def _run_flow(self, stop_after: Optional[str], label: str) -> None:
        if not self.active_project:
            QMessageBox.information(self, "No Active Project", "Create or double-click a project in Project Explorer first.")
            return
        if self._flow_worker and self._flow_worker.isRunning():
            QMessageBox.warning(self, "Job Active", "An EDA job is already running. Cancel it first or wait.")
            return
        self.progress.setRange(0, 0)  # indeterminate busy bar
        self._log("RUN", f"Starting stage='{stop_after or 'finish'}' for {self.active_project['top_module']} ({self.active_project['platform']})...")
        self._flow_worker = _FlowWorker(
            runtime=self.runtime, store=self.store, project=self.active_project,
            stop_after=stop_after, label=label, parent=self,
        )
        self._flow_worker.log_line.connect(lambda s: self._log("EDA", s))
        self._flow_worker.finished_run.connect(self._on_flow_finished)
        self._flow_worker.start()

    def _on_flow_finished(self, res: Dict[str, Any]) -> None:
        self.progress.setRange(0, 100)
        self.progress.setValue(100 if res.get("status") == "ok" else 0)
        self._populate_explorer()
        status = res.get("status")
        ec = res.get("exit_code")
        self._log("RUN", f"Finished status={status} exit_code={ec} elapsed={res.get('elapsed_s')}s")
        if status == "ok":
            self.active_run_dir = Path(res["run_dir"])
            self._load_metrics_dict(res["metrics"], is_reference=False)
            self._try_load_layout_in_dir(self.active_run_dir / "outputs")
        else:
            if res.get("error_code") == "PDN-0185" and self.active_project:
                ans = QMessageBox.question(
                    self,
                    "Tiny Design PDN Constraint (PDN-0185)",
                    f"{res.get('diagnostic_hint')}\n\n"
                    "Retry this stage explicitly using a PDN-safe floorplan "
                    "(DIE_AREA='0 0 56 56', CORE_AREA='6 6 50 50')?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if ans == QMessageBox.StandardButton.Yes:
                    self.active_project.setdefault("config", {})["DIE_AREA"] = "0 0 56 56"
                    self.active_project["config"]["CORE_AREA"] = "6 6 50 50"
                    self._log("INFO", "Retrying with explicit PDN-safe floorplan DIE_AREA='0 0 56 56', CORE_AREA='6 6 50 50'.")
                    self._run_flow(res.get("stage"), str(res.get("stage") or "retry"))
                    return
            detail = res.get("diagnostic_hint") or res.get("error") or res.get("issues") or res.get("schema_errors") or "Execution failed."
            QMessageBox.warning(self, f"Flow {status}", str(detail))

    def _cancel_active(self) -> None:
        if self.runtime.cancel_active():
            self._log("WARN", "Requested cancellation of active EDA process.")
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
        else:
            self._log("INFO", "No active EDA process to cancel.")

    def _open_metrics_file(self) -> None:
        fp, _ = QFileDialog.getOpenFileName(self, "Open metrics.json", str(self.app_root), "JSON (*.json)")
        if fp:
            p = Path(fp)
            data = json.loads(p.read_text(encoding="utf-8"))
            self.active_run_dir = p.parent
            self._load_metrics_dict(data, is_reference=("verified_outputs" in str(p)))

    def _open_layout_file(self) -> None:
        fp, _ = QFileDialog.getOpenFileName(self, "Open DEF or cell_coords.csv", str(self.app_root), "Layout (*.def *.csv);;All Files (*)")
        if not fp:
            return
        p = Path(fp)
        if p.suffix.lower() == ".def":
            data = load_layout_from_def(p)
        else:
            data = load_layout_from_coords_csv(p, p.parent / "sta_summary.rpt")
        self.layout_viewer.load_layout_data(data)
        self.tabs.setCurrentIndex(0)
        self._log("LAYOUT", f"Loaded {len(data.cells)} physical instances from {p.name}")

    def _try_load_layout_in_dir(self, out_dir: Path) -> None:
        csv_p = out_dir / "sta_reports" / "cell_coords.csv"
        sum_p = out_dir / "sta_reports" / "sta_summary.rpt"
        if not sum_p.is_file():
            sum_p = out_dir / "sta_reports" / "stage_summary.rpt"
        def_p = out_dir / "6_final.def"
        if csv_p.is_file():
            self.layout_viewer.load_layout_data(load_layout_from_coords_csv(csv_p, sum_p))
        elif def_p.is_file():
            self.layout_viewer.load_layout_data(load_layout_from_def(def_p))

    def _fmt_na(self, val: Any, suffix: str = "") -> str:
        if val is None or val == "":
            return "N/A"
        return f"{val}{suffix}"

    def _load_metrics_dict(self, m: Dict[str, Any], *, is_reference: bool) -> None:
        self.active_metrics = m
        tag = "[HISTORICAL REFERENCE] " if is_reference else ""
        stage = str(m.get("stage") or "finish")
        t = m.get("timing") or {}
        a = m.get("area") or {}
        p = m.get("power") or {}
        r = m.get("routing") or {}
        c = m.get("congestion") or {}
        s = m.get("synthesis") or {}
        if stage == "finish":
            fe = evaluate_candidate(m, baseline=self.active_baseline, policy=EvaluationPolicy(require_tns_and_endpoints=False))
            status_summary = f"CLOSED: {fe['timing_closed']}"
        else:
            fe = m.get("feasibility") or {
                "execution_completed": True,
                "stage_completed": True,
                "physically_feasible": False,
                "timing_closed": False,
                "verification_completed": False,
                "warnings": [],
            }
            status_summary = f"STAGE '{stage}' COMPLETE (not final signoff)"

        self.lbl_timing_kpi.setText(
            f"{tag}{m.get('design')} ({m.get('run_id')} | stage={stage})  |  "
            f"Setup WNS: {self._fmt_na(t.get('wns_setup_ns'), ' ns')}  |  "
            f"Setup TNS: {self._fmt_na(t.get('tns_setup_ns'), ' ns')}  |  "
            f"Hold WNS: {self._fmt_na(t.get('wns_hold_ns'), ' ns')}  |  "
            f"Fmax: {self._fmt_na(t.get('achieved_fmax_mhz'), ' MHz')}  |  {status_summary}"
        )

        # Populate paths (detailed from raw setup_paths.rpt if present, else summary JSON)
        self.active_paths = []
        raw_rpt = (self.active_run_dir / "outputs" / "sta_reports" / "setup_paths.rpt") if self.active_run_dir else None
        if not (raw_rpt and raw_rpt.is_file()) and self.active_run_dir:
            cand = self.active_run_dir / "sta_reports" / "setup_paths.rpt"
            if not cand.is_file():
                cand = self.active_run_dir / "best_sta_reports" / "setup_paths.rpt"
            raw_rpt = cand if cand.is_file() else None
        coords = load_cell_coords(raw_rpt.parent / "cell_coords.csv") if raw_rpt else {}
        if raw_rpt and raw_rpt.is_file():
            self.active_paths = parse_detailed_paths(raw_rpt.read_text(encoding="utf-8", errors="replace"), coords=coords)

        self.tbl_paths.setRowCount(0)
        rows = self.active_paths if self.active_paths else (m.get("critical_paths_setup") or [])
        for row_idx, item in enumerate(rows):
            self.tbl_paths.insertRow(row_idx)
            is_obj = hasattr(item, "startpoint")
            sp = item.startpoint if is_obj else item.get("startpoint", "")
            ep = item.endpoint if is_obj else item.get("endpoint", "")
            pg = item.path_group if is_obj else item.get("path_group", "")
            sl = item.slack_ns if is_obj else item.get("slack_ns")
            st = item.logic_stages if is_obj else item.get("logic_stages", "")
            cd = item.cell_delay_ns if is_obj else "N/A"
            nd = item.net_delay_ns if is_obj else "N/A"
            vals = [str(sp), str(ep), str(pg), str(sl), str(st), str(cd), str(nd)]
            for ci, v in enumerate(vals):
                tw = QTableWidgetItem(v)
                if ci == 3 and isinstance(sl, (int, float)):
                    tw.setForeground(QColor("#f85149" if sl < 0 else "#3fb950"))
                self.tbl_paths.setItem(row_idx, ci, tw)

        # Congestion table
        layers = c.get("layers") or []
        self.lbl_cong.setText(
            f"{tag}Stage: {stage}  |  Total Overflow: {self._fmt_na(c.get('total_overflow'))}  |  "
            f"Peak Usage: {self._fmt_na(c.get('max_layer_usage_pct'), '%')}  |  "
            f"Global WL: {self._fmt_na(c.get('global_wirelength_um'), ' µm')}  |  "
            f"Detailed WL: {self._fmt_na(r.get('detailed_wirelength_um'), ' µm')}  |  "
            f"Vias: {self._fmt_na(r.get('total_vias'))}  |  DRT DRC: {self._fmt_na(r.get('drt_violations'))}"
        )
        self.tbl_cong.setRowCount(0)
        for i, ly in enumerate(layers):
            self.tbl_cong.insertRow(i)
            for ci, v in enumerate([ly.get("layer"), ly.get("dir", ""), ly.get("resource"), ly.get("demand"), f"{ly.get('usage_pct')}%", ly.get("overflow_total")]):
                self.tbl_cong.setItem(i, ci, QTableWidgetItem(str(v)))

        # PPA & Feasibility table (strict N/A for unavailable downstream metrics!)
        self.tbl_metrics.setRowCount(0)
        b_area = (self.active_baseline or {}).get("area") or {}
        b_pwr = (self.active_baseline or {}).get("power") or {}
        kv_rows = [
            ("Stage", stage, "Independent stage execution"),
            ("Stage Completed", str(fe.get("stage_completed", fe.get("execution_completed", False))), "Stage-specific validation"),
            ("Execution Completed", str(fe.get("execution_completed", False)), "Separate gate"),
            ("Physically Feasible", str(fe.get("physically_feasible", False)) if stage == "finish" else "N/A (finish stage only)", "DRC/antenna/hold/legality"),
            ("Timing Closed", str(fe.get("timing_closed", False)) if stage == "finish" else "N/A (finish stage only)", "WNS>=0, TNS=0, 0 endpoints"),
            ("Verification Completed", str(fe.get("verification_completed", False)) if stage == "finish" else "N/A (finish stage only)", "Mandatory checks"),
            ("Signoff Qualification", "UNAVAILABLE", "Open-source pre-silicon flow"),
            ("Logic Cell Count", self._fmt_na(s.get("cell_count")), "Yosys / OpenDB"),
            ("Flip-Flop Count", self._fmt_na(s.get("flip_flop_count")), "Yosys / OpenDB"),
            ("Die Area (µm²)", self._fmt_na(a.get("die_area_um2")), self._fmt_na(b_area.get("die_area_um2"))),
            ("Core Area (µm²)", self._fmt_na(a.get("core_area_um2")), self._fmt_na(b_area.get("core_area_um2"))),
            ("Std-Cell Area (µm²)", self._fmt_na(a.get("design_area_um2") if a.get("design_area_um2") is not None else s.get("chip_area_um2")), self._fmt_na(b_area.get("design_area_um2"))),
            ("Utilization (%)", self._fmt_na(a.get("utilization_pct")), self._fmt_na(b_area.get("utilization_pct"))),
            ("Est. Total Power (W)*", self._fmt_na(p.get("total_power_w")), self._fmt_na(b_pwr.get("total_power_w"))),
            ("Policy Warnings", "; ".join(fe.get("warnings") or []) or "None", "Max 2.0% area default"),
        ]
        for i, (k, v, ref) in enumerate(kv_rows):
            self.tbl_metrics.insertRow(i)
            self.tbl_metrics.setItem(i, 0, QTableWidgetItem(k))
            self.tbl_metrics.setItem(i, 1, QTableWidgetItem(v))
            self.tbl_metrics.setItem(i, 2, QTableWidgetItem(ref))

        # Verification tab
        ver = summarize_verification(m, runtime_health=self._last_health_dict)
        self.lbl_pwr_disc.setText(ver["power_disclaimer"])
        self.tbl_ver.setRowCount(0)
        for i, ch in enumerate(ver["checks"]):
            self.tbl_ver.insertRow(i)
            self.tbl_ver.setItem(i, 0, QTableWidgetItem(ch["check"]))
            st_item = QTableWidgetItem(str(ch["status"]))
            if ch["status"] == "PASS":
                st_item.setForeground(QColor("#3fb950"))
            elif ch["status"] == "FAIL":
                st_item.setForeground(QColor("#f85149"))
            else:
                st_item.setForeground(QColor("#d29922"))
            self.tbl_ver.setItem(i, 1, st_item)
            self.tbl_ver.setItem(i, 2, QTableWidgetItem(self._fmt_na(ch["value"])))

        self.rec_text.setPlainText("\n".join(f"• {d}" for d in (m.get("diagnostics") or [])) or "No diagnostics recorded.")

    def _on_path_selected(self) -> None:
        sel = self.tbl_paths.selectionModel().selectedRows()
        if not sel or not self.active_paths:
            return
        idx = sel[0].row()
        if idx >= len(self.active_paths):
            return
        path = self.active_paths[idx]
        self.tbl_steps.setRowCount(0)
        insts: List[str] = []
        for i, st in enumerate(path.steps):
            self.tbl_steps.insertRow(i)
            for ci, v in enumerate([st.pin, st.cell_or_net, st.fanout, st.slew_ns, st.incr_delay_ns, st.cum_delay_ns]):
                self.tbl_steps.setItem(i, ci, QTableWidgetItem("" if v is None else str(v)))
            if "/" in st.pin and st.cell_or_net != "net":
                insts.append(st.pin.split("/")[0])
        matched = self.layout_viewer.highlight_instances(insts)
        if matched:
            self._log("XPROBE", f"Highlighted {matched} cells on selected path in Layout Viewer.")

    def _show_selected_object(self, info: Dict[str, Any]) -> None:
        self.props_text.setPlainText(json.dumps(info, indent=2))

    def _import_commercial_report(self) -> None:
        if not self.active_metrics:
            QMessageBox.information(self, "No Active Run", "Load an open-source run metrics.json first.")
            return
        fp, _ = QFileDialog.getOpenFileName(self, "Import Commercial Report", "", "Reports (*.json *.rpt *.txt)")
        if not fp:
            return
        try:
            comm = import_commercial_report(Path(fp), tool_name=Path(fp).stem)
            rows = correlate_with_commercial(self.active_metrics, comm)
            txt = "\n".join(f"{r['metric']:22s} | Open={r['open_source']} | Comm={r['commercial']} | Δ={r['abs_diff']} ({r['rel_diff_pct']}%)" for r in rows)
            QMessageBox.information(self, "Commercial Correlation Result", txt)
            self._log("CORR", f"Correlated against {fp}")
        except Exception as exc:
            QMessageBox.critical(self, "Import Error", str(exc))

    def _export_reports(self) -> None:
        if not self.active_metrics:
            QMessageBox.information(self, "No Metrics", "Load or execute a run before exporting reports.")
            return
        out_dir = QFileDialog.getExistingDirectory(self, "Select Report Export Folder")
        if not out_dir:
            return
        files = export_all_formats(
            self.active_metrics,
            Path(out_dir),
            prefix=f"{self.active_metrics.get('design', 'design')}_{self.active_metrics.get('run_id', 'run')}",
            baseline_metrics=self.active_baseline,
        )
        msg = "\n".join(f"{k.upper()}: {v}" for k, v in files.items())
        self._log("EXPORT", f"Exported {len(files)} report formats to {out_dir}")
        QMessageBox.information(self, "Reports Exported", msg)

    def _run_console_cmd(self) -> None:
        cmd = self.cmd_input.text().strip()
        self.cmd_input.clear()
        if not cmd:
            return
        self._log("CMD", f"> {cmd}")
        low = cmd.lower()
        if low == "doctor":
            self._start_runtime_probe()
        elif low == "fit":
            self.layout_viewer.fit_view()
        elif low == "clear":
            self.log_view.clear()
        elif low == "help":
            self._log("INFO", "Commands: doctor, fit, clear, help (full Tcl flows execute via Toolbar / Run).")
        else:
            self._log("WARN", f"Unknown console command '{cmd}'. Type 'help'.")

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            f"About {__app_name__}",
            f"<h3>{__app_name__} {__version_label__}</h3>"
            "<p>AI-Assisted Physical Design and Timing Closure Workstation</p>"
            "<p>Author: Saicharan | License: MIT</p>"
            "<p>Uses open-source EDA engines (Yosys, OpenROAD, OpenSTA). "
            "Pre-silicon open-source PDK flow; NOT foundry-qualified commercial signoff. "
            "Power figures are estimates unless measured silicon data is supplied.</p>",
        )

    def closeEvent(self, event) -> None:  # type: ignore[override]
        if self._probe_worker and self._probe_worker.isRunning():
            self._probe_worker.wait(3000)
        if self._flow_worker and self._flow_worker.isRunning():
            self.runtime.cancel_active()
            self._flow_worker.wait(3000)
        event.accept()
