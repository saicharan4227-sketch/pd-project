# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/layout_viewer.py — Engineering-grade interactive physical
layout viewer (PySide6 QGraphicsView) rendering ONLY real EDA output:
  - Accurate DIEAREA & CORE bounding boxes
  - Real placement ROWs & sites
  - Real-dimensioned standard cells (std, flip-flops, buffers, inverters, macros)
  - IO signal & power/ground PINS
  - Real VDD/VSS SPECIALNETS power rails & stripes
  - Actual routed metal wires per layer (li1, met1, met2, met3, met4, met5)
  - Real vias
  - DRC violation markers & optional congestion heatmap overlay
  - Net highlighting, critical path cross-probing, instance search, ruler
  - Zoom, pan, fit, stage-by-stage comparison, and KLayout GDSII render view
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Set

from PySide6.QtCore import QPointF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QPen, QPainter, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGraphicsLineItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from SiliconClosure.visualization.def_parser import LayoutData


LAYER_COLORS: Dict[str, str] = {
    "li1": "#8957e5",
    "met1": "#3b82f6",
    "met2": "#ef4444",
    "met3": "#22c55e",
    "met4": "#f59e0b",
    "met5": "#ec4899",
    "metal1": "#3b82f6",
    "metal2": "#ef4444",
    "metal3": "#22c55e",
    "metal4": "#f59e0b",
    "metal5": "#ec4899",
}


class _InteractiveCanvas(QGraphicsView):
    object_selected = Signal(dict)
    cursor_moved = Signal(float, float)
    distance_measured = Signal(float)

    def __init__(self, scene: QGraphicsScene, parent: Optional[QWidget] = None) -> None:
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setBackgroundBrush(QBrush(QColor("#090d12")))
        self.measure_mode = False
        self.user_zoomed = False
        self._measure_start: Optional[QPointF] = None
        self._ruler_item: Optional[QGraphicsLineItem] = None
        self.setMouseTracking(True)

    def wheelEvent(self, event) -> None:  # type: ignore[override]
        self.user_zoomed = True
        factor = 1.24 if event.angleDelta().y() > 0 else (1.0 / 1.24)
        self.scale(factor, factor)

    def mouseMoveEvent(self, event) -> None:  # type: ignore[override]
        pt = self.mapToScene(event.position().toPoint())
        self.cursor_moved.emit(pt.x(), -pt.y())
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        if self.measure_mode and event.button() == Qt.MouseButton.LeftButton:
            pt = self.mapToScene(event.position().toPoint())
            if self._measure_start is None:
                self._measure_start = pt
            else:
                dist = math.hypot(pt.x() - self._measure_start.x(), pt.y() - self._measure_start.y())
                if self._ruler_item:
                    self.scene().removeItem(self._ruler_item)
                self._ruler_item = self.scene().addLine(
                    self._measure_start.x(), self._measure_start.y(),
                    pt.x(), pt.y(),
                    QPen(QColor("#f2cc60"), 0.5),
                )
                self.distance_measured.emit(dist)
                self._measure_start = None
            return
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if item is not None and item.data(0) is not None:
                self.object_selected.emit(item.data(0))
        super().mousePressEvent(event)


class LayoutViewerWidget(QWidget):
    cell_selected = Signal(dict)
    klayout_render_requested = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._layout_data: Optional[LayoutData] = None
        self._cell_items: Dict[str, QGraphicsRectItem] = {}
        self._net_items: Dict[str, List] = {}
        self._groups: Dict[str, List] = {
            "die": [], "core": [], "rows": [], "cells": [],
            "pins": [], "pdn": [], "vias": [], "drc": [],
            "met_li1": [], "met_met1": [], "met_met2": [],
            "met_met3": [], "met_met4": [], "met_met5": [],
        }
        self._highlighted_cells: Set[str] = set()
        self._highlighted_nets: List = []
        self._path_lines: List[QGraphicsLineItem] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(3)

        # Row 1: Primary structure controls
        bar1 = QHBoxLayout()
        self.chk_map: Dict[str, QCheckBox] = {}
        for key, label, default in [
            ("die", "Die", True), ("core", "Core", True), ("rows", "Rows", True),
            ("cells", "Cells", True), ("pins", "Pins", True), ("pdn", "PDN", True),
            ("vias", "Vias", True), ("drc", "DRC", True),
        ]:
            cb = QCheckBox(label)
            cb.setChecked(default)
            cb.toggled.connect(self._apply_visibility)
            self.chk_map[key] = cb
            bar1.addWidget(cb)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Find cell or net...")
        self.search_box.setMaximumWidth(160)
        self.search_box.returnPressed.connect(self._search_object)
        bar1.addWidget(self.search_box)

        btn_fit = QPushButton("Fit")
        btn_fit.setToolTip("Fit entire die into view (F)")
        btn_fit.clicked.connect(self.fit_view)
        bar1.addWidget(btn_fit)

        self.btn_ruler = QPushButton("Ruler")
        self.btn_ruler.setCheckable(True)
        self.btn_ruler.setToolTip("Click two points to measure micron distance")
        self.btn_ruler.toggled.connect(self._toggle_ruler)
        bar1.addWidget(self.btn_ruler)

        self.cmb_mode = QComboBox()
        self.cmb_mode.addItems(["Vector DEF/CSV", "GDSII Image"])
        self.cmb_mode.currentIndexChanged.connect(lambda i: self.stack.setCurrentIndex(i))
        bar1.addWidget(self.cmb_mode)

        btn_kl = QPushButton("Render GDS")
        btn_kl.setToolTip("Render actual 6_final.gds using KLayout Python in Docker")
        btn_kl.clicked.connect(self.klayout_render_requested.emit)
        bar1.addWidget(btn_kl)

        bar1.addStretch()
        root.addLayout(bar1)

        # Row 2: Individual metal layer visibility + live readout
        bar2 = QHBoxLayout()
        bar2.addWidget(QLabel("Metal Layers:"))
        for lname in ("li1", "met1", "met2", "met3", "met4", "met5"):
            cb = QCheckBox(lname)
            cb.setChecked(True)
            cb.setStyleSheet(f"color:{LAYER_COLORS[lname]}; font-weight:bold;")
            cb.toggled.connect(self._apply_visibility)
            self.chk_map[f"met_{lname}"] = cb
            bar2.addWidget(cb)

        self.lbl_info = QLabel("No layout loaded")
        self.lbl_info.setStyleSheet("color:#8b949e; padding-left:10px;")
        bar2.addWidget(self.lbl_info)
        bar2.addStretch()
        self.lbl_coord = QLabel("x: — µm, y: — µm")
        self.lbl_coord.setStyleSheet("color:#79c0ff; padding-right:4px;")
        bar2.addWidget(self.lbl_coord)
        root.addLayout(bar2)

        self.stack = QStackedWidget()
        self.scene = QGraphicsScene(self)
        self.canvas = _InteractiveCanvas(self.scene, self)
        self.canvas.object_selected.connect(self._on_object_selected)
        self.canvas.cursor_moved.connect(lambda x, y: self.lbl_coord.setText(f"x: {x:.2f} µm, y: {y:.2f} µm"))
        self.canvas.distance_measured.connect(lambda d: self.lbl_coord.setText(f"Dist: {d:.2f} µm"))
        self.stack.addWidget(self.canvas)

        self.img_label = QLabel("No GDSII raster image loaded.\nClick 'Render GDS' on a finished run or open a reference design.")
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label.setStyleSheet("color:#8b949e; background:#090d12; font-size:10pt;")
        self.stack.addWidget(self.img_label)

        root.addWidget(self.stack, 1)

    def _on_object_selected(self, info: dict) -> None:
        if info.get("kind") == "net" and info.get("name"):
            self.highlight_net(str(info["name"]))
        self.cell_selected.emit(info)

    def _toggle_ruler(self, checked: bool) -> None:
        self.canvas.measure_mode = checked
        self.canvas.setDragMode(QGraphicsView.DragMode.NoDrag if checked else QGraphicsView.DragMode.ScrollHandDrag)

    def _apply_visibility(self) -> None:
        for k, items in self._groups.items():
            cb = self.chk_map.get(k)
            vis = cb.isChecked() if cb is not None else True
            for it in items:
                it.setVisible(vis)

    def load_layout_data(self, data: LayoutData) -> None:
        self.scene.clear()
        self._layout_data = data
        self._cell_items.clear()
        self._net_items.clear()
        self._highlighted_cells.clear()
        self._highlighted_nets.clear()
        self._path_lines.clear()
        for lst in self._groups.values():
            lst.clear()

        if not data.cells and not data.wires and data.die_bbox == (0.0, 0.0, 0.0, 0.0):
            self.lbl_info.setText(f"Empty layout: {Path(data.source).name}")
            return

        dx0, dy0, dx1, dy1 = data.die_bbox
        die_item = self.scene.addRect(dx0, -dy1, dx1 - dx0, dy1 - dy0, QPen(QColor("#58a6ff"), 0.35), QBrush(QColor("#0d131c")))
        die_item.setZValue(-10)
        self._groups["die"].append(die_item)

        # Placement rows
        row_pen = QPen(QColor(110, 118, 129, 70), 0.06)
        for row in data.rows:
            ri = self.scene.addRect(row.x_um, -(row.y_um + row.h_um), row.w_um, row.h_um, row_pen)
            ri.setZValue(-8)
            self._groups["rows"].append(ri)

        if data.core_bbox:
            cx0, cy0, cx1, cy1 = data.core_bbox
            ci = self.scene.addRect(cx0, -cy1, cx1 - cx0, cy1 - cy0, QPen(QColor("#3fb950"), 0.25, Qt.PenStyle.DashLine))
            ci.setZValue(-7)
            self._groups["core"].append(ci)

        # Cells (distinct colors by real master category)
        cat_style = {
            "std": (QColor("#1f6feb"), QColor(31, 111, 235, 95)),
            "ff": (QColor("#d29922"), QColor(210, 153, 34, 130)),
            "buf": (QColor("#2ea043"), QColor(46, 160, 67, 125)),
            "inv": (QColor("#39c5cf"), QColor(57, 197, 207, 120)),
            "macro": (QColor("#a371f7"), QColor(163, 113, 247, 145)),
        }
        for cell in data.cells:
            pc, bc = cat_style.get(cell.category, cat_style["std"])
            rect = QGraphicsRectItem(cell.x_um, -(cell.y_um + cell.h_um), max(cell.w_um, 0.2), max(cell.h_um, 0.2))
            rect.setPen(QPen(pc, 0.06))
            rect.setBrush(QBrush(bc))
            rect.setZValue(-4 if cell.category != "macro" else -5)
            rect.setData(0, {
                "kind": "cell", "name": cell.name, "master": cell.master, "category": cell.category,
                "x_um": cell.x_um, "y_um": cell.y_um, "w_um": cell.w_um, "h_um": cell.h_um, "orient": cell.orient,
            })
            rect.setToolTip(f"{cell.name} [{cell.category}]\n{cell.master}\n({cell.x_um:.2f}, {cell.y_um:.2f}) µm  {cell.w_um:.2f}×{cell.h_um:.2f} µm  {cell.orient}")
            self.scene.addItem(rect)
            self._cell_items[cell.name] = rect
            self._groups["cells"].append(rect)

        # Real routed wires & VDD/VSS PDN stripes
        z_map = {"li1": 1, "met1": 2, "met2": 3, "met3": 4, "met4": 5, "met5": 6}
        for w in data.wires:
            lkey = w.layer.lower()
            base_hex = LAYER_COLORS.get(lkey, "#9ca3af")
            if w.is_special:
                col = QColor("#e3b341" if w.use == "POWER" else "#6e7681")
                col.setAlpha(115)
                pen = QPen(col, max(w.width_um, 0.14))
                pen.setCapStyle(Qt.PenCapStyle.FlatCap)
                it = self.scene.addLine(w.x0_um, -w.y0_um, w.x1_um, -w.y1_um, pen)
                it.setZValue(-2)
                self._groups["pdn"].append(it)
            else:
                col = QColor(base_hex)
                col.setAlpha(215)
                pen = QPen(col, max(w.width_um, 0.10))
                pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                it = self.scene.addLine(w.x0_um, -w.y0_um, w.x1_um, -w.y1_um, pen)
                it.setZValue(z_map.get(lkey, 2))
                it.setData(0, {"kind": "net", "name": w.net, "layer": w.layer, "use": w.use, "width_um": round(w.width_um, 3)})
                it.setToolTip(f"Net: {w.net} ({w.layer}, {w.use})")
                grp_key = f"met_{lkey}"
                self._groups.setdefault(grp_key, []).append(it)
                self._net_items.setdefault(w.net, []).append((it, pen))

        # Vias
        via_pen = QPen(QColor("#ffffff"), 0.04)
        via_brush = QBrush(QColor(255, 255, 255, 190))
        for v in data.vias:
            if v.is_special:
                continue
            r = 0.10
            vi = self.scene.addRect(v.x_um - r, -v.y_um - r, 2 * r, 2 * r, via_pen, via_brush)
            vi.setZValue(7)
            vi.setToolTip(f"Via {v.via_name} ({v.net}, {v.layer})")
            self._groups["vias"].append(vi)

        # IO Pins
        for pin in data.pins:
            if pin.use in ("POWER", "GROUND"):
                continue
            pw = max(abs(pin.x1_um - pin.x0_um), 0.5)
            ph = max(abs(pin.y1_um - pin.y0_um), 0.5)
            pi = self.scene.addRect(pin.x_um - pw / 2, -pin.y_um - ph / 2, pw, ph, QPen(QColor("#f97316"), 0.12), QBrush(QColor(249, 115, 22, 210)))
            pi.setZValue(8)
            pi.setData(0, {"kind": "pin", "name": pin.name, "net": pin.net, "layer": pin.layer, "direction": pin.direction, "x_um": pin.x_um, "y_um": pin.y_um})
            pi.setToolTip(f"Pin: {pin.name} ({pin.direction}, {pin.layer})")
            self._groups["pins"].append(pi)

        # DRC markers
        for drc in data.drc_markers:
            di = self.scene.addRect(
                drc.x0_um, -drc.y1_um, max(drc.x1_um - drc.x0_um, 0.6), max(drc.y1_um - drc.y0_um, 0.6),
                QPen(QColor("#ff2a2a"), 0.35), QBrush(QColor(255, 42, 42, 70)),
            )
            di.setZValue(15)
            di.setData(0, {"kind": "drc", "rule": drc.rule, "layer": drc.layer, "message": drc.message})
            di.setToolTip(f"DRC: {drc.rule} ({drc.layer})\n{drc.message}")
            self._groups["drc"].append(di)

        n_sig = sum(not w.is_special for w in data.wires)
        n_pdn = sum(w.is_special for w in data.wires)
        self.lbl_info.setText(
            f"{len(data.cells)} cells ({data.cell_dims_source}) | {n_sig} sig wires | {n_pdn} PDN | {len(data.pins)} pins | {len(data.drc_markers)} DRC"
        )
        self.cmb_mode.setCurrentIndex(0)
        self.stack.setCurrentWidget(self.canvas)
        self._apply_visibility()
        self.fit_view()

    def load_image(self, png_path: Path, caption: str = "") -> None:
        if not png_path.is_file():
            return
        pm = QPixmap(str(png_path))
        if pm.isNull():
            return
        self.img_label.setPixmap(pm.scaled(1150, 760, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.img_label.setToolTip(caption or str(png_path))
        self.cmb_mode.setCurrentIndex(1)
        self.stack.setCurrentWidget(self.img_label)

    def highlight_net(self, net_name: str) -> int:
        for it, orig_pen in self._highlighted_nets:
            it.setPen(orig_pen)
        self._highlighted_nets.clear()
        items = self._net_items.get(net_name, [])
        hi = QPen(QColor("#ffff00"), 0.35)
        for it, orig_pen in items:
            it.setPen(hi)
            it.setZValue(12)
            self._highlighted_nets.append((it, orig_pen))
        return len(items)

    def highlight_instances(self, inst_names: List[str]) -> int:
        for name in self._highlighted_cells:
            it = self._cell_items.get(name)
            if it:
                cat = (it.data(0) or {}).get("category", "std")
                col = {"ff": "#d29922", "buf": "#2ea043", "inv": "#39c5cf"}.get(cat, "#1f6feb")
                it.setPen(QPen(QColor(col), 0.06))
                c = QColor(col)
                c.setAlpha(110)
                it.setBrush(QBrush(c))
        for ln in self._path_lines:
            self.scene.removeItem(ln)
        self._path_lines.clear()
        self._highlighted_cells.clear()

        pts: List[QPointF] = []
        hi_pen = QPen(QColor("#ff4444"), 0.35)
        hi_brush = QBrush(QColor(255, 68, 68, 220))
        for name in inst_names:
            it = self._cell_items.get(name.replace("\\", ""))
            if it:
                it.setBrush(hi_brush)
                it.setPen(hi_pen)
                it.setZValue(14)
                self._highlighted_cells.add(name.replace("\\", ""))
                pts.append(it.rect().center())

        line_pen = QPen(QColor("#ff7b72"), 0.45, Qt.PenStyle.DashLine)
        for a, b in zip(pts, pts[1:]):
            ln = self.scene.addLine(a.x(), a.y(), b.x(), b.y(), line_pen)
            ln.setZValue(13)
            self._path_lines.append(ln)
        if pts:
            self.cmb_mode.setCurrentIndex(0)
            self.stack.setCurrentWidget(self.canvas)
        return len(self._highlighted_cells)

    def _search_object(self) -> None:
        q = self.search_box.text().strip().lower()
        if not q:
            return
        for name, item in self._cell_items.items():
            if q in name.lower():
                self.highlight_instances([name])
                self.canvas.centerOn(item)
                self.cell_selected.emit(item.data(0))
                return
        for net_name in self._net_items:
            if q in net_name.lower():
                cnt = self.highlight_net(net_name)
                self.lbl_info.setText(f"Highlighted net '{net_name}' ({cnt} segments)")
                return

    def showEvent(self, event) -> None:  # type: ignore[override]
        super().showEvent(event)
        if not self.canvas.user_zoomed:
            self.fit_view()

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        if not self.canvas.user_zoomed:
            self.fit_view()

    def fit_view(self) -> None:
        rect = self.scene.itemsBoundingRect()
        if not rect.isEmpty():
            self.canvas.user_zoomed = False
            self.canvas.fitInView(rect.adjusted(-3, -3, 3, 3), Qt.AspectRatioMode.KeepAspectRatio)
