# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/dialogs.py — Persistent Settings dialog, lightweight
embedded Matplotlib engineering charts, Artifact Browser, and Tool/PDK Manager.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas  # type: ignore
from matplotlib.figure import Figure  # type: ignore

from SiliconClosure.settings.manager import SettingsManager, StudioSettings


class MplChartWidget(FigureCanvas):
    """Compact Matplotlib Qt canvas optimized for 8 GB RAM laptops."""

    def __init__(self, width: float = 5.0, height: float = 2.6, dpi: int = 96, parent=None) -> None:
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)
        if parent:
            self.setParent(parent)
        self.setStyleDark(True)

    def setStyleDark(self, dark: bool) -> None:
        bg = "#0d1117" if dark else "#ffffff"
        fg = "#e6edf3" if dark else "#1f2328"
        grid = "#30363d" if dark else "#d0d7de"
        self.fig.patch.set_facecolor(bg)
        self.ax.set_facecolor(bg)
        self.ax.tick_params(colors=fg, labelsize=8)
        for sp in self.ax.spines.values():
            sp.set_color(grid)
        self.ax.title.set_color(fg)
        self.ax.xaxis.label.set_color(fg)
        self.ax.yaxis.label.set_color(fg)

    def plot_slack_histogram(self, slacks: List[float], title: str = "Setup Slack Histogram", dark: bool = True, scope_note: str = "") -> None:
        self.ax.clear()
        self.setStyleDark(dark)
        if not slacks:
            self.ax.text(0.5, 0.5, "No endpoint slack data available (N/A)", ha="center", va="center", color="#8b949e", transform=self.ax.transAxes)
            self.ax.set_title(title, fontsize=9)
            self.draw_idle()
            return
        bins = min(15, max(5, len(slacks) // 2))
        self.ax.hist(slacks, bins=bins, color="#58a6ff", edgecolor="#0d1117", alpha=0.85)
        self.ax.axvline(0.0, color="#f85149", linestyle="--", linewidth=1.2, label="0 ns")
        full_title = f"{title} ({scope_note})" if scope_note else f"{title} (n={len(slacks)})"
        self.ax.set_title(full_title, fontsize=8.5)
        self.ax.set_xlabel("Slack (ns)", fontsize=8)
        self.ax.set_ylabel("Count", fontsize=8)
        self.fig.tight_layout()
        self.draw_idle()

    def plot_congestion_layers(self, layers: List[Dict[str, Any]], dark: bool = True) -> None:
        self.ax.clear()
        self.setStyleDark(dark)
        if not layers:
            self.ax.text(0.5, 0.5, "No CUGR congestion layer data (N/A)", ha="center", va="center", color="#8b949e", transform=self.ax.transAxes)
            self.ax.set_title("CUGR Metal Layer Utilization (%)", fontsize=9)
            self.draw_idle()
            return
        names = [f"{l.get('layer')} ({l.get('dir', '')})" if l.get("dir") else str(l.get("layer")) for l in layers]
        vals = [float(l.get("usage_pct") or 0.0) for l in layers]
        cols = ["#f85149" if v > 80 else ("#d29922" if v > 60 else "#3fb950") for v in vals]
        self.ax.barh(names, vals, color=cols)
        self.ax.set_xlim(0, max(100.0, max(vals) * 1.15))
        self.ax.set_title("CUGR Average Metal Layer Usage (%) — not peak GCell", fontsize=8.5)
        self.ax.set_xlabel("Usage (%)", fontsize=8)
        self.fig.tight_layout()
        self.draw_idle()

    def plot_pareto_and_convergence(self, runs: List[Dict[str, Any]], dark: bool = True) -> None:
        self.ax.clear()
        self.setStyleDark(dark)
        xs, ys, cs, labels = [], [], [], []
        for idx, r in enumerate(runs):
            m = r.get("metrics") or {}
            wns = (m.get("timing") or {}).get("wns_setup_ns")
            area = (m.get("area") or {}).get("design_area_um2")
            closed = bool((m.get("feasibility") or {}).get("timing_closed"))
            if wns is not None and area is not None:
                xs.append(float(area))
                ys.append(float(wns))
                cs.append("#3fb950" if closed else "#f85149")
                labels.append(f"T{idx}")
        if not xs:
            self.ax.text(0.5, 0.5, "Run optimization to plot real evaluated candidates", ha="center", va="center", color="#8b949e", transform=self.ax.transAxes)
            self.ax.set_title("Pareto Frontier (Std-Cell Area vs Setup WNS)", fontsize=9)
            self.draw_idle()
            return
        self.ax.scatter(xs, ys, c=cs, s=55, zorder=3)
        for x, y, lbl in zip(xs, ys, labels):
            self.ax.annotate(lbl, (x, y), textcoords="offset points", xytext=(4, 4), fontsize=7.5, color="#e6edf3" if dark else "#1f2328")
        self.ax.axhline(0.0, color="#f85149", linestyle="--", linewidth=1.0)
        self.ax.set_title("Evaluated Candidates (Green=Closed, Red=Rejected/Unclosed)", fontsize=9)
        self.ax.set_xlabel("Std-Cell Area (µm²)", fontsize=8)
        self.ax.set_ylabel("Setup WNS (ns)", fontsize=8)
        self.fig.tight_layout()
        self.draw_idle()


class SettingsDialog(QDialog):
    def __init__(self, mgr: SettingsManager, parent=None) -> None:
        super().__init__(parent)
        self.mgr = mgr
        self.setWindowTitle("SiliconClosure Studio 6.0 — Settings & Preferences")
        self.resize(650, 560)
        s = mgr.settings

        layout = QVBoxLayout(self)
        tabs = QTabWidget()

        # General / UI
        t_gen = QWidget()
        f_gen = QFormLayout(t_gen)
        self.cmb_theme = QComboBox()
        self.cmb_theme.addItems(["dark", "light"])
        self.cmb_theme.setCurrentText(s.theme)
        self.spn_font = QSpinBox(); self.spn_font.setRange(7, 18); self.spn_font.setValue(s.font_size_pt)
        self.spn_scale = QSpinBox(); self.spn_scale.setRange(75, 200); self.spn_scale.setValue(s.display_scaling_pct); self.spn_scale.setSuffix(" %")
        self.cmb_mode = QComboBox(); self.cmb_mode.addItems(["beginner", "advanced"]); self.cmb_mode.setCurrentText(s.operating_mode)
        self.inp_proj_dir = QLineEdit(s.project_storage_dir)
        btn_proj_dir = QPushButton("Browse..."); btn_proj_dir.clicked.connect(lambda: self._browse_dir(self.inp_proj_dir))
        self.inp_exp_dir = QLineEdit(s.report_export_dir)
        btn_exp_dir = QPushButton("Browse..."); btn_exp_dir.clicked.connect(lambda: self._browse_dir(self.inp_exp_dir))
        self.chk_backup = QCheckBox("Enable automatic project backups"); self.chk_backup.setChecked(s.auto_backup)
        self.spn_log_ret = QSpinBox(); self.spn_log_ret.setRange(1, 365); self.spn_log_ret.setValue(s.log_retention_days); self.spn_log_ret.setSuffix(" days")
        f_gen.addRow("Theme:", self.cmb_theme)
        f_gen.addRow("Font Size (pt):", self.spn_font)
        f_gen.addRow("Display Scaling:", self.spn_scale)
        f_gen.addRow("Operating Mode:", self.cmb_mode)
        f_gen.addRow("Project Directory:", self._pair(self.inp_proj_dir, btn_proj_dir))
        f_gen.addRow("Report Export Directory:", self._pair(self.inp_exp_dir, btn_exp_dir))
        f_gen.addRow("", self.chk_backup)
        f_gen.addRow("Log Retention:", self.spn_log_ret)
        tabs.addTab(t_gen, "General & UI")

        # Compute & Runtime
        t_rt = QWidget()
        f_rt = QFormLayout(t_rt)
        self.cmb_backend = QComboBox(); self.cmb_backend.addItems(["auto", "native", "wsl2", "docker"]); self.cmb_backend.setCurrentText(s.preferred_backend)
        self.spn_threads = QSpinBox(); self.spn_threads.setRange(1, 32); self.spn_threads.setValue(s.cpu_threads)
        self.spn_mem = QDoubleSpinBox(); self.spn_mem.setRange(0.5, 128.0); self.spn_mem.setValue(s.memory_limit_gb); self.spn_mem.setSuffix(" GB")
        self.chk_seq = QCheckBox("Run heavy EDA jobs sequentially (recommended for 8 GB RAM)"); self.chk_seq.setChecked(s.sequential_jobs)
        self.inp_docker = QLineEdit(s.docker_image)
        self.inp_or = QLineEdit(s.openroad_path)
        self.inp_yo = QLineEdit(s.yosys_path)
        self.inp_kl = QLineEdit(s.klayout_path)
        self.inp_iv = QLineEdit(s.iverilog_path)
        self.inp_mg = QLineEdit(s.magic_path)
        self.inp_ng = QLineEdit(s.netgen_path)
        btn_test_conn = QPushButton("Test Connection")
        btn_test_conn.clicked.connect(self._test_connection)
        f_rt.addRow("Preferred Backend:", self.cmb_backend)
        f_rt.addRow("CPU Threads (default 2):", self.spn_threads)
        f_rt.addRow("Memory Limit Warning:", self.spn_mem)
        f_rt.addRow("", self.chk_seq)
        f_rt.addRow("Docker Image:", self._pair(self.inp_docker, btn_test_conn))
        f_rt.addRow("Native OpenROAD Path:", self.inp_or)
        f_rt.addRow("Native Yosys Path:", self.inp_yo)
        f_rt.addRow("Local KLayout Path:", self.inp_kl)
        f_rt.addRow("Icarus Verilog Path:", self.inp_iv)
        f_rt.addRow("Magic DRC Path:", self.inp_mg)
        f_rt.addRow("VLSI Netgen LVS Path:", self.inp_ng)
        tabs.addTab(t_rt, "Compute & Tools")

        # EDA / PDK / Optimization / Verification
        t_eda = QWidget()
        f_eda = QFormLayout(t_eda)
        self.cmb_pdk = QComboBox(); self.cmb_pdk.addItems(["sky130hd", "sky130hs", "nangate45", "asap7", "gf180", "ihp-sg13g2"]); self.cmb_pdk.setCurrentText(s.default_pdk)
        self.spn_clk = QDoubleSpinBox(); self.spn_clk.setRange(0.2, 1000.0); self.spn_clk.setValue(s.default_clock_period_ns); self.spn_clk.setSuffix(" ns")
        self.spn_unc = QDoubleSpinBox(); self.spn_unc.setRange(0.0, 5.0); self.spn_unc.setSingleStep(0.05); self.spn_unc.setValue(s.default_clock_uncertainty_ns); self.spn_unc.setSuffix(" ns")
        self.spn_util = QSpinBox(); self.spn_util.setRange(10, 85); self.spn_util.setValue(s.default_core_utilization); self.spn_util.setSuffix(" %")
        self.spn_dens = QDoubleSpinBox(); self.spn_dens.setRange(0.20, 0.95); self.spn_dens.setSingleStep(0.05); self.spn_dens.setValue(s.default_place_density)
        self.inp_min_l = QLineEdit(s.routing_min_layer)
        self.inp_max_l = QLineEdit(s.routing_max_layer)
        self.cmb_obj = QComboBox(); self.cmb_obj.addItems(["balanced_ppa", "timing", "power", "area", "min_runtime", "min_disturbance"]); self.cmb_obj.setCurrentText(s.opt_objective)
        self.spn_iters = QSpinBox(); self.spn_iters.setRange(1, 20); self.spn_iters.setValue(s.opt_max_iterations)
        self.spn_area_g = QDoubleSpinBox(); self.spn_area_g.setRange(0.0, 100.0); self.spn_area_g.setValue(s.max_die_area_growth_pct); self.spn_area_g.setSuffix(" %")
        self.spn_std_g = QDoubleSpinBox(); self.spn_std_g.setRange(0.0, 100.0); self.spn_std_g.setValue(s.max_stdcell_area_growth_pct); self.spn_std_g.setSuffix(" %")
        self.spn_std_g.setToolTip("Independent cap on standard-cell area growth (enforced even on fixed-die runs!)")
        self.spn_pwr_g = QDoubleSpinBox(); self.spn_pwr_g.setRange(0.0, 200.0); self.spn_pwr_g.setValue(s.max_power_growth_pct); self.spn_pwr_g.setSuffix(" %")
        self.chk_spef = QCheckBox("Require POST_ROUTE_SPEF"); self.chk_spef.setChecked(s.require_spef)
        self.chk_drc = QCheckBox("Require 0 DRC violations"); self.chk_drc.setChecked(s.require_zero_drc)
        self.chk_uncon = QCheckBox("Require 0 unconstrained endpoints"); self.chk_uncon.setChecked(s.require_zero_unconstrained)
        self.chk_uncon.setToolTip("Blocks verification pass when any endpoint lacks timing constraints.")
        f_eda.addRow("Default PDK:", self.cmb_pdk)
        f_eda.addRow("Default Clock Period:", self.spn_clk)
        f_eda.addRow("Clock Uncertainty:", self.spn_unc)
        f_eda.addRow("Core Utilization:", self.spn_util)
        f_eda.addRow("Placement Density:", self.spn_dens)
        f_eda.addRow("Routing Min / Max Layer:", self._pair(self.inp_min_l, self.inp_max_l))
        f_eda.addRow("Optimization Objective:", self.cmb_obj)
        f_eda.addRow("Optimization Iterations:", self.spn_iters)
        f_eda.addRow("Max Die Area Growth:", self.spn_area_g)
        f_eda.addRow("Max Std-Cell Area Growth:", self.spn_std_g)
        f_eda.addRow("Max Power Growth:", self.spn_pwr_g)
        f_eda.addRow("", self.chk_spef)
        f_eda.addRow("", self.chk_drc)
        f_eda.addRow("", self.chk_uncon)
        tabs.addTab(t_eda, "EDA, Opt & Verification")

        layout.addWidget(tabs)
        btn_row = QHBoxLayout()
        btn_restore = QPushButton("Restore Defaults")
        btn_restore.clicked.connect(self._restore)
        btn_row.addWidget(btn_restore)
        btn_row.addStretch()
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self._save)
        bb.rejected.connect(self.reject)
        btn_row.addWidget(bb)
        layout.addLayout(btn_row)

    @staticmethod
    def _pair(a: QWidget, b: QWidget) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(a); h.addWidget(b)
        return w

    def _browse_dir(self, target: QLineEdit) -> None:
        d = QFileDialog.getExistingDirectory(self, "Select Folder", target.text())
        if d:
            target.setText(d)

    def _test_connection(self) -> None:
        from SiliconClosure.runtime.manager import RuntimeManager
        rt = RuntimeManager(preferred_image=self.inp_docker.text().strip() or None)
        h = rt.probe(deep=True)
        QMessageBox.information(
            self, "Runtime Connection Test",
            f"Backend: {h.backend} ({'AVAILABLE' if h.available else 'UNAVAILABLE'})\n"
            f"Image: {h.docker_image or 'N/A'}\nOpenROAD: {h.openroad_version}\n"
            f"Yosys: {h.yosys_version}\nKLayout Py: {h.klayout_py_available}\n"
            f"iverilog: {h.iverilog_available} | magic: {h.magic_available} | netgen-lvs: {h.netgen_available}",
        )

    def _restore(self) -> None:
        self.mgr.restore_defaults()
        QMessageBox.information(self, "Defaults Restored", "Settings restored to laptop-safe v6.0 defaults.")
        self.accept()

    def _save(self) -> None:
        new_s = StudioSettings(
            theme=self.cmb_theme.currentText(),
            font_size_pt=int(self.spn_font.value()),
            display_scaling_pct=int(self.spn_scale.value()),
            operating_mode=self.cmb_mode.currentText(),
            project_storage_dir=self.inp_proj_dir.text().strip(),
            report_export_dir=self.inp_exp_dir.text().strip(),
            auto_backup=bool(self.chk_backup.isChecked()),
            log_retention_days=int(self.spn_log_ret.value()),
            preferred_backend=self.cmb_backend.currentText(),
            cpu_threads=int(self.spn_threads.value()),
            memory_limit_gb=float(self.spn_mem.value()),
            sequential_jobs=bool(self.chk_seq.isChecked()),
            docker_image=self.inp_docker.text().strip(),
            openroad_path=self.inp_or.text().strip(),
            yosys_path=self.inp_yo.text().strip(),
            klayout_path=self.inp_kl.text().strip(),
            iverilog_path=self.inp_iv.text().strip(),
            magic_path=self.inp_mg.text().strip(),
            netgen_path=self.inp_ng.text().strip(),
            default_pdk=self.cmb_pdk.currentText(),
            default_clock_period_ns=float(self.spn_clk.value()),
            default_clock_uncertainty_ns=float(self.spn_unc.value()),
            default_core_utilization=int(self.spn_util.value()),
            default_place_density=float(self.spn_dens.value()),
            routing_min_layer=self.inp_min_l.text().strip() or "met1",
            routing_max_layer=self.inp_max_l.text().strip() or "met5",
            opt_objective=self.cmb_obj.currentText(),
            opt_max_iterations=int(self.spn_iters.value()),
            max_die_area_growth_pct=float(self.spn_area_g.value()),
            max_stdcell_area_growth_pct=float(self.spn_std_g.value()),
            max_power_growth_pct=float(self.spn_pwr_g.value()),
            require_spef=bool(self.chk_spef.isChecked()),
            require_zero_drc=bool(self.chk_drc.isChecked()),
            require_zero_unconstrained=bool(self.chk_uncon.isChecked()),
            recent_projects=list(self.mgr.settings.recent_projects),
        )
        errs = self.mgr.save(new_s)
        if errs:
            QMessageBox.warning(self, "Invalid Settings", "\n".join(errs))
            return
        self.accept()


class ArtifactsBrowserDialog(QDialog):
    def __init__(self, root_dir: Path, parent=None) -> None:
        super().__init__(parent)
        self.root_dir = root_dir
        self.setWindowTitle(f"Artifacts Browser — {root_dir.name}")
        self.resize(740, 460)
        v = QVBoxLayout(self)
        self.tbl = QTableWidget(0, 3)
        self.tbl.setHorizontalHeaderLabels(["Relative File", "Size (KB)", "Category"])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl.itemDoubleClicked.connect(self._open_selected)
        v.addWidget(self.tbl)
        for fp in sorted(root_dir.rglob("*")):
            if not fp.is_file():
                continue
            rel = fp.relative_to(root_dir).as_posix()
            cat = fp.suffix.lstrip(".").upper() or "FILE"
            r = self.tbl.rowCount()
            self.tbl.insertRow(r)
            it = QTableWidgetItem(rel)
            it.setData(Qt.ItemDataRole.UserRole, str(fp))
            self.tbl.setItem(r, 0, it)
            self.tbl.setItem(r, 1, QTableWidgetItem(f"{fp.stat().st_size / 1024:.1f}"))
            self.tbl.setItem(r, 2, QTableWidgetItem(cat))
        row = QHBoxLayout()
        btn_dir = QPushButton("Open Folder in Explorer")
        btn_dir.clicked.connect(lambda: os.startfile(str(root_dir)) if os.name == "nt" else None)
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        row.addWidget(btn_dir)
        row.addStretch()
        row.addWidget(btn_close)
        v.addLayout(row)

    def _open_selected(self, item: QTableWidgetItem) -> None:
        fp = self.tbl.item(item.row(), 0).data(Qt.ItemDataRole.UserRole)
        if fp and Path(fp).is_file() and os.name == "nt":
            os.startfile(fp)


class ToolInfoDialog(QDialog):
    def __init__(self, title: str, content: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(620, 420)
        v = QVBoxLayout(self)
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setPlainText(content)
        v.addWidget(txt)
        b = QPushButton("Close")
        b.clicked.connect(self.accept)
        v.addWidget(b)
