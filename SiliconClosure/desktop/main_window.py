# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/main_window.py — SiliconClosure Studio 5.0 Engineering Edition.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QAction, QColor, QKeySequence
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDockWidget,
    QDoubleSpinBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QSplitter,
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
from SiliconClosure.desktop.dialogs import (
    ArtifactsBrowserDialog,
    MplChartWidget,
    SettingsDialog,
    ToolInfoDialog,
)
from SiliconClosure.desktop.layout_viewer import LayoutViewerWidget
from SiliconClosure.desktop.project_wizard import NewProjectWizard
from SiliconClosure.desktop.theme import DARK_QSS, LIGHT_QSS
from SiliconClosure.optimization.workspace_runner import run_real_optimization
from SiliconClosure.reporting.exporter import export_all_formats
from SiliconClosure.runtime.manager import RuntimeManager, detect_system_resources
from SiliconClosure.settings.manager import SettingsManager
from SiliconClosure.timing.feasibility import EvaluationPolicy, evaluate_candidate
from SiliconClosure.timing.path_browser import load_cell_coords, parse_detailed_paths
from SiliconClosure.verification.checker import correlate_with_commercial, import_commercial_report, summarize_verification
from SiliconClosure.verification.runner import render_gds_preview_png, run_integrated_verification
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
        settings_params: Dict[str, Any],
        policy: EvaluationPolicy,
        stop_after: Optional[str] = None,
        label: str = "gui",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.runtime = runtime
        self.store = store
        self.project = project
        self.settings_params = settings_params
        self.policy = policy
        self.stop_after = stop_after
        self.label = label

    def run(self) -> None:
        cfg = self.project.get("config") or {}
        rtl_files = [Path(p) for p in cfg.get("input_files", []) if p.lower().endswith((".v", ".sv", ".vh", ".svh"))]
        sdc_candidates = [Path(p) for p in cfg.get("input_files", []) if p.lower().endswith(".sdc")]
        sdc_file = sdc_candidates[0] if sdc_candidates else None
        params = dict(self.settings_params)
        params.update({
            "CORE_UTILIZATION": cfg.get("core_utilization", params.get("CORE_UTILIZATION", 45)),
            "PLACE_DENSITY": cfg.get("place_density", params.get("PLACE_DENSITY", 0.65)),
        })
        if cfg.get("DIE_AREA") and cfg.get("CORE_AREA"):
            params["DIE_AREA"] = cfg["DIE_AREA"]
            params["CORE_AREA"] = cfg["CORE_AREA"]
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
            policy=self.policy,
        )
        self.finished_run.emit(res)


class _OptWorker(QThread):
    log_line = Signal(str)
    trial_done = Signal(dict)
    finished_opt = Signal(dict)

    def __init__(
        self,
        *,
        runtime: RuntimeManager,
        store: ProjectStore,
        project: Dict[str, Any],
        base_params: Dict[str, Any],
        iterations: int,
        objective: str,
        max_area_growth: float,
        max_stdcell_area_growth: float,
        max_power_growth: Optional[float],
        fixed_footprint: bool,
        pause_event: threading.Event,
        cancel_flag: threading.Event,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.runtime = runtime
        self.store = store
        self.project = project
        self.base_params = base_params
        self.iterations = iterations
        self.objective = objective
        self.max_area_growth = max_area_growth
        self.max_stdcell_area_growth = max_stdcell_area_growth
        self.max_power_growth = max_power_growth
        self.fixed_footprint = fixed_footprint
        self.pause_event = pause_event
        self.cancel_flag = cancel_flag

    def run(self) -> None:
        cfg = self.project.get("config") or {}
        rtl = [Path(p) for p in cfg.get("input_files", []) if p.lower().endswith((".v", ".sv", ".vh", ".svh"))]
        sdcs = [Path(p) for p in cfg.get("input_files", []) if p.lower().endswith(".sdc")]
        res = run_real_optimization(
            runtime=self.runtime,
            store=self.store,
            project_id=self.project["project_id"],
            design=self.project["top_module"],
            rtl_files=rtl,
            sdc_file=sdcs[0] if sdcs else None,
            platform=self.project["platform"],
            clock_period_ns=float(self.project["clock_period_ns"]),
            base_params=self.base_params,
            iterations=self.iterations,
            objective=self.objective,
            max_area_growth_pct=self.max_area_growth,
            max_stdcell_area_growth_pct=self.max_stdcell_area_growth,
            max_power_growth_pct=self.max_power_growth,
            fixed_footprint=self.fixed_footprint,
            pause_event=self.pause_event,
            cancel_flag=self.cancel_flag,
            on_line=self.log_line.emit,
            on_iteration=self.trial_done.emit,
        )
        self.finished_opt.emit(res)


class _VerifyWorker(QThread):
    log_line = Signal(str)
    finished_ver = Signal(dict)

    def __init__(self, *, runtime, run_dir, rtl_files, top_module, platform, metrics, parent=None) -> None:
        super().__init__(parent)
        self.kwargs = dict(
            runtime=runtime, run_dir=run_dir, rtl_files=rtl_files,
            top_module=top_module, platform=platform, metrics=metrics,
            on_line=self.log_line.emit,
        )

    def run(self) -> None:
        self.finished_ver.emit(run_integrated_verification(**self.kwargs))


class _GdsRenderWorker(QThread):
    done = Signal(bool, str)

    def __init__(self, runtime: RuntimeManager, gds_path: Path, out_png: Path, platform: str = "sky130hd", parent=None) -> None:
        super().__init__(parent)
        self.runtime = runtime
        self.gds_path = gds_path
        self.out_png = out_png
        self.platform = platform

    def run(self) -> None:
        ok, msg = render_gds_preview_png(self.runtime, self.gds_path, self.out_png, platform=self.platform)
        self.done.emit(ok, msg)


class SiliconClosureMainWindow(QMainWindow):
    def __init__(self, auto_open_project: Optional[str] = None) -> None:
        super().__init__()
        self.app_root = _find_bundled_root()
        self.settings_mgr = SettingsManager()
        self.dark_theme = self.settings_mgr.settings.theme == "dark"

        self.setWindowTitle(f"{__app_name__} — {__version_label__}")
        self.resize(1380, 820)

        self.store = ProjectStore()
        self.runtime = RuntimeManager(preferred_image=self.settings_mgr.settings.docker_image)
        self.active_project: Optional[Dict[str, Any]] = None
        self.active_metrics: Optional[Dict[str, Any]] = None
        self.active_baseline: Optional[Dict[str, Any]] = None
        self.active_run_dir: Optional[Path] = None
        self.active_paths = []
        self._last_opt_result: Optional[Dict[str, Any]] = None
        self._last_health_dict: Dict[str, Any] = {}
        self._flow_worker: Optional[_FlowWorker] = None
        self._opt_worker: Optional[_OptWorker] = None
        self._ver_worker: Optional[_VerifyWorker] = None
        self._gds_worker: Optional[_GdsRenderWorker] = None
        self._probe_worker: Optional[_ProbeWorker] = None
        self._opt_pause = threading.Event()
        self._opt_cancel = threading.Event()

        self._build_menus_and_toolbar()
        self._build_central_workspace()
        self._build_docks()
        self._apply_theme()
        self._populate_explorer()
        self._start_runtime_probe()

        if auto_open_project:
            self._auto_open_project(auto_open_project)

        self._log("INFO", f"Started {__app_name__} {__version_label__} (threads={self.settings_mgr.settings.cpu_threads}, mode={self.settings_mgr.settings.operating_mode}).")
        self.statusBar().showMessage("Ready — probing local EDA runtime...")

    # ------------------------------------------------------------------ Menus
    def _build_menus_and_toolbar(self) -> None:
        mb = self.menuBar()
        m_file = mb.addMenu("&File")
        a_new = self._act("New Project...", self._new_project, "Ctrl+N")
        a_dup = self._act("Duplicate Active Project...", self._duplicate_project)
        a_open_m = self._act("Open metrics.json...", self._open_metrics_file, "Ctrl+O")
        a_open_def = self._act("Open Layout (.def / cell_coords.csv)...", self._open_layout_file)
        a_art = self._act("Browse Run Artifacts...", self._open_artifacts_browser)
        a_arch = self._act("Export Full Project Archive (.zip)...", self._export_project_zip)
        a_export = self._act("Export Reports (HTML/PDF/CSV/JSON/XLSX/TXT)...", self._export_reports, "Ctrl+E")
        a_exit = self._act("Exit", self.close, "Ctrl+Q")
        m_file.addActions([a_new, a_dup, a_open_m, a_open_def, a_art, a_arch, a_export, a_exit])

        m_edit = mb.addMenu("&Edit")
        m_edit.addAction(self._act("Clear Logs", lambda: self.log_view.clear()))
        m_edit.addAction(self._act("Refresh Project Explorer", self._populate_explorer, "F5"))

        m_view = mb.addMenu("&View")
        m_view.addAction(self._act("Toggle Dark / Light Theme", self._toggle_theme, "Ctrl+T"))
        m_view.addAction(self._act("Fit Layout View", lambda: self.layout_viewer.fit_view(), "F"))
        m_view.addAction(self._act("Layout Viewer", lambda: self.tabs.setCurrentIndex(0)))
        m_view.addAction(self._act("Timing & Paths", lambda: self.tabs.setCurrentIndex(1)))
        m_view.addAction(self._act("Congestion & Routing", lambda: self.tabs.setCurrentIndex(2)))
        m_view.addAction(self._act("Optimization Workspace", lambda: self.tabs.setCurrentIndex(3)))

        m_design = mb.addMenu("&Design")
        m_design.addAction(self._act("New Design Wizard...", self._new_project))
        m_design.addAction(self._act("Run Synthesis Stage", lambda: self._run_flow("synth", "synth")))

        mb.addMenu("&Floorplan").addAction(self._act("Run Floorplan Stage", lambda: self._run_flow("floorplan", "floorplan")))
        mb.addMenu("&Placement").addAction(self._act("Run Placement Stage", lambda: self._run_flow("place", "place")))
        mb.addMenu("&Power").addAction(self._act("Inspect Power Estimates", lambda: self.tabs.setCurrentIndex(4)))
        mb.addMenu("&Clock").addAction(self._act("Run CTS Stage", lambda: self._run_flow("cts", "cts")))

        m_rt = mb.addMenu("&Routing")
        m_rt.addAction(self._act("Run Global Routing (GRT)", lambda: self._run_flow("grt", "grt")))
        m_rt.addAction(self._act("Run Detailed Routing (DRT)", lambda: self._run_flow("route", "route")))
        m_rt.addAction(self._act("Open Congestion & Routing Tab", lambda: self.tabs.setCurrentIndex(2)))

        mb.addMenu("&Timing").addAction(self._act("Timing & Path Browser", lambda: self.tabs.setCurrentIndex(1)))
        m_opt = mb.addMenu("&Optimization")
        m_opt.addAction(self._act("Open Optimization Workspace", lambda: self.tabs.setCurrentIndex(3)))
        m_opt.addAction(self._act("Export Optimization History JSON...", self._export_opt_json))

        m_ver = mb.addMenu("&Verification")
        m_ver.addAction(self._act("Run Integrated Open-Source Verification", self._run_verification))
        m_ver.addAction(self._act("Import Commercial Report...", self._import_commercial_report))

        m_rep = mb.addMenu("&Reports")
        m_rep.addAction(a_export)
        m_rep.addAction(a_art)

        # Expanded Tools menu — every item genuinely wired!
        m_tools = mb.addMenu("&Tools")
        m_tools.addAction(self._act("KLayout GDSII Viewer / Render", self._tool_klayout))
        m_tools.addAction(self._act("OpenROAD GUI (Info / Snapshot)", self._tool_openroad_gui))
        m_tools.addAction(self._act("Yosys Synthesis (Run Stage)", lambda: self._run_flow("synth", "synth")))
        m_tools.addAction(self._act("OpenSTA Timing Analysis View", lambda: self.tabs.setCurrentIndex(1)))
        m_tools.addAction(self._act("Verilog Simulation Check", self._tool_sim_check))
        m_tools.addAction(self._act("Waveform Viewer (GTKWave)", self._tool_waveform))
        m_tools.addAction(self._act("Focus Tcl / Command Console", lambda: self.cmd_input.setFocus()))
        m_tools.addSeparator()
        m_tools.addAction(self._act("EDA Tool Manager", self._tool_manager))
        m_tools.addAction(self._act("PDK Manager", self._pdk_manager))
        m_tools.addAction(self._act("Docker Runtime Manager", self._docker_manager))
        m_tools.addAction(self._act("Runtime Health Check", self._start_runtime_probe))
        m_tools.addAction(self._act("Dependency Diagnostics", self._dep_diagnostics))
        m_tools.addSeparator()
        m_tools.addAction(self._act("Open Project Output Directory", lambda: self._open_dir_safe("outputs")))
        m_tools.addAction(self._act("Open Raw EDA Reports", lambda: self._open_dir_safe("outputs/sta_reports")))
        m_tools.addAction(self._act("Open Execution Logs", lambda: self._open_file_safe("outputs/execution.log")))

        m_set = mb.addMenu("&Settings")
        m_set.addAction(self._act("Preferences...", self._open_settings))
        m_set.addAction(self._act("Toggle Dark / Light Theme", self._toggle_theme))
        m_set.addAction(self._act("Restore Default Settings", self._restore_default_settings))

        mb.addMenu("&Help").addAction(self._act("About SiliconClosure Studio", self._show_about))

        tb = QToolBar("Main Toolbar")
        tb.setMovable(False)
        self.addToolBar(tb)
        tb.addAction(self._act("New Project", self._new_project))
        tb.addAction(self._act("Open Layout", self._open_layout_file))
        tb.addSeparator()
        tb.addAction(self._act("Synth", lambda: self._run_flow("synth", "synth")))
        tb.addAction(self._act("Floorplan", lambda: self._run_flow("floorplan", "floorplan")))
        tb.addAction(self._act("Place", lambda: self._run_flow("place", "place")))
        tb.addAction(self._act("CTS", lambda: self._run_flow("cts", "cts")))
        tb.addAction(self._act("Global Route", lambda: self._run_flow("grt", "grt")))
        tb.addAction(self._act("Route", lambda: self._run_flow("route", "route")))
        tb.addAction(self._act("Full RTL→GDS", lambda: self._run_flow(None, "finish")))
        tb.addSeparator()
        tb.addAction(self._act("Optimize", lambda: self.tabs.setCurrentIndex(3)))
        tb.addAction(self._act("Verify", self._run_verification))
        tb.addAction(self._act("Cancel", self._cancel_active))
        tb.addAction(self._act("Export", self._export_reports))
        tb.addAction(self._act("Settings", self._open_settings))

    def _act(self, label: str, slot, shortcut: Optional[str] = None) -> QAction:
        a = QAction(label, self)
        a.setToolTip(label)
        a.triggered.connect(slot)
        if shortcut:
            a.setShortcut(QKeySequence(shortcut))
        return a

    # ------------------------------------------------------------------ Central Tabs
    def _build_central_workspace(self) -> None:
        self.tabs = QTabWidget()

        # 0: Layout Viewer
        self.layout_viewer = LayoutViewerWidget(self)
        self.layout_viewer.cell_selected.connect(self._show_selected_object)
        self.layout_viewer.klayout_render_requested.connect(self._tool_klayout)
        self.tabs.addTab(self.layout_viewer, "Layout Viewer")

        # 1: Timing & Paths (with Slack Histogram!)
        t_tab = QWidget()
        tl = QVBoxLayout(t_tab)
        self.lbl_timing_kpi = QLabel("No metrics loaded yet.")
        self.lbl_timing_kpi.setStyleSheet("font-weight:bold; padding:5px; color:#58a6ff;")
        self.lbl_timing_kpi.setWordWrap(True)
        tl.addWidget(self.lbl_timing_kpi)
        t_split = QSplitter(Qt.Orientation.Vertical)
        self.tbl_paths = QTableWidget(0, 9)
        self.tbl_paths.setHorizontalHeaderLabels([
            "Startpoint", "Endpoint", "Group", "Slack (ns)", "Stages", "Cell Dly", "Net Dly", "Launch Lat", "Uncert",
        ])
        self.tbl_paths.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_paths.itemSelectionChanged.connect(self._on_path_selected)
        self.tbl_paths.cellDoubleClicked.connect(lambda r, _c: self._crossprobe_path_row(r, zoom_to=True))
        t_split.addWidget(self.tbl_paths)

        bot_split = QSplitter(Qt.Orientation.Horizontal)
        self.tbl_steps = QTableWidget(0, 7)
        self.tbl_steps.setHorizontalHeaderLabels(["Pin", "Cell / Net", "Fanout", "Cap (pF)", "Slew (ns)", "Incr (ns)", "Cum (ns)"])
        self.tbl_steps.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_steps.cellDoubleClicked.connect(self._on_step_double_clicked)
        bot_split.addWidget(self.tbl_steps)
        self.timing_chart = MplChartWidget(width=4.2, height=2.2, parent=self)
        bot_split.addWidget(self.timing_chart)
        t_split.addWidget(bot_split)
        tl.addWidget(t_split, 1)
        self.tabs.addTab(t_tab, "Timing && Paths")

        # 2: Congestion & Routing (with Layer Bar Chart!)
        c_tab = QWidget()
        cl = QVBoxLayout(c_tab)
        self.lbl_cong = QLabel("No routing/congestion data loaded.")
        self.lbl_cong.setWordWrap(True)
        cl.addWidget(self.lbl_cong)
        c_split = QSplitter(Qt.Orientation.Horizontal)
        self.tbl_cong = QTableWidget(0, 6)
        self.tbl_cong.setHorizontalHeaderLabels(["Layer", "Dir", "Resource", "Demand", "Usage %", "Overflow"])
        self.tbl_cong.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        c_split.addWidget(self.tbl_cong)
        self.cong_chart = MplChartWidget(width=4.4, height=2.6, parent=self)
        c_split.addWidget(self.cong_chart)
        cl.addWidget(c_split, 1)
        self.tabs.addTab(c_tab, "Congestion && Routing")

        # 3: Dedicated Optimization Workspace!
        opt_tab = QWidget()
        ol = QVBoxLayout(opt_tab)
        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Objective:"))
        self.opt_obj = QComboBox()
        self.opt_obj.addItems(["balanced_ppa", "timing", "power", "area"])
        self.opt_obj.setCurrentText(self.settings_mgr.settings.opt_objective)
        ctrl.addWidget(self.opt_obj)
        ctrl.addWidget(QLabel("Trials:"))
        self.opt_iters = QSpinBox(); self.opt_iters.setRange(2, 10); self.opt_iters.setValue(min(4, self.settings_mgr.settings.opt_max_iterations))
        ctrl.addWidget(self.opt_iters)
        ctrl.addWidget(QLabel("Max Std Area +%:")); self.opt_area_lim = QDoubleSpinBox(); self.opt_area_lim.setRange(0.0, 100.0); self.opt_area_lim.setValue(self.settings_mgr.settings.max_stdcell_area_growth_pct)
        self.opt_area_lim.setToolTip("Max allowed standard-cell area growth vs baseline (separate from die area).")
        ctrl.addWidget(self.opt_area_lim)
        self.opt_fixed_fp = QCheckBox("Fixed Footprint")
        ctrl.addWidget(self.opt_fixed_fp)

        self.btn_opt_start = QPushButton("Start Optimization"); self.btn_opt_start.setObjectName("primaryBtn")
        self.btn_opt_start.clicked.connect(self._start_optimization)
        self.btn_opt_pause = QPushButton("Pause"); self.btn_opt_pause.setCheckable(True); self.btn_opt_pause.toggled.connect(self._toggle_opt_pause)
        self.btn_opt_cancel = QPushButton("Cancel"); self.btn_opt_cancel.setObjectName("dangerBtn"); self.btn_opt_cancel.clicked.connect(self._cancel_active)
        self.btn_opt_export = QPushButton("Export JSON"); self.btn_opt_export.clicked.connect(self._export_opt_json)
        ctrl.addWidget(self.btn_opt_start)
        ctrl.addWidget(self.btn_opt_pause)
        ctrl.addWidget(self.btn_opt_cancel)
        ctrl.addWidget(self.btn_opt_export)
        ctrl.addStretch()
        ol.addLayout(ctrl)

        self.lbl_opt_status = QLabel("Idle — select a project and click Start Optimization (executes real Docker/ORFS candidates).")
        ol.addWidget(self.lbl_opt_status)
        o_split = QSplitter(Qt.Orientation.Horizontal)
        self.tbl_opt = QTableWidget(0, 9)
        self.tbl_opt.setHorizontalHeaderLabels(["Trial", "Strategy", "Status", "Closed?", "WNS_s (ns)", "Std Area (µm²)", "Power (mW)*", "DRC", "Rejection Reason"])
        self.tbl_opt.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        o_split.addWidget(self.tbl_opt)
        self.opt_chart = MplChartWidget(width=4.6, height=2.6, parent=self)
        o_split.addWidget(self.opt_chart)
        ol.addWidget(o_split, 1)
        self.tabs.addTab(opt_tab, "Optimization Workspace")

        # 4: PPA & Feasibility
        p_tab = QWidget()
        pl = QVBoxLayout(p_tab)
        self.lbl_ppa_note = QLabel(
            "Area definition note: OpenROAD 'Design area' counts total std/tap/tie cells during flow; "
            "'Std-Cell Area' in post_route_sta.tcl excludes fill/decap/tap/endcap cells."
        )
        self.lbl_ppa_note.setWordWrap(True)
        pl.addWidget(self.lbl_ppa_note)
        self.tbl_metrics = QTableWidget(0, 3)
        self.tbl_metrics.setHorizontalHeaderLabels(["Metric", "Current Run", "Baseline / Definition"])
        self.tbl_metrics.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        pl.addWidget(self.tbl_metrics)
        self.tabs.addTab(p_tab, "PPA && Feasibility")

        # 5: Verification & Correlation
        v_tab = QWidget()
        vl = QVBoxLayout(v_tab)
        self.lbl_pwr_disc = QLabel("Power classification: N/A")
        vl.addWidget(self.lbl_pwr_disc)
        self.tbl_ver = QTableWidget(0, 3)
        self.tbl_ver.setHorizontalHeaderLabels(["Check", "Status", "Value / Detail"])
        self.tbl_ver.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        vl.addWidget(self.tbl_ver)
        v_btns = QHBoxLayout()
        btn_run_ver = QPushButton("Run Integrated Verification"); btn_run_ver.setObjectName("primaryBtn")
        btn_run_ver.clicked.connect(self._run_verification)
        btn_corr = QPushButton("Import Commercial Report (Innovus / Tempus / PrimeTime / Calibre)...")
        btn_corr.clicked.connect(self._import_commercial_report)
        v_btns.addWidget(btn_run_ver)
        v_btns.addWidget(btn_corr)
        vl.addLayout(v_btns)
        self.tabs.addTab(v_tab, "Verification && Correlation")

        # 6: Runtime & Diagnostics
        r_tab = QWidget()
        rl = QVBoxLayout(r_tab)
        self.txt_runtime = QTextEdit()
        self.txt_runtime.setReadOnly(True)
        btn_probe = QPushButton("Re-Run Runtime Health Check")
        btn_probe.clicked.connect(self._start_runtime_probe)
        rl.addWidget(self.txt_runtime)
        rl.addWidget(btn_probe)
        self.tabs.addTab(r_tab, "Runtime && Diagnostics")

        self.setCentralWidget(self.tabs)

    def _build_docks(self) -> None:
        d_left = QDockWidget("Project Explorer", self)
        lw = QWidget()
        ll = QVBoxLayout(lw); ll.setContentsMargins(4, 4, 4, 4)
        self.tree_filter = QLineEdit()
        self.tree_filter.setPlaceholderText("Search projects / runs...")
        self.tree_filter.textChanged.connect(lambda _: self._populate_explorer())
        ll.addWidget(self.tree_filter)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("Projects / Runs / References")
        self.tree.itemDoubleClicked.connect(self._on_tree_double_click)
        ll.addWidget(self.tree)
        d_left.setWidget(lw)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, d_left)

        d_right = QDockWidget("Properties & Recommendations", self)
        rw = QWidget()
        rl = QVBoxLayout(rw)
        self.props_text = QTextEdit(); self.props_text.setReadOnly(True)
        self.props_text.setPlaceholderText("Select a cell, net, pin, or project.")
        rl.addWidget(QLabel("Selected Object / Run:"))
        rl.addWidget(self.props_text, 2)
        self.rec_text = QTextEdit(); self.rec_text.setReadOnly(True)
        rl.addWidget(QLabel("Diagnostics:"))
        rl.addWidget(self.rec_text, 1)
        d_right.setWidget(rw)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, d_right)

        d_bot = QDockWidget("Execution Logs & Command Console", self)
        bw = QWidget()
        bl = QVBoxLayout(bw)
        self.progress = QProgressBar(); self.progress.setRange(0, 100); self.progress.setValue(0)
        bl.addWidget(self.progress)
        self.log_view = QPlainTextEdit(); self.log_view.setReadOnly(True); self.log_view.setMaximumBlockCount(4000)
        bl.addWidget(self.log_view)
        cmd_row = QHBoxLayout()
        self.cmd_input = QLineEdit(); self.cmd_input.setPlaceholderText("Console command (doctor, fit, verify, clear, help)...")
        self.cmd_input.returnPressed.connect(self._run_console_cmd)
        btn_cmd = QPushButton("Run"); btn_cmd.clicked.connect(self._run_console_cmd)
        cmd_row.addWidget(self.cmd_input); cmd_row.addWidget(btn_cmd)
        bl.addLayout(cmd_row)
        d_bot.setWidget(bw); d_bot.setMinimumHeight(165)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, d_bot)

    # ------------------------------------------------------------------ Helpers
    def _apply_theme(self) -> None:
        base_qss = DARK_QSS if self.dark_theme else LIGHT_QSS
        fs = self.settings_mgr.settings.font_size_pt
        self.setStyleSheet(base_qss + f"\n* {{ font-size: {fs}pt; }}\n")
        if hasattr(self, "timing_chart"):
            self.timing_chart.setStyleDark(self.dark_theme)
            self.cong_chart.setStyleDark(self.dark_theme)
            self.opt_chart.setStyleDark(self.dark_theme)

    def _toggle_theme(self) -> None:
        self.dark_theme = not self.dark_theme
        self.settings_mgr.settings.theme = "dark" if self.dark_theme else "light"
        self.settings_mgr.save()
        self._apply_theme()

    def _log(self, level: str, msg: str) -> None:
        self.log_view.appendPlainText(f"[{level}] {msg}")

    def _fmt_na(self, val: Any, suffix: str = "") -> str:
        return "N/A" if (val is None or val == "") else f"{val}{suffix}"

    def _populate_explorer(self) -> None:
        filt = self.tree_filter.text().strip().lower() if hasattr(self, "tree_filter") else ""
        self.tree.clear()
        proj_root = QTreeWidgetItem(self.tree, ["My SQLite Projects"])
        for p in self.store.list_projects():
            p_label = f"{p['name']} ({p['top_module']} / {p['platform']})"
            runs = self.store.list_runs(p["project_id"])
            if filt and filt not in p_label.lower() and not any(filt in r["run_id"].lower() for r in runs):
                continue
            p_item = QTreeWidgetItem(proj_root, [p_label])
            p_item.setData(0, Qt.ItemDataRole.UserRole, {"kind": "project", "data": p})
            for r in runs:
                st = (r.get("stage") or "finish").upper()
                tag = f"{st} {r['status'].upper()}" if r["status"] != "ok" else (("CLOSED" if r["timing_closed"] else "UNCLOSED") if st == "FINISH" else f"{st} OK")
                r_item = QTreeWidgetItem(p_item, [f"[{tag}] {r['run_id']}"])
                r_item.setData(0, Qt.ItemDataRole.UserRole, {"kind": "run", "data": r, "project": p})

        ref_root = QTreeWidgetItem(self.tree, ["Historical References (Read-Only)"])
        for label, m_path, img_path in [
            ("pipelined_alu8 (10 ns, sky130hd)", self.app_root / "verified_outputs/stage1_alu8/metrics.json", self.app_root / "verified_outputs/layouts/stage1_alu8_gds_klayout.png"),
            ("simd_mac_engine baseline (6.5 ns)", self.app_root / "verified_outputs/stage2_simd_mac/baseline_metrics.json", self.app_root / "verified_outputs/layouts/simd_baseline_gds_klayout.png"),
            ("simd_mac_engine iter04_gaussian (+49.3% die)", self.app_root / "verified_outputs/stage2_simd_mac/best_metrics.json", self.app_root / "verified_outputs/layouts/simd_optimized_gds_klayout.png"),
        ]:
            if m_path.is_file() and (not filt or filt in label.lower()):
                it = QTreeWidgetItem(ref_root, [label])
                it.setData(0, Qt.ItemDataRole.UserRole, {"kind": "ref", "metrics": m_path, "image": img_path})
        self.tree.expandAll()

    def _auto_open_project(self, target_name: str) -> None:
        projs = self.store.list_projects()
        match = next((p for p in projs if target_name.lower() in p["name"].lower() or target_name.lower() in p["top_module"].lower()), None)
        if not match:
            return
        self.active_project = match
        runs = self.store.list_runs(match["project_id"])
        best = next((r for r in runs if r.get("stage") == "finish" and r.get("status") == "ok"), runs[0] if runs else None)
        if best:
            self.active_run_dir = Path(best["run_dir"])
            self._load_metrics_dict(best["metrics"], is_reference=False)
            self._try_load_layout_in_dir(self.active_run_dir / "outputs")
        self.props_text.setPlainText(json.dumps(match, indent=2))
        self._log("PROJECT", f"Auto-opened project '{match['name']}' (latest run={best['run_id'] if best else 'none'}).")

    def _on_tree_double_click(self, item: QTreeWidgetItem, _col: int) -> None:
        meta = item.data(0, Qt.ItemDataRole.UserRole)
        if not meta:
            return
        if meta["kind"] == "project":
            self.active_project = meta["data"]
            self.settings_mgr.add_recent_project(self.active_project["project_id"])
            self.props_text.setPlainText(json.dumps(self.active_project, indent=2))
            self._log("PROJECT", f"Active project: {self.active_project['name']}")
        elif meta["kind"] == "run":
            self.active_project = meta.get("project") or self.active_project
            r = meta["data"]
            self.active_run_dir = Path(r["run_dir"])
            self._load_metrics_dict(r["metrics"], is_reference=False)
            self._try_load_layout_in_dir(self.active_run_dir / "outputs")
        elif meta["kind"] == "ref":
            m_path: Path = meta["metrics"]
            img_path: Path = meta["image"]
            data = json.loads(m_path.read_text(encoding="utf-8"))
            self.active_run_dir = m_path.parent
            b_path = m_path.parent / "baseline_metrics.json"
            self.active_baseline = json.loads(b_path.read_text(encoding="utf-8")) if ("best_metrics" in m_path.name and b_path.is_file()) else None
            self._load_metrics_dict(data, is_reference=True)
            if img_path.is_file():
                self.layout_viewer.load_image(img_path, caption=f"[HISTORICAL REFERENCE] {img_path.name}")

    # ------------------------------------------------------------------ Flows
    def _start_runtime_probe(self) -> None:
        self._probe_worker = _ProbeWorker(self.runtime, self)
        self._probe_worker.done.connect(self._on_probe_done)
        self._probe_worker.start()

    def _on_probe_done(self, res, health) -> None:
        self._last_health_dict = health.to_dict()
        lines = [
            "=== Host System Resources ===",
            f"OS          : {res.os_name}",
            f"CPUs        : {res.cpu_count} (Settings threads: {self.settings_mgr.settings.cpu_threads})",
            f"RAM         : {res.ram_total_gb:.2f} GB total / {res.ram_avail_gb:.2f} GB available",
            f"Disk Free   : {res.disk_free_gb:.1f} GB",
            f"HW Profile  : {res.profile_name}",
            "",
            "=== Local EDA Runtime Health ===",
            f"Backend     : {health.backend} ({'AVAILABLE' if health.available else 'UNAVAILABLE'})",
            f"Docker Img  : {health.docker_image or 'N/A'} (VM RAM: {health.docker_mem_gb or 'N/A'} GB)",
            f"OpenROAD    : {health.openroad_version}",
            f"Yosys       : {health.yosys_version}",
            f"KLayout Py  : {'available' if health.klayout_py_available else 'unavailable'}",
            f"kepler-form : {'available' if health.kepler_formal_available else 'unavailable'}",
            f"Icarus V    : {'available' if health.iverilog_available else 'unavailable'}",
            f"Magic / LVS : {'available' if health.magic_available else 'unavailable'} / {'available' if health.netgen_available else 'unavailable'}",
            f"Platforms   : {', '.join(health.platforms) or 'none'}",
            "",
            "=== Diagnostics ===",
        ] + [f"- {w}" for w in res.warnings + health.diagnostics]
        self.txt_runtime.setPlainText("\n".join(lines))
        self.statusBar().showMessage(f"Runtime: {health.backend} | OpenROAD: {health.openroad_version} | Threads: {self.settings_mgr.settings.cpu_threads}")

    def _new_project(self) -> None:
        wiz = NewProjectWizard(available_platforms=self._last_health_dict.get("platforms") or None, parent=self)
        if wiz.exec():
            cfg = wiz.result_config
            if not cfg.get("top_module"):
                QMessageBox.warning(self, "Missing Top Module", "Enter or auto-detect a top module name.")
                return
            in_files = list(cfg.get("rtl_files", [])) + ([cfg["sdc_file"]] if cfg.get("sdc_file") else [])
            proj = self.store.create_project(
                name=cfg["name"], top_module=cfg["top_module"], platform=cfg["platform"],
                clock_period_ns=cfg["clock_period_ns"], mode=cfg["mode"], base_dir=cfg["base_dir"],
                config={k: (str(v) if isinstance(v, Path) else v) for k, v in cfg.items() if k not in ("rtl_files", "sdc_file")},
                input_files=in_files,
            )
            self.active_project = proj
            self.settings_mgr.add_recent_project(proj["project_id"])
            self._populate_explorer()

    def _duplicate_project(self) -> None:
        if not self.active_project:
            QMessageBox.information(self, "No Active Project", "Select a project first.")
            return
        name, ok = QInputDialog.getText(self, "Duplicate Project", "New project name:", text=f"{self.active_project['name']}_copy")
        if ok and name.strip():
            self.store.duplicate_project(self.active_project["project_id"], name.strip())
            self._populate_explorer()

    def _export_project_zip(self) -> None:
        if not self.active_project:
            QMessageBox.information(self, "No Active Project", "Select a project first.")
            return
        fp, _ = QFileDialog.getSaveFileName(self, "Export Full Project Archive", f"{self.active_project['name']}.zip", "ZIP (*.zip)")
        if fp:
            self.store.archive_project(self.active_project["project_id"], Path(fp))
            QMessageBox.information(self, "Archived", f"Exported project archive to:\n{fp}")

    def _run_flow(self, stop_after: Optional[str], label: str) -> None:
        if not self.active_project:
            QMessageBox.information(self, "No Active Project", "Create or double-click a project first.")
            return
        if (self._flow_worker and self._flow_worker.isRunning()) or (self._opt_worker and self._opt_worker.isRunning()):
            QMessageBox.warning(self, "Job Active", "An EDA job is already running (sequential mode protects 8 GB RAM).")
            return
        s = self.settings_mgr.settings
        pol = EvaluationPolicy(
            max_die_area_growth_pct=float(s.max_die_area_growth_pct),
            max_stdcell_area_growth_pct=float(s.max_stdcell_area_growth_pct),
            max_power_growth_pct=float(s.max_power_growth_pct),
            require_spef=bool(s.require_spef),
            require_zero_unconstrained=bool(s.require_zero_unconstrained),
        )
        self.progress.setRange(0, 0)
        self._flow_worker = _FlowWorker(
            runtime=self.runtime, store=self.store, project=self.active_project,
            settings_params=s.to_flow_params(), policy=pol, stop_after=stop_after, label=label, parent=self,
        )
        self._flow_worker.log_line.connect(lambda ln: self._log("EDA", ln))
        self._flow_worker.finished_run.connect(self._on_flow_finished)
        self._flow_worker.start()

    def _on_flow_finished(self, res: Dict[str, Any]) -> None:
        self.progress.setRange(0, 100)
        self.progress.setValue(100 if res.get("status") == "ok" else 0)
        self._populate_explorer()
        if res.get("status") == "ok":
            self.active_run_dir = Path(res["run_dir"])
            self._load_metrics_dict(res["metrics"], is_reference=False)
            self._try_load_layout_in_dir(self.active_run_dir / "outputs")
        elif res.get("error_code") == "PDN-0185" and self.active_project:
            ans = QMessageBox.question(
                self, "Tiny Design PDN Constraint (PDN-0185)",
                f"{res.get('diagnostic_hint')}\n\nRetry with explicit PDN-safe floorplan (DIE_AREA='0 0 56 56', CORE_AREA='6 6 50 50')?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if ans == QMessageBox.StandardButton.Yes:
                self.active_project.setdefault("config", {})["DIE_AREA"] = "0 0 56 56"
                self.active_project["config"]["CORE_AREA"] = "6 6 50 50"
                self._run_flow(res.get("stage"), str(res.get("stage") or "retry"))
        else:
            QMessageBox.warning(self, f"Flow {res.get('status')}", str(res.get("diagnostic_hint") or res.get("error") or res.get("schema_errors") or "Execution failed."))

    # ------------------------------------------------------------------ Optimization
    def _start_optimization(self) -> None:
        if not self.active_project:
            QMessageBox.information(self, "No Active Project", "Select a project in Project Explorer first.")
            return
        if (self._flow_worker and self._flow_worker.isRunning()) or (self._opt_worker and self._opt_worker.isRunning()):
            QMessageBox.warning(self, "Job Active", "Wait for active job or cancel it first.")
            return
        self.tbl_opt.setRowCount(0)
        self._opt_pause.clear()
        self._opt_cancel.clear()
        self.btn_opt_pause.setChecked(False)
        self.btn_opt_start.setEnabled(False)
        cfg = self.active_project.get("config") or {}
        base_params = self.settings_mgr.settings.to_flow_params()
        if cfg.get("DIE_AREA") and cfg.get("CORE_AREA"):
            base_params["DIE_AREA"] = cfg["DIE_AREA"]
            base_params["CORE_AREA"] = cfg["CORE_AREA"]
        self.progress.setRange(0, 0)
        self.lbl_opt_status.setText("Running real ORFS optimization candidates...")
        self._opt_worker = _OptWorker(
            runtime=self.runtime, store=self.store, project=self.active_project,
            base_params=base_params, iterations=int(self.opt_iters.value()),
            objective=self.opt_obj.currentText(),
            max_area_growth=float(self.settings_mgr.settings.max_die_area_growth_pct),
            max_stdcell_area_growth=float(self.opt_area_lim.value()),
            max_power_growth=float(self.settings_mgr.settings.max_power_growth_pct),
            fixed_footprint=bool(self.opt_fixed_fp.isChecked()),
            pause_event=self._opt_pause, cancel_flag=self._opt_cancel, parent=self,
        )
        self._opt_worker.log_line.connect(lambda ln: self._log("OPT", ln))
        self._opt_worker.trial_done.connect(self._on_opt_trial)
        self._opt_worker.finished_opt.connect(self._on_opt_finished)
        self._opt_worker.start()

    def _toggle_opt_pause(self, checked: bool) -> None:
        if checked:
            self._opt_pause.set()
            self.lbl_opt_status.setText("Paused — will pause before next trial.")
        else:
            self._opt_pause.clear()
            self.lbl_opt_status.setText("Resumed optimization.")

    def _on_opt_trial(self, r: Dict[str, Any]) -> None:
        m = r.get("metrics") or {}
        t = m.get("timing") or {}
        a = m.get("area") or {}
        p = m.get("power") or {}
        rt = m.get("routing") or {}
        f = m.get("feasibility") or {}
        pwr_mw = f"{p['total_power_w']*1e3:.3f}" if p.get("total_power_w") is not None else "N/A"
        row = self.tbl_opt.rowCount()
        self.tbl_opt.insertRow(row)
        reasons = "; ".join(r.get("rejection_reasons") or []) or "—"
        for ci, v in enumerate([
            r.get("trial_index"), r.get("strategy"), r.get("status"),
            f.get("timing_closed"), self._fmt_na(t.get("wns_setup_ns")),
            self._fmt_na(a.get("design_area_um2")), pwr_mw, self._fmt_na(rt.get("drt_violations")), reasons,
        ]):
            self.tbl_opt.setItem(row, ci, QTableWidgetItem(str(v)))
        all_runs = (self._last_opt_result or {}).get("runs", []) + [r]
        self._last_opt_result = {"runs": all_runs}
        self.opt_chart.plot_pareto_and_convergence(all_runs, dark=self.dark_theme)

    def _on_opt_finished(self, res: Dict[str, Any]) -> None:
        self._last_opt_result = res
        self.btn_opt_start.setEnabled(True)
        self.progress.setRange(0, 100); self.progress.setValue(100)
        self._populate_explorer()
        self.opt_chart.plot_pareto_and_convergence(res.get("runs", []), dark=self.dark_theme)
        msg = (
            f"Done — best_closed={res.get('best_closed_run_id')} | "
            f"improved={res.get('improved_over_baseline')} | pareto={res.get('pareto_run_ids')}"
        )
        self.lbl_opt_status.setText(msg)
        self._log("OPT", msg)

    def _export_opt_json(self) -> None:
        if not self._last_opt_result:
            QMessageBox.information(self, "No Optimization Results", "Run optimization first.")
            return
        fp, _ = QFileDialog.getSaveFileName(self, "Export Optimization JSON", "optimization_results.json", "JSON (*.json)")
        if fp:
            Path(fp).write_text(json.dumps(self._last_opt_result, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------ Verification & Tools
    def _run_verification(self) -> None:
        if not self.active_metrics:
            QMessageBox.information(self, "No Active Run", "Open or execute a run first.")
            return
        cfg = (self.active_project or {}).get("config") or {}
        rtl = [Path(p) for p in cfg.get("input_files", []) if p.lower().endswith((".v", ".sv"))]
        self.tabs.setCurrentIndex(5)
        self._ver_worker = _VerifyWorker(
            runtime=self.runtime,
            run_dir=self.active_run_dir,
            rtl_files=rtl,
            top_module=str(self.active_metrics.get("design") or ""),
            platform=str((self.active_project or {}).get("platform") or "sky130hd"),
            metrics=self.active_metrics,
            parent=self,
        )
        self._ver_worker.log_line.connect(lambda ln: self._log("VERIFY", ln))
        self._ver_worker.finished_ver.connect(self._on_verification_done)
        self._ver_worker.start()

    def _on_verification_done(self, res: Dict[str, Any]) -> None:
        self.tbl_ver.setRowCount(0)
        for i, ch in enumerate(res.get("checks", [])):
            self.tbl_ver.insertRow(i)
            self.tbl_ver.setItem(i, 0, QTableWidgetItem(ch["check"]))
            st = QTableWidgetItem(ch["status"])
            st.setForeground(QColor("#3fb950" if ch["status"] == "PASS" else ("#f85149" if ch["status"] == "FAIL" else "#d29922")))
            self.tbl_ver.setItem(i, 1, st)
            self.tbl_ver.setItem(i, 2, QTableWidgetItem(ch["detail"]))

    def _tool_klayout(self) -> None:
        if not self.active_run_dir:
            QMessageBox.information(self, "No Run", "Select a finished run containing 6_final.gds first.")
            return
        gds = self.active_run_dir / "outputs" / "6_final.gds"
        if not gds.is_file():
            gds = self.active_run_dir / "6_final.gds"
        if not gds.is_file():
            QMessageBox.warning(self, "No GDSII", "Run Full RTL→GDS first to generate 6_final.gds.")
            return
        kl_exe = self.settings_mgr.settings.klayout_path or shutil.which("klayout_app") or shutil.which("klayout")
        if kl_exe and Path(kl_exe).is_file():
            import subprocess
            subprocess.Popen([str(kl_exe), str(gds)])
            return
        if self._gds_worker and self._gds_worker.isRunning():
            QMessageBox.information(self, "Render In Progress", "KLayout GDS render is already running.")
            return
        out_png = gds.parent / "klayout_render.png"
        plat = str((self.active_project or {}).get("platform") or "sky130hd")
        self.progress.setRange(0, 0)
        self._log("KLAYOUT", f"Rendering {gds} via KLayout Python in Docker (platform={plat})...")
        self._gds_worker = _GdsRenderWorker(self.runtime, gds, out_png, platform=plat, parent=self)
        def _on_gds_done(ok: bool, msg: str) -> None:
            self.progress.setRange(0, 100); self.progress.setValue(100 if ok else 0)
            if ok:
                png_p = Path(msg)
                meta_p = png_p.with_suffix(".meta.json")
                gds_meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.is_file() else None
                self.layout_viewer.load_image(png_p, caption=f"KLayout GDSII ({plat}) — {gds.name}", gds_meta=gds_meta)
                self._log("KLAYOUT", f"Rendered genuine interactive GDSII: {msg} (meta={'yes' if gds_meta else 'no'})")
            else:
                self._log("ERROR", f"KLayout GDS render failed: {msg}")
                QMessageBox.warning(self, "KLayout Render Failed", msg)
        self._gds_worker.done.connect(_on_gds_done)
        self._gds_worker.start()

    def _tool_openroad_gui(self) -> None:
        ToolInfoDialog(
            "OpenROAD GUI",
            "On native Windows without an X11 server, OpenROAD GUI runs inside Docker headless.\n"
            "Use the built-in Vector DEF Layout Viewer (real routed wires, vias, PDN, pins, rows, cells) "
            "or click 'Render GDS' for KLayout Python rasterization.",
            self,
        ).exec()

    def _tool_sim_check(self) -> None:
        iv = shutil.which("iverilog") or self.settings_mgr.settings.iverilog_path
        c_iv = bool(self._last_health_dict.get("iverilog_available"))
        if iv:
            msg = f"Host Icarus Verilog detected: {iv}"
        elif c_iv:
            msg = "Icarus Verilog detected inside Docker EDA runtime (ready for simulation)."
        else:
            msg = "Icarus Verilog (iverilog) is NOT installed locally or in the Docker image.\nTo enable RTL simulation:\n  winget install IcarusVerilog.IcarusVerilog"
        ToolInfoDialog("Verilog Simulation Tool", msg, self).exec()

    def _tool_waveform(self) -> None:
        gt = shutil.which("gtkwave") or self.settings_mgr.settings.gtkwave_path
        ToolInfoDialog(
            "Waveform Viewer",
            f"GTKWave detected: {gt}" if gt else "GTKWave is not installed locally. Install with Icarus Verilog or inspect VCD files externally.",
            self,
        ).exec()

    def _tool_manager(self) -> None:
        h = self._last_health_dict
        lines = [
            f"Backend: {h.get('backend', 'unknown')}",
            f"OpenROAD: {h.get('openroad_version', 'unavailable')}",
            f"Yosys: {h.get('yosys_version', 'unavailable')}",
            f"KLayout Python: {h.get('klayout_py_available')}",
            f"kepler-formal: {h.get('kepler_formal_available')}",
            f"Icarus Verilog: {h.get('iverilog_available')}",
            f"Magic / Netgen: {h.get('magic_available')} / {h.get('netgen_available')}",
        ]
        ToolInfoDialog("EDA Tool Manager", "\n".join(lines), self).exec()

    def _pdk_manager(self) -> None:
        plats = self._last_health_dict.get("platforms") or []
        ToolInfoDialog(
            "PDK Manager",
            "Detected ORFS platforms inside runtime:\n" + ("\n".join(f"  - {p}" for p in plats) if plats else "  (Probe runtime first)"),
            self,
        ).exec()

    def _docker_manager(self) -> None:
        h = self._last_health_dict
        ToolInfoDialog(
            "Docker Runtime Manager",
            f"Image: {h.get('docker_image')}\nDocker VM RAM: {h.get('docker_mem_gb')} GB\n"
            f"Configured CPU threads: {self.settings_mgr.settings.cpu_threads}\n"
            f"Sequential jobs: {self.settings_mgr.settings.sequential_jobs}",
            self,
        ).exec()

    def _dep_diagnostics(self) -> None:
        self.tabs.setCurrentIndex(6)
        self._start_runtime_probe()

    def _open_dir_safe(self, rel: str) -> None:
        if not self.active_run_dir:
            QMessageBox.information(self, "No Active Run", "Select a run first.")
            return
        d = self.active_run_dir / rel
        if d.is_dir() and os.name == "nt":
            os.startfile(str(d))
        else:
            QMessageBox.warning(self, "Not Found", f"Directory not found:\n{d}")

    def _open_file_safe(self, rel: str) -> None:
        if not self.active_run_dir:
            QMessageBox.information(self, "No Active Run", "Select a project run first.")
            return
        f = self.active_run_dir / rel
        if f.is_file() and os.name == "nt":
            os.startfile(str(f))
        else:
            QMessageBox.warning(self, "Not Found", f"File not found:\n{f}")

    def _open_artifacts_browser(self) -> None:
        if not self.active_run_dir:
            QMessageBox.information(self, "No Active Run", "Select a run first.")
            return
        ArtifactsBrowserDialog(self.active_run_dir, self).exec()

    def _open_settings(self) -> None:
        if SettingsDialog(self.settings_mgr, self).exec():
            self.dark_theme = self.settings_mgr.settings.theme == "dark"
            self.runtime.preferred_image = self.settings_mgr.settings.docker_image
            self._apply_theme()
            self._log("SETTINGS", f"Saved settings (threads={self.settings_mgr.settings.cpu_threads}, pdk={self.settings_mgr.settings.default_pdk}).")

    def _restore_default_settings(self) -> None:
        self.settings_mgr.restore_defaults()
        self.dark_theme = self.settings_mgr.settings.theme == "dark"
        self._apply_theme()

    # ------------------------------------------------------------------ Loaders
    def _cancel_active(self) -> None:
        self._opt_cancel.set()
        if self.runtime.cancel_active():
            self._log("WARN", "Cancelled active EDA subprocess.")
            self.progress.setRange(0, 100); self.progress.setValue(0)

    def _open_metrics_file(self) -> None:
        fp, _ = QFileDialog.getOpenFileName(self, "Open metrics.json", str(self.app_root), "JSON (*.json)")
        if fp:
            p = Path(fp)
            self.active_run_dir = p.parent
            self._load_metrics_dict(json.loads(p.read_text(encoding="utf-8")), is_reference=("verified_outputs" in str(p)))

    def _open_layout_file(self) -> None:
        fp, _ = QFileDialog.getOpenFileName(self, "Open DEF or cell_coords.csv", str(self.app_root), "Layout (*.def *.csv)")
        if not fp:
            return
        p = Path(fp)
        data = load_layout_from_def(p) if p.suffix.lower() == ".def" else load_layout_from_coords_csv(p, p.parent / "sta_summary.rpt")
        self.layout_viewer.load_layout_data(data)
        self.tabs.setCurrentIndex(0)

    def _try_load_layout_in_dir(self, out_dir: Path) -> None:
        self.layout_viewer.clear_gds_image()
        def_p = out_dir / "6_final.def"
        csv_p = out_dir / "sta_reports" / "cell_coords.csv"
        sum_p = out_dir / "sta_reports" / "sta_summary.rpt"
        if not sum_p.is_file():
            sum_p = out_dir / "sta_reports" / "stage_summary.rpt"
        drc_p = out_dir / "orfs_reports" / "5_route_drc.rpt"
        if def_p.is_file():
            self.layout_viewer.load_layout_data(
                load_layout_from_def(def_p, coords_csv=csv_p if csv_p.is_file() else None, sta_summary_path=sum_p if sum_p.is_file() else None, drc_report_path=drc_p if drc_p.is_file() else None)
            )
        elif csv_p.is_file():
            self.layout_viewer.load_layout_data(load_layout_from_coords_csv(csv_p, sum_p if sum_p.is_file() else None))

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
        s_cfg = self.settings_mgr.settings
        fe = (
            evaluate_candidate(
                m,
                baseline=self.active_baseline,
                policy=EvaluationPolicy(
                    max_die_area_growth_pct=float(s_cfg.max_die_area_growth_pct),
                    max_stdcell_area_growth_pct=float(s_cfg.max_stdcell_area_growth_pct),
                    require_spef=bool(s_cfg.require_spef),
                    require_zero_unconstrained=bool(s_cfg.require_zero_unconstrained),
                    require_tns_and_endpoints=True,
                ),
            )
            if stage == "finish"
            else (m.get("feasibility") or {"execution_completed": True, "stage_completed": True, "physically_feasible": False, "timing_closed": False, "verification_completed": False, "warnings": []})
        )
        status_str = f"CLOSED: {fe['timing_closed']}" if stage == "finish" else f"STAGE '{stage}' OK (not final signoff)"
        self.lbl_timing_kpi.setText(
            f"{tag}{m.get('design')} ({m.get('run_id')} | stage={stage}) | "
            f"Setup WNS: {self._fmt_na(t.get('wns_setup_ns'), ' ns')} | "
            f"Hold WNS: {self._fmt_na(t.get('wns_hold_ns'), ' ns')} | "
            f"Est. Fmax*: {self._fmt_na(t.get('achieved_fmax_mhz'), ' MHz')} | "
            f"Mode: {self._fmt_na(t.get('extraction_mode'))} | {status_str}"
        )

        # Detailed OpenSTA path browser (supports OpenROAD 26Q4!)
        self.active_paths = []
        raw_rpt = None
        if self.active_run_dir:
            for cand in [
                self.active_run_dir / "outputs" / "sta_reports" / "setup_paths.rpt",
                self.active_run_dir / "sta_reports" / "setup_paths.rpt",
                self.active_run_dir / "best_sta_reports" / "setup_paths.rpt",
            ]:
                if cand.is_file():
                    raw_rpt = cand
                    break
        coords = load_cell_coords(raw_rpt.parent / "cell_coords.csv") if raw_rpt else {}
        if raw_rpt:
            self.active_paths = parse_detailed_paths(raw_rpt.read_text(encoding="utf-8", errors="replace"), coords=coords)

        self.tbl_paths.setRowCount(0)
        for idx, item in enumerate(self.active_paths):
            self.tbl_paths.insertRow(idx)
            vals = [
                item.startpoint, item.endpoint, item.path_group, item.slack_ns,
                item.logic_stages, item.cell_delay_ns, item.net_delay_ns,
                item.launch_clock_latency_ns, item.clock_uncertainty_ns,
            ]
            for ci, v in enumerate(vals):
                tw = QTableWidgetItem(self._fmt_na(v))
                if ci == 3 and isinstance(v, (int, float)):
                    tw.setForeground(QColor("#f85149" if v < 0 else "#3fb950"))
                self.tbl_paths.setItem(idx, ci, tw)
        if self.active_paths:
            self.tbl_paths.selectRow(0)
        # Slack histogram from parsed endpoints (or paths)
        eps = [float(e["slack_ns"]) for e in (m.get("setup_endpoints") or []) if e.get("slack_ns") is not None]
        scope_note = f"n={len(eps)} endpoints"
        if not eps:
            eps = [float(p_.slack_ns) for p_ in self.active_paths if p_.slack_ns is not None]
            scope_note = f"n={len(eps)} parsed paths"
        self.timing_chart.plot_slack_histogram(eps, title=f"Setup Slack Histogram ({stage})", dark=self.dark_theme, scope_note=scope_note)

        # Congestion & chart (honest Max Avg Layer Usage label!)
        layers = c.get("layers") or []
        self.lbl_cong.setText(
            f"{tag}Stage: {stage} | Overflow: {self._fmt_na(c.get('total_overflow'))} | "
            f"Max Avg Layer Usage: {self._fmt_na(c.get('max_layer_usage_pct'), '%')} | GWL: {self._fmt_na(c.get('global_wirelength_um'), ' µm')} | "
            f"DWL: {self._fmt_na(r.get('detailed_wirelength_um'), ' µm')} | Vias: {self._fmt_na(r.get('total_vias'))} | DRC: {self._fmt_na(r.get('drt_violations'))}"
        )
        self.tbl_cong.setRowCount(0)
        for i, ly in enumerate(layers):
            self.tbl_cong.insertRow(i)
            for ci, v in enumerate([ly.get("layer"), ly.get("dir", ""), ly.get("resource"), ly.get("demand"), f"{ly.get('usage_pct')}%", ly.get("overflow_total")]):
                self.tbl_cong.setItem(i, ci, QTableWidgetItem(str(v)))
        self.cong_chart.plot_congestion_layers(layers, dark=self.dark_theme)

        # PPA & Feasibility
        self.tbl_metrics.setRowCount(0)
        pwr_val = p.get("total_power_w")
        pwr_disp = f"{pwr_val:.4e} W ({pwr_val*1e3:.4f} mW / {pwr_val*1e6:.2f} µW)" if isinstance(pwr_val, (int, float)) else "N/A"
        kv = [
            ("Stage", stage, "Independent stage run"),
            ("Stage Completed", str(fe.get("stage_completed", fe.get("execution_completed", False))), "Stage-specific validation"),
            ("Physically Feasible", str(fe.get("physically_feasible")) if stage == "finish" else "N/A (finish only)", "DRC/antenna/hold/legality"),
            ("Timing Closed", str(fe.get("timing_closed")) if stage == "finish" else "N/A (finish only)", "WNS>=0, TNS=0, 0 endpoints"),
            ("Logic Cells", self._fmt_na(s.get("cell_count")), "Yosys / OpenDB (excl. fillers)"),
            ("Flip-Flops", self._fmt_na(s.get("flip_flop_count")), "Yosys / OpenDB"),
            ("Die Area (µm²)", self._fmt_na(a.get("die_area_um2")), "DIEAREA bbox"),
            ("Core Area (µm²)", self._fmt_na(a.get("core_area_um2")), "ROWS / Core bbox"),
            ("Std-Cell Area (µm²)", self._fmt_na(a.get("design_area_um2") if a.get("design_area_um2") is not None else s.get("chip_area_um2")), "Excludes fill/decap/tap"),
            ("Utilization (%)", self._fmt_na(a.get("utilization_pct")), "Std-Cell / Core"),
            ("Est. Total Power*", pwr_disp, "Vectorless OpenSTA estimate"),
            ("Unconstrained EP", self._fmt_na(t.get("unconstrained_endpoint_count")), "check_setup -verbose"),
            ("Signoff Qualification", "UNSUPPORTED", "Open-source pre-silicon flow"),
        ]
        for i, (k, v, d) in enumerate(kv):
            self.tbl_metrics.insertRow(i)
            self.tbl_metrics.setItem(i, 0, QTableWidgetItem(k))
            self.tbl_metrics.setItem(i, 1, QTableWidgetItem(v))
            self.tbl_metrics.setItem(i, 2, QTableWidgetItem(d))

        ver = summarize_verification(m, runtime_health=self._last_health_dict)
        self.lbl_pwr_disc.setText(ver["power_disclaimer"])
        self.tbl_ver.setRowCount(0)
        for i, ch in enumerate(ver["checks"]):
            self.tbl_ver.insertRow(i)
            self.tbl_ver.setItem(i, 0, QTableWidgetItem(ch["check"]))
            st = QTableWidgetItem(str(ch["status"]))
            st.setForeground(QColor("#3fb950" if ch["status"] == "PASS" else ("#f85149" if ch["status"] == "FAIL" else "#d29922")))
            self.tbl_ver.setItem(i, 1, st)
            self.tbl_ver.setItem(i, 2, QTableWidgetItem(self._fmt_na(ch["value"])))

        diags = [str(d) for d in (m.get("diagnostics") or []) if "REPORT ERROR: NONE" not in str(d).upper()]
        self.rec_text.setPlainText("\n".join(f"• {d}" for d in diags) or "No diagnostics recorded.")

    def _on_path_selected(self) -> None:
        sel = self.tbl_paths.selectionModel().selectedRows()
        if not sel or not self.active_paths:
            return
        self._crossprobe_path_row(sel[0].row(), zoom_to=False)

    def _crossprobe_path_row(self, idx: int, *, zoom_to: bool = True) -> None:
        if idx < 0 or idx >= len(self.active_paths):
            return
        path = self.active_paths[idx]
        self.tbl_steps.setRowCount(0)
        clock_insts: List[str] = []
        data_insts: List[str] = []
        for i, st in enumerate(path.steps):
            self.tbl_steps.insertRow(i)
            for ci, v in enumerate([st.pin, st.cell_or_net, st.fanout, st.cap_pf, st.slew_ns, st.incr_delay_ns, st.cum_delay_ns]):
                self.tbl_steps.setItem(i, ci, QTableWidgetItem(self._fmt_na(v)))
            leaf = st.pin.split("/")[0] if "/" in st.pin else st.pin
            cname = str(st.cell_or_net or "").lower()
            if "clkbuf" in leaf.lower() or "clk" in cname or (st.pin.upper().endswith("/CLK") and cname != "in"):
                if leaf not in clock_insts and cname not in ("in", "out", "net"):
                    clock_insts.append(leaf)
            elif cname not in ("net",):
                if leaf not in data_insts:
                    data_insts.append(leaf)

        matched, missing = self.layout_viewer.highlight_path_detailed(
            data_names=data_insts,
            clock_names=clock_insts,
            startpoint=path.startpoint,
            endpoint=path.endpoint,
            zoom_to=zoom_to,
        )
        if zoom_to:
            self.tabs.setCurrentIndex(0)
            self.props_text.setPlainText(json.dumps({
                "kind": "timing_path",
                "startpoint": path.startpoint,
                "endpoint": path.endpoint,
                "slack_ns": path.slack_ns,
                "stages": path.logic_stages,
                "cell_delay_ns": path.cell_delay_ns,
                "net_delay_ns": path.net_delay_ns,
                "matched_objects": matched,
                "unmapped_objects": missing,
            }, indent=2))
        if matched:
            self._log("XPROBE", f"Highlighted {len(matched)} object(s) (clock={len(clock_insts)}, data={len(data_insts)}) on '{path.startpoint} → {path.endpoint}'.")
        elif zoom_to:
            self._log("WARN", f"Could not map timing path '{path.startpoint} → {path.endpoint}' to layout geometry (unmapped: {missing[:5]}).")

    def _on_step_double_clicked(self, row: int, _col: int) -> None:
        item = self.tbl_steps.item(row, 0)
        if not item:
            return
        pin_name = item.text().strip()
        cell_type = self.tbl_steps.item(row, 1).text().strip() if self.tbl_steps.item(row, 1) else ""
        if cell_type.lower() == "net":
            cnt = self.layout_viewer.highlight_net(pin_name)
            if cnt:
                self.tabs.setCurrentIndex(0)
                self._log("XPROBE", f"Highlighted net '{pin_name}' ({cnt} segments).")
            else:
                self._log("WARN", f"Net '{pin_name}' not found in loaded DEF geometry.")
            return
        matched, missing = self.layout_viewer.highlight_path_detailed(
            data_names=[pin_name],
            startpoint=pin_name,
            zoom_to=True,
        )
        if matched:
            self.tabs.setCurrentIndex(0)
            self.props_text.setPlainText(json.dumps({"kind": "timing_pin", "pin": pin_name, "cell_type": cell_type, "matched": matched}, indent=2))
            self._log("XPROBE", f"Zoomed to '{pin_name}' ({matched[0]}).")
        else:
            self._log("WARN", f"Timing pin/cell '{pin_name}' could not be mapped to layout geometry.")
            QMessageBox.information(self, "Object Not Mapped", f"Could not locate '{pin_name}' in the currently loaded layout.")

    def _show_selected_object(self, info: Dict[str, Any]) -> None:
        self.props_text.setPlainText(json.dumps(info, indent=2))

    def _import_commercial_report(self) -> None:
        if not self.active_metrics:
            QMessageBox.information(self, "No Active Run", "Open or execute a run first before correlating a commercial report.")
            return
        fp, _ = QFileDialog.getOpenFileName(self, "Import Commercial Report", "", "Reports (*.json *.rpt *.txt)")
        if not fp:
            return
        try:
            comm = import_commercial_report(Path(fp), tool_name=Path(fp).stem)
            rows = correlate_with_commercial(self.active_metrics, comm)
            txt = "\n".join(f"{r['metric']:22s} | Open={r['open_source']} | Comm={r['commercial']} | Δ={r['abs_diff']}" for r in rows)
            ToolInfoDialog("Commercial Correlation Result", txt, self).exec()
        except Exception as exc:
            QMessageBox.critical(self, "Import Error", str(exc))

    def _export_reports(self) -> None:
        if not self.active_metrics:
            QMessageBox.information(self, "No Metrics", "Load or execute a run first.")
            return
        out_dir = QFileDialog.getExistingDirectory(self, "Select Export Folder", self.settings_mgr.settings.report_export_dir)
        if not out_dir:
            return
        files = export_all_formats(
            self.active_metrics, Path(out_dir),
            prefix=f"{self.active_metrics.get('design', 'design')}_{self.active_metrics.get('run_id', 'run')}",
            baseline_metrics=self.active_baseline,
        )
        QMessageBox.information(self, "Reports Exported", "\n".join(f"{k.upper()}: {v}" for k, v in files.items()))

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
        elif low == "verify":
            self._run_verification()
        elif low == "clear":
            self.log_view.clear()
        elif low == "help":
            self._log("INFO", "Commands: doctor, fit, verify, clear, help")
        else:
            self._log("WARN", f"Unknown command '{cmd}'. Type 'help'.")

    def _show_about(self) -> None:
        QMessageBox.about(
            self, f"About {__app_name__}",
            f"<h3>{__app_name__} {__version_label__}</h3>"
            "<p>Engineering Edition — Real DEF/LEF routed layout viewer, fixed OpenROAD 26Q4 STA parser, "
            "dedicated PPA Optimization Workspace, integrated open-source verification, and persistent settings.</p>"
            "<p>Author: Saicharan | License: MIT | Pre-silicon open-source PDK flow (not commercial signoff).</p>",
        )

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self._opt_cancel.set()
        for w in (self._probe_worker, self._flow_worker, self._opt_worker, self._ver_worker, self._gds_worker):
            if w and w.isRunning():
                self.runtime.cancel_active()
                w.wait(2500)
        event.accept()
