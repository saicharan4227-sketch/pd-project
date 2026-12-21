# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/project_wizard.py — 10-step New Project Wizard
supporting Beginner Mode and Advanced Mode with real pre-flight validation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWizard,
    QWizardPage,
)

from SiliconClosure.database.store import default_workspace_root
from SiliconClosure.design_import.validator import validate_design_inputs


class NewProjectWizard(QWizard):
    def __init__(self, available_platforms: Optional[List[str]] = None, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("SiliconClosure Studio v6.0 — New Project Wizard")
        self.resize(680, 480)
        self.platforms = available_platforms or ["sky130hd", "sky130hs", "nangate45", "asap7", "gf180", "ihp-sg13g2"]
        self.result_config: Dict[str, Any] = {}

        # Step 1: Name, location, mode
        self.p1 = QWizardPage()
        self.p1.setTitle("Step 1/10 — Project Name, Location & Mode")
        f1 = QFormLayout(self.p1)
        self.inp_name = QLineEdit("my_design_v4")
        self.inp_dir = QLineEdit(str(default_workspace_root()))
        btn_dir = QPushButton("Browse...")
        btn_dir.clicked.connect(lambda: self._pick_dir(self.inp_dir))
        row_d = QHBoxLayout()
        row_d.addWidget(self.inp_dir)
        row_d.addWidget(btn_dir)
        self.cmb_mode = QComboBox()
        self.cmb_mode.addItems(["Beginner Mode (auto defaults)", "Advanced Mode (full config)"])
        f1.addRow("Project Name:", self.inp_name)
        f1.addRow("Workspace Folder:", row_d)
        f1.addRow("Operating Mode:", self.cmb_mode)
        self.addPage(self.p1)

        # Step 2: Technology selection
        self.p2 = QWizardPage()
        self.p2.setTitle("Step 2/10 — Technology Platform Selection")
        f2 = QFormLayout(self.p2)
        self.cmb_platform = QComboBox()
        self.cmb_platform.addItems(self.platforms)
        f2.addRow("PDK / Platform:", self.cmb_platform)
        f2.addRow(QLabel("Note: sky130hd is 130 nm planar open-source PDK; ASAP7 is predictive educational."))
        self.addPage(self.p2)

        # Step 3: RTL / Netlist selection
        self.p3 = QWizardPage()
        self.p3.setTitle("Step 3/10 — RTL / Netlist Files (.v, .sv)")
        l3 = QVBoxLayout(self.p3)
        self.rtl_list = QListWidget()
        btn_add_rtl = QPushButton("Add Verilog / SystemVerilog Files...")
        btn_add_rtl.clicked.connect(self._add_rtl)
        btn_clr_rtl = QPushButton("Clear List")
        btn_clr_rtl.clicked.connect(self.rtl_list.clear)
        row_b = QHBoxLayout()
        row_b.addWidget(btn_add_rtl)
        row_b.addWidget(btn_clr_rtl)
        l3.addWidget(self.rtl_list)
        l3.addLayout(row_b)
        self.addPage(self.p3)

        # Step 4: Top module selection
        self.p4 = QWizardPage()
        self.p4.setTitle("Step 4/10 — Top Module Selection")
        f4 = QFormLayout(self.p4)
        self.inp_top = QLineEdit()
        btn_detect = QPushButton("Auto-Detect Top Module")
        btn_detect.clicked.connect(self._detect_top)
        f4.addRow("Top Module Name:", self.inp_top)
        f4.addRow("", btn_detect)
        self.lbl_detect = QLabel("")
        f4.addRow("Detected Modules:", self.lbl_detect)
        self.addPage(self.p4)

        # Step 5: Optional libraries
        self.p5 = QWizardPage()
        self.p5.setTitle("Step 5/10 — Library Configuration (Optional in Beginner Mode)")
        f5 = QFormLayout(self.p5)
        self.inp_lib = QLineEdit()
        self.inp_lef = QLineEdit()
        f5.addRow("Custom Liberty (.lib):", self.inp_lib)
        f5.addRow("Custom LEF (.lef):", self.inp_lef)
        f5.addRow(QLabel("Leave blank to use the selected ORFS platform's installed libraries."))
        self.addPage(self.p5)

        # Step 6: Clock & SDC constraints
        self.p6 = QWizardPage()
        self.p6.setTitle("Step 6/10 — Clock & Timing Constraints")
        f6 = QFormLayout(self.p6)
        self.spn_clk = QDoubleSpinBox()
        self.spn_clk.setRange(0.2, 1000.0)
        self.spn_clk.setValue(10.0)
        self.spn_clk.setDecimals(3)
        self.spn_clk.setSuffix(" ns")
        self.inp_sdc = QLineEdit()
        btn_sdc = QPushButton("Browse SDC...")
        btn_sdc.clicked.connect(self._pick_sdc)
        rs = QHBoxLayout()
        rs.addWidget(self.inp_sdc)
        rs.addWidget(btn_sdc)
        f6.addRow("Target Clock Period:", self.spn_clk)
        f6.addRow("SDC File (optional):", rs)
        self.addPage(self.p6)

        # Step 7: Floorplan configuration
        self.p7 = QWizardPage()
        self.p7.setTitle("Step 7/10 — Floorplan & Placement Configuration")
        f7 = QFormLayout(self.p7)
        self.spn_util = QSpinBox()
        self.spn_util.setRange(15, 80)
        self.spn_util.setValue(45)
        self.spn_util.setSuffix(" %")
        self.spn_dens = QDoubleSpinBox()
        self.spn_dens.setRange(0.30, 0.90)
        self.spn_dens.setSingleStep(0.05)
        self.spn_dens.setValue(0.65)
        self.chk_fixed = QCheckBox("Lock fixed DIE_AREA / CORE_AREA for controlled comparisons")
        f7.addRow("Core Utilization:", self.spn_util)
        f7.addRow("Placement Density:", self.spn_dens)
        f7.addRow("", self.chk_fixed)
        self.addPage(self.p7)

        # Step 8: Optimization objectives
        self.p8 = QWizardPage()
        self.p8.setTitle("Step 8/10 — Optimization Objectives & Area Policy")
        f8 = QFormLayout(self.p8)
        self.cmb_obj = QComboBox()
        self.cmb_obj.addItems(["balanced_ppa", "timing", "area", "power", "min_runtime", "min_disturbance"])
        self.spn_area_pol = QDoubleSpinBox()
        self.spn_area_pol.setRange(0.0, 100.0)
        self.spn_area_pol.setValue(2.0)
        self.spn_area_pol.setSuffix(" %")
        self.spn_iters = QSpinBox()
        self.spn_iters.setRange(1, 20)
        self.spn_iters.setValue(1)
        f8.addRow("Primary Objective:", self.cmb_obj)
        f8.addRow("Max Die-Area Growth Policy:", self.spn_area_pol)
        f8.addRow("Optimization Trials:", self.spn_iters)
        self.addPage(self.p8)

        # Step 9: Verification requirements
        self.p9 = QWizardPage()
        self.p9.setTitle("Step 9/10 — Verification Requirements")
        l9 = QVBoxLayout(self.p9)
        self.chk_spef = QCheckBox("Require post-route SPEF extraction for verification")
        self.chk_spef.setChecked(True)
        self.chk_drc = QCheckBox("Require 0 OpenROAD DRT DRC violations")
        self.chk_drc.setChecked(True)
        self.chk_uncon = QCheckBox("Require 0 unconstrained endpoints")
        self.chk_uncon.setChecked(True)
        l9.addWidget(self.chk_spef)
        l9.addWidget(self.chk_drc)
        l9.addWidget(self.chk_uncon)
        l9.addWidget(QLabel("Note: Magic/Netgen LVS and commercial signoff tools are optional and currently unavailable locally."))
        self.addPage(self.p9)

        # Step 10: Pre-flight validation
        self.p10 = QWizardPage()
        self.p10.setTitle("Step 10/10 — Pre-Flight Input Validation")
        l10 = QVBoxLayout(self.p10)
        self.txt_val = QTextEdit()
        self.txt_val.setReadOnly(True)
        btn_val = QPushButton("Re-Run Validation")
        btn_val.clicked.connect(self._run_validation)
        l10.addWidget(self.txt_val)
        l10.addWidget(btn_val)
        self.addPage(self.p10)

        self.currentIdChanged.connect(lambda idx: self._run_validation() if idx == 9 else None)

    def _pick_dir(self, target: QLineEdit) -> None:
        d = QFileDialog.getExistingDirectory(self, "Select Workspace Folder", target.text())
        if d:
            target.setText(d)

    def _add_rtl(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, "Select RTL Files", "", "Verilog/SystemVerilog (*.v *.sv *.vh *.svh)")
        for f in files:
            self.rtl_list.addItem(f)
        if files and not self.inp_top.text().strip():
            self._detect_top()

    def _pick_sdc(self) -> None:
        f, _ = QFileDialog.getOpenFileName(self, "Select SDC File", "", "SDC Constraints (*.sdc);;All Files (*)")
        if f:
            self.inp_sdc.setText(f)

    def _rtl_paths(self) -> List[Path]:
        return [Path(self.rtl_list.item(i).text()) for i in range(self.rtl_list.count())]

    def _detect_top(self) -> None:
        rep = validate_design_inputs(self._rtl_paths(), require_sdc_clock=False)
        self.lbl_detect.setText(", ".join(rep.modules_found) or "None detected")
        if rep.candidate_tops:
            self.inp_top.setText(rep.candidate_tops[0])

    def _run_validation(self) -> None:
        sdc = Path(self.inp_sdc.text().strip()) if self.inp_sdc.text().strip() else None
        rep = validate_design_inputs(self._rtl_paths(), sdc_file=sdc, top_module=self.inp_top.text().strip() or None)
        lines = [
            f"Validation Status: {'PASS' if rep.ok else 'FAIL'}",
            f"Modules Found: {', '.join(rep.modules_found) or 'None'}",
            f"Candidate Tops: {', '.join(rep.candidate_tops) or 'None'}",
            f"Clocks Found: {', '.join(rep.clocks_found) or 'Auto-generated template'}",
            "",
        ]
        for i in rep.issues:
            lines.append(f"[{i.severity}] {i.file}:{i.line} ({i.code}) — {i.message}")
        self.txt_val.setPlainText("\n".join(lines))

    def accept(self) -> None:
        self.result_config = {
            "name": self.inp_name.text().strip() or "untitled_project",
            "base_dir": Path(self.inp_dir.text().strip() or str(default_workspace_root())),
            "mode": "beginner" if self.cmb_mode.currentIndex() == 0 else "advanced",
            "platform": self.cmb_platform.currentText(),
            "rtl_files": self._rtl_paths(),
            "top_module": self.inp_top.text().strip(),
            "sdc_file": Path(self.inp_sdc.text().strip()) if self.inp_sdc.text().strip() else None,
            "clock_period_ns": float(self.spn_clk.value()),
            "core_utilization": int(self.spn_util.value()),
            "place_density": float(self.spn_dens.value()),
            "fixed_footprint": bool(self.chk_fixed.isChecked()),
            "objective": self.cmb_obj.currentText(),
            "max_area_growth_pct": float(self.spn_area_pol.value()),
            "iterations": int(self.spn_iters.value()),
            "require_spef": bool(self.chk_spef.isChecked()),
            "require_drc": bool(self.chk_drc.isChecked()),
            "require_zero_unconstrained": bool(self.chk_uncon.isChecked()),
        }
        super().accept()
