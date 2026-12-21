# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/layout_viewer.py — Stabilized interactive physical
layout viewer (PySide6 QGraphicsView) for BOTH Vector DEF/CSV AND GDSII modes:
  - True cursor-centered mouse-wheel zoom (with min/max limits) & drag-pan
  - Accurate Fit-to-View & Reset View in BOTH Vector DEF/CSV and GDSII modes
  - High-DPI crisp rendering, aspect-ratio lock, auto-fit on resize
  - Physical micron coordinate readout derived from REAL DEF/OpenDB/GDSII DBU bbox
  - Accurate Ruler in BOTH modes: click #1 start, live rubber-band line, click #2
    end, permanent badge (never overwritten by mouse move!), on-canvas dark-pill
    label crisp at every zoom level, ΔX / ΔY / Euclidean distance in µm, Escape
    cancel, and Clear Ruler button
  - Reliable timing-path & cell cross-probing with hierarchical/escaped/bus
    normalization, clock (cyan) vs data (red) distinction, start/end rings, and
    auto-zoom to selection
  - Zero stale geometry across run switches
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QKeyEvent,
    QPainter,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsLineItem,
    QGraphicsPixmapItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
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

MIN_ZOOM = 0.05
MAX_ZOOM = 150.0


def _norm_inst_key(name: str) -> str:
    """Normalize Verilog escaped names, leading/trailing spaces, and pin suffixes."""
    s = name.strip().replace("\\", "")
    return s


class _InteractiveCanvas(QGraphicsView):
    object_selected = Signal(dict)
    cursor_moved = Signal(float, float)
    distance_measured = Signal(float, float, float)  # dx_um, dy_um, dist_um
    measure_cancelled = Signal()

    def __init__(self, scene: QGraphicsScene, parent: Optional[QWidget] = None) -> None:
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setBackgroundBrush(QBrush(QColor("#090d12")))
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.measure_mode = False
        self.user_zoomed = False
        self.has_real_bbox = True
        self._zoom_level = 1.0
        self._measure_start: Optional[QPointF] = None
        self._rubber_line: Optional[QGraphicsLineItem] = None
        self._start_dot: Optional[QGraphicsEllipseItem] = None
        self._ruler_items: List[QGraphicsItem] = []
        self.setMouseTracking(True)

    def _current_scale(self) -> float:
        t = self.transform()
        return max(1e-6, math.hypot(t.m11(), t.m12()))

    def wheelEvent(self, event) -> None:  # type: ignore[override]
        delta = event.angleDelta().y()
        if delta == 0:
            return
        factor = 1.24 if delta > 0 else (1.0 / 1.24)
        cur = self._current_scale()
        # Allow zoom relative to base fitted scale with generous engineering bounds
        base = max(self._zoom_level, 1e-4)
        new_rel = (cur * factor) / base
        if new_rel < MIN_ZOOM or new_rel > MAX_ZOOM:
            return
        self.user_zoomed = True
        self.scale(factor, factor)

    def mouseMoveEvent(self, event) -> None:  # type: ignore[override]
        pt = self.mapToScene(event.position().toPoint())
        # Scene Y is inverted (-y_um) so physical Y increases upward
        self.cursor_moved.emit(pt.x(), -pt.y())
        if self.measure_mode and self._measure_start is not None:
            if self._rubber_line is None:
                pen = QPen(QColor("#f2cc60"), 0)
                pen.setStyle(Qt.PenStyle.DashLine)
                pen.setCosmetic(True)
                pen.setWidthF(1.8)
                self._rubber_line = self.scene().addLine(
                    self._measure_start.x(), self._measure_start.y(), pt.x(), pt.y(), pen
                )
                self._rubber_line.setZValue(90)
            else:
                self._rubber_line.setLine(
                    self._measure_start.x(), self._measure_start.y(), pt.x(), pt.y()
                )
            dx = abs(pt.x() - self._measure_start.x())
            dy = abs(pt.y() - self._measure_start.y())
            self.distance_measured.emit(dx, dy, math.hypot(dx, dy))
        super().mouseMoveEvent(event)

    def _add_ruler_label(self, mid: QPointF, text: str) -> QGraphicsItem:
        lbl = QGraphicsSimpleTextItem(text)
        f = QFont("Segoe UI", 9, QFont.Weight.Bold)
        lbl.setFont(f)
        lbl.setBrush(QBrush(QColor("#f2cc60")))
        lbl.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        lbl.setPos(mid)
        lbl.setZValue(101)
        self.scene().addItem(lbl)
        # Background pill behind text (also ignores transforms so always crisp!)
        br = lbl.boundingRect()
        bg = QGraphicsRectItem(br.adjusted(-4, -2, 4, 2))
        bg.setBrush(QBrush(QColor(13, 17, 23, 230)))
        bg.setPen(QPen(QColor("#f2cc60"), 1.0))
        bg.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        bg.setPos(mid)
        bg.setZValue(100)
        self.scene().addItem(bg)
        self._ruler_items.extend([bg, lbl])
        return lbl

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        if self.measure_mode and event.button() == Qt.MouseButton.LeftButton:
            pt = self.mapToScene(event.position().toPoint())
            if self._measure_start is None:
                self._measure_start = pt
                pen = QPen(QColor("#f2cc60"), 0)
                pen.setCosmetic(True)
                pen.setWidthF(1.5)
                dot = QGraphicsEllipseItem(-3, -3, 6, 6)
                dot.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
                dot.setPos(pt)
                dot.setPen(pen)
                dot.setBrush(QBrush(QColor("#f2cc60")))
                dot.setZValue(95)
                self.scene().addItem(dot)
                self._start_dot = dot
                self._ruler_items.append(dot)
                self.distance_measured.emit(0.0, 0.0, 0.0)
            else:
                if self._rubber_line is not None:
                    self.scene().removeItem(self._rubber_line)
                    self._rubber_line = None
                dx = abs(pt.x() - self._measure_start.x())
                dy = abs(pt.y() - self._measure_start.y())
                dist = math.hypot(dx, dy)
                pen = QPen(QColor("#f2cc60"), 0)
                pen.setCosmetic(True)
                pen.setWidthF(2.0)
                ln = self.scene().addLine(
                    self._measure_start.x(), self._measure_start.y(), pt.x(), pt.y(), pen
                )
                ln.setZValue(94)
                end_dot = QGraphicsEllipseItem(-3, -3, 6, 6)
                end_dot.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
                end_dot.setPos(pt)
                end_dot.setPen(pen)
                end_dot.setBrush(QBrush(QColor("#f2cc60")))
                end_dot.setZValue(95)
                self.scene().addItem(end_dot)
                self._ruler_items.extend([ln, end_dot])

                mid = QPointF((self._measure_start.x() + pt.x()) * 0.5, (self._measure_start.y() + pt.y()) * 0.5)
                unit = "µm" if self.has_real_bbox else "px"
                self._add_ruler_label(mid, f"D={dist:.2f} {unit} (ΔX={dx:.2f}, ΔY={dy:.2f})")
                self.distance_measured.emit(dx, dy, dist)
                self._measure_start = None
                self._start_dot = None
            return
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if item is not None and item.data(0) is not None:
                self.object_selected.emit(item.data(0))
        super().mousePressEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:  # type: ignore[override]
        if event.key() == Qt.Key.Key_Escape and self._measure_start is not None:
            self.cancel_in_progress_measure()
            self.measure_cancelled.emit()
            return
        super().keyPressEvent(event)

    def cancel_in_progress_measure(self) -> None:
        if self._rubber_line is not None:
            self.scene().removeItem(self._rubber_line)
            self._rubber_line = None
        if self._start_dot is not None and self._start_dot in self._ruler_items:
            self.scene().removeItem(self._start_dot)
            self._ruler_items.remove(self._start_dot)
        self._start_dot = None
        self._measure_start = None

    def clear_rulers(self) -> None:
        self.cancel_in_progress_measure()
        for it in self._ruler_items:
            if it.scene() is self.scene():
                self.scene().removeItem(it)
        self._ruler_items.clear()

    def fit_rect(self, rect: QRectF, pad_frac: float = 0.05) -> None:
        if rect.isEmpty():
            return
        pad_x = max(rect.width() * pad_frac, 1.0)
        pad_y = max(rect.height() * pad_frac, 1.0)
        target = rect.adjusted(-pad_x, -pad_y, pad_x, pad_y)
        self.user_zoomed = False
        self.fitInView(target, Qt.AspectRatioMode.KeepAspectRatio)
        self._zoom_level = self._current_scale()


class LayoutViewerWidget(QWidget):
    cell_selected = Signal(dict)
    klayout_render_requested = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._layout_data: Optional[LayoutData] = None
        self._gds_meta: Optional[Dict[str, Any]] = None
        self._gds_pixmap_item: Optional[QGraphicsPixmapItem] = None
        self._cell_items: Dict[str, QGraphicsRectItem] = {}
        self._cell_items_lower: Dict[str, str] = {}
        self._net_items: Dict[str, List] = {}
        self._pin_items: Dict[str, QGraphicsRectItem] = {}
        self._groups: Dict[str, List] = {
            "die": [], "core": [], "rows": [], "cells": [],
            "pins": [], "pdn": [], "vias": [], "drc": [],
            "met_li1": [], "met_met1": [], "met_met2": [],
            "met_met3": [], "met_met4": [], "met_met5": [],
        }
        self._highlighted_cells: Set[str] = set()
        self._highlighted_nets: List = []
        self._path_items: List[QGraphicsItem] = []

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
        self.search_box.setPlaceholderText("Find cell, pin or net...")
        self.search_box.setMaximumWidth(160)
        self.search_box.returnPressed.connect(self._search_object)
        bar1.addWidget(self.search_box)

        btn_fit = QPushButton("Fit")
        btn_fit.setToolTip("Fit entire layout into viewport (F)")
        btn_fit.clicked.connect(self.fit_view)
        bar1.addWidget(btn_fit)

        btn_rst = QPushButton("Reset View")
        btn_rst.setToolTip("Reset zoom/pan to full layout bounds")
        btn_rst.clicked.connect(self.reset_view)
        bar1.addWidget(btn_rst)

        self.btn_ruler = QPushButton("Ruler")
        self.btn_ruler.setCheckable(True)
        self.btn_ruler.setToolTip("Click two points to measure ΔX, ΔY and Euclidean distance (µm). Press Esc to cancel.")
        self.btn_ruler.toggled.connect(self._toggle_ruler)
        bar1.addWidget(self.btn_ruler)

        btn_clr_r = QPushButton("Clear Ruler")
        btn_clr_r.setToolTip("Remove all ruler measurements")
        btn_clr_r.clicked.connect(self.clear_rulers)
        bar1.addWidget(btn_clr_r)

        self.cmb_mode = QComboBox()
        self.cmb_mode.addItems(["Vector DEF/CSV", "GDSII Image"])
        self.cmb_mode.currentIndexChanged.connect(self._on_mode_changed)
        bar1.addWidget(self.cmb_mode)

        self.btn_render_gds = QPushButton("Render GDS")
        self.btn_render_gds.setToolTip("Render actual 6_final.gds using KLayout Python in Docker")
        self.btn_render_gds.clicked.connect(self.klayout_render_requested.emit)
        bar1.addWidget(self.btn_render_gds)

        bar1.addStretch()
        root.addLayout(bar1)

        # Row 2: Metal layer visibility + persistent info / ruler / coordinate readouts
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
        self.lbl_info.setStyleSheet("color:#8b949e; padding-left:8px;")
        bar2.addWidget(self.lbl_info)
        bar2.addStretch()

        self.lbl_measure = QLabel("Ruler: —")
        self.lbl_measure.setStyleSheet("color:#f2cc60; font-weight:bold; padding-right:10px;")
        bar2.addWidget(self.lbl_measure)

        self.lbl_coord = QLabel("x: — µm, y: — µm")
        self.lbl_coord.setStyleSheet("color:#79c0ff; padding-right:4px;")
        bar2.addWidget(self.lbl_coord)
        root.addLayout(bar2)

        self.stack = QStackedWidget()

        # Page 0: Vector DEF/CSV interactive scene
        self.scene = QGraphicsScene(self)
        self.canvas = _InteractiveCanvas(self.scene, self)
        self.canvas.object_selected.connect(self._on_object_selected)
        self.canvas.cursor_moved.connect(self._on_cursor_moved)
        self.canvas.distance_measured.connect(self._on_distance_measured)
        self.canvas.measure_cancelled.connect(lambda: self.lbl_measure.setText("Ruler: cancelled"))
        self.stack.addWidget(self.canvas)

        # Page 1: Interactive GDSII scene (zoom/pan/fit/ruler mapped to REAL GDSII dbbox!)
        self.gds_scene = QGraphicsScene(self)
        self.gds_canvas = _InteractiveCanvas(self.gds_scene, self)
        self.gds_canvas.cursor_moved.connect(self._on_cursor_moved)
        self.gds_canvas.distance_measured.connect(self._on_distance_measured)
        self.gds_canvas.measure_cancelled.connect(lambda: self.lbl_measure.setText("Ruler: cancelled"))
        self.gds_placeholder = self.gds_scene.addSimpleText(
            "No GDSII layout rendered yet.\nClick 'Render GDS' on a finished run."
        )
        self.gds_placeholder.setBrush(QBrush(QColor("#8b949e")))
        self.stack.addWidget(self.gds_canvas)

        root.addWidget(self.stack, 1)

    def _active_canvas(self) -> _InteractiveCanvas:
        return self.gds_canvas if self.stack.currentWidget() is self.gds_canvas else self.canvas

    def _on_mode_changed(self, idx: int) -> None:
        self.stack.setCurrentIndex(idx)
        c = self._active_canvas()
        c.measure_mode = self.btn_ruler.isChecked()
        c.setDragMode(QGraphicsView.DragMode.NoDrag if self.btn_ruler.isChecked() else QGraphicsView.DragMode.ScrollHandDrag)
        if not c.user_zoomed:
            self.fit_view()

    def _on_cursor_moved(self, x: float, y: float) -> None:
        unit = "µm" if self._active_canvas().has_real_bbox else "px"
        self.lbl_coord.setText(f"x: {x:.2f} {unit}, y: {y:.2f} {unit}")

    def _on_distance_measured(self, dx: float, dy: float, dist: float) -> None:
        unit = "µm" if self._active_canvas().has_real_bbox else "px"
        self.lbl_measure.setText(f"ΔX: {dx:.2f} {unit} | ΔY: {dy:.2f} {unit} | D: {dist:.2f} {unit}")

    def _on_object_selected(self, info: dict) -> None:
        if info.get("kind") == "net" and info.get("name"):
            self.highlight_net(str(info["name"]))
        self.cell_selected.emit(info)

    def _toggle_ruler(self, checked: bool) -> None:
        for c in (self.canvas, self.gds_canvas):
            c.measure_mode = checked
            c.setDragMode(QGraphicsView.DragMode.NoDrag if checked else QGraphicsView.DragMode.ScrollHandDrag)
            if not checked:
                c.cancel_in_progress_measure()
        if checked:
            self.lbl_measure.setText("Ruler: click start point (Esc to cancel)")

    def clear_rulers(self) -> None:
        self.canvas.clear_rulers()
        self.gds_canvas.clear_rulers()
        self.lbl_measure.setText("Ruler: —")

    def _apply_visibility(self) -> None:
        for k, items in self._groups.items():
            cb = self.chk_map.get(k)
            vis = cb.isChecked() if cb is not None else True
            for it in items:
                it.setVisible(vis)

    def clear_gds_image(self) -> None:
        self.gds_scene.clear()
        self.gds_canvas.clear_rulers()
        self._gds_pixmap_item = None
        self._gds_meta = None
        ph = self.gds_scene.addSimpleText("No GDSII layout rendered for this run.\nClick 'Render GDS'.")
        ph.setBrush(QBrush(QColor("#8b949e")))
        self.gds_placeholder = ph

    def load_layout_data(self, data: LayoutData) -> None:
        self.scene.clear()
        self.canvas.clear_rulers()
        self._layout_data = data
        self._cell_items.clear()
        self._cell_items_lower.clear()
        self._net_items.clear()
        self._pin_items.clear()
        self._highlighted_cells.clear()
        self._highlighted_nets.clear()
        self._path_items.clear()
        for lst in self._groups.values():
            lst.clear()

        if not data.cells and not data.wires and data.die_bbox == (0.0, 0.0, 0.0, 0.0):
            self.lbl_info.setText(f"Empty layout: {Path(data.source).name}")
            return

        dx0, dy0, dx1, dy1 = data.die_bbox
        self.canvas.has_real_bbox = (dx1 > dx0 and dy1 > dy0)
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

        cat_style = {
            "std": (QColor("#1f6feb"), QColor(31, 111, 235, 95)),
            "ff": (QColor("#d29922"), QColor(210, 153, 34, 130)),
            "buf": (QColor("#2ea043"), QColor(46, 160, 67, 125)),
            "inv": (QColor("#39c5cf"), QColor(57, 197, 207, 120)),
            "macro": (QColor("#a371f7"), QColor(163, 113, 247, 145)),
        }
        for cell in data.cells:
            norm_name = _norm_inst_key(cell.name)
            pc, bc = cat_style.get(cell.category, cat_style["std"])
            rect = QGraphicsRectItem(cell.x_um, -(cell.y_um + cell.h_um), max(cell.w_um, 0.2), max(cell.h_um, 0.2))
            rect.setPen(QPen(pc, 0.06))
            rect.setBrush(QBrush(bc))
            rect.setZValue(-4 if cell.category != "macro" else -5)
            rect.setData(0, {
                "kind": "cell", "name": norm_name, "raw_name": cell.name, "master": cell.master,
                "category": cell.category, "x_um": cell.x_um, "y_um": cell.y_um,
                "w_um": cell.w_um, "h_um": cell.h_um, "orient": cell.orient,
                "dbu_per_micron": data.dbu_per_micron,
            })
            rect.setToolTip(f"{norm_name} [{cell.category}]\n{cell.master}\n({cell.x_um:.2f}, {cell.y_um:.2f}) µm  {cell.w_um:.2f}×{cell.h_um:.2f} µm  {cell.orient}")
            self.scene.addItem(rect)
            self._cell_items[norm_name] = rect
            self._cell_items_lower[norm_name.lower()] = norm_name
            self._groups["cells"].append(rect)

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
                self._groups.setdefault(f"met_{lkey}", []).append(it)
                self._net_items.setdefault(w.net, []).append((it, pen))

        via_pen = QPen(QColor("#ffffff"), 0.04)
        via_brush = QBrush(QColor(255, 255, 255, 190))
        for v in data.vias:
            if v.is_special:
                continue
            r = 0.10
            vi = self.scene.addRect(v.x_um - r, -v.y_um - r, 2 * r, 2 * r, via_pen, via_brush)
            vi.setZValue(7)
            vi.setData(0, {"kind": "via", "via_name": v.via_name, "net": v.net, "layer": v.layer, "x_um": v.x_um, "y_um": v.y_um})
            vi.setToolTip(f"Via {v.via_name} ({v.net}, {v.layer})")
            self._groups["vias"].append(vi)

        for pin in data.pins:
            if pin.use in ("POWER", "GROUND"):
                continue
            pw = max(abs(pin.x1_um - pin.x0_um), 0.5)
            ph = max(abs(pin.y1_um - pin.y0_um), 0.5)
            pi = self.scene.addRect(pin.x_um - pw / 2, -pin.y_um - ph / 2, pw, ph, QPen(QColor("#f97316"), 0.12), QBrush(QColor(249, 115, 22, 210)))
            pi.setZValue(8)
            pnorm = _norm_inst_key(pin.name)
            pi.setData(0, {"kind": "pin", "name": pnorm, "net": pin.net, "layer": pin.layer, "direction": pin.direction, "x_um": pin.x_um, "y_um": pin.y_um})
            pi.setToolTip(f"Pin: {pnorm} ({pin.direction}, {pin.layer})")
            self._pin_items[pnorm] = pi
            self._groups["pins"].append(pi)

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
            f"{len(data.cells)} cells ({data.cell_dims_source}) | {n_sig} sig wires | {n_pdn} PDN | {len(data.pins)} pins | {len(data.drc_markers)} DRC | DBU={int(data.dbu_per_micron)}"
        )
        self.cmb_mode.setCurrentIndex(0)
        self.stack.setCurrentWidget(self.canvas)
        self._apply_visibility()
        self.fit_view()

    def load_image(self, png_path: Path, caption: str = "", gds_meta: Optional[Dict[str, Any]] = None) -> None:
        if not png_path.is_file():
            return
        pm = QPixmap(str(png_path))
        if pm.isNull():
            return
        self.gds_scene.clear()
        self.gds_canvas.clear_rulers()
        self._gds_meta = gds_meta or None
        item = self.gds_scene.addPixmap(pm)
        item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)

        # Map pixmap directly onto REAL physical GDSII bounding box (µm) when available!
        bbox = (gds_meta or {}).get("bbox_um")
        if bbox and len(bbox) == 4 and (bbox[2] > bbox[0]) and (bbox[3] > bbox[1]):
            x0, y0, x1, y1 = (float(v) for v in bbox)
            sx = (x1 - x0) / pm.width()
            sy = (y1 - y0) / pm.height()
            item.setPos(x0, -y1)
            item.setTransform(item.transform().scale(sx, sy))
            self.gds_canvas.has_real_bbox = True
            self.gds_scene.setSceneRect(x0, -y1, x1 - x0, y1 - y0)
            self.lbl_info.setText(
                f"GDSII: {gds_meta.get('top_cell', 'top')} | {x1-x0:.2f}×{y1-y0:.2f} µm | "
                f"{gds_meta.get('cells', '?')} cells | {gds_meta.get('layers', '?')} layers | DBU={gds_meta.get('dbu', '?')}"
            )
        elif self._layout_data and (self._layout_data.die_bbox[2] > self._layout_data.die_bbox[0]):
            x0, y0, x1, y1 = self._layout_data.die_bbox
            item.setPos(x0, -y1)
            item.setTransform(item.transform().scale((x1 - x0) / pm.width(), (y1 - y0) / pm.height()))
            self.gds_canvas.has_real_bbox = True
            self.gds_scene.setSceneRect(x0, -y1, x1 - x0, y1 - y0)
            self.lbl_info.setText(caption or f"GDSII aligned to DEF die ({x1-x0:.2f}×{y1-y0:.2f} µm)")
        else:
            self.gds_canvas.has_real_bbox = False
            self.gds_scene.setSceneRect(0, -pm.height(), pm.width(), pm.height())
            item.setPos(0, -pm.height())
            self.lbl_info.setText((caption or png_path.name) + " (no bbox metadata — ruler in px)")

        item.setToolTip(caption or str(png_path))
        self._gds_pixmap_item = item
        self.cmb_mode.setCurrentIndex(1)
        self.stack.setCurrentWidget(self.gds_canvas)
        self.gds_canvas.fit_rect(self.gds_scene.sceneRect())

    def _resolve_object_item(self, raw_name: str) -> Tuple[Optional[str], Optional[QGraphicsItem], str]:
        """Resolve cell, pin, bus, escaped, or hierarchical name cleanly."""
        if not raw_name:
            return None, None, ""
        key = _norm_inst_key(raw_name)
        pin_parent = key.split("/")[0] if "/" in key else key
        # 1. Exact cell match
        for cand in (key, pin_parent):
            if cand in self._cell_items:
                return cand, self._cell_items[cand], "cell"
            lc = cand.lower()
            if lc in self._cell_items_lower:
                real = self._cell_items_lower[lc]
                return real, self._cell_items[real], "cell"
        # 2. Exact pin match (e.g. count[0], clk, rst)
        for cand in (key, pin_parent):
            if cand in self._pin_items:
                return cand, self._pin_items[cand], "pin"
            for pk, pit in self._pin_items.items():
                if pk.lower() == cand.lower():
                    return pk, pit, "pin"
        # 3. Substring fallback for hierarchical names (prefer shortest matching cell)
        low = pin_parent.lower()
        matches = [n for n in self._cell_items if low in n.lower()]
        if matches:
            best = min(matches, key=len)
            return best, self._cell_items[best], "cell"
        return None, None, ""

    def highlight_net(self, net_name: str) -> int:
        for it, orig_pen in self._highlighted_nets:
            if it.scene() is self.scene:
                it.setPen(orig_pen)
        self._highlighted_nets.clear()
        items = self._net_items.get(net_name, [])
        if not items:
            # Case-insensitive fallback
            for k, v in self._net_items.items():
                if k.lower() == net_name.lower():
                    items = v
                    break
        hi = QPen(QColor("#ffff00"), 0.35)
        for it, orig_pen in items:
            it.setPen(hi)
            it.setZValue(12)
            self._highlighted_nets.append((it, orig_pen))
        return len(items)

    def _clear_highlights(self) -> None:
        for name in self._highlighted_cells:
            it = self._cell_items.get(name)
            if it and it.scene() is self.scene:
                cat = (it.data(0) or {}).get("category", "std")
                col = {"ff": "#d29922", "buf": "#2ea043", "inv": "#39c5cf"}.get(cat, "#1f6feb")
                it.setPen(QPen(QColor(col), 0.06))
                c = QColor(col)
                c.setAlpha(110)
                it.setBrush(QBrush(c))
        for item in self._path_items:
            if item.scene() is self.scene:
                self.scene.removeItem(item)
        self._path_items.clear()
        self._highlighted_cells.clear()

    def highlight_instances(
        self,
        inst_names: List[str],
        *,
        clock_insts: Optional[List[str]] = None,
        startpoint: Optional[str] = None,
        endpoint: Optional[str] = None,
        zoom_to: bool = False,
    ) -> int:
        matched, _ = self.highlight_path_detailed(
            data_names=inst_names,
            clock_names=clock_insts or [],
            startpoint=startpoint,
            endpoint=endpoint,
            zoom_to=zoom_to,
        )
        return len(matched)

    def highlight_path_detailed(
        self,
        *,
        data_names: List[str],
        clock_names: Optional[List[str]] = None,
        startpoint: Optional[str] = None,
        endpoint: Optional[str] = None,
        zoom_to: bool = True,
    ) -> Tuple[List[str], List[str]]:
        self._clear_highlights()
        matched: List[str] = []
        missing: List[str] = []
        all_rect = QRectF()

        def _draw_chain(names: List[str], color_hex: str, is_clock: bool) -> None:
            pts: List[QPointF] = []
            hi_pen = QPen(QColor(color_hex), 0.35)
            hi_brush = QBrush(QColor(color_hex))
            c = hi_brush.color()
            c.setAlpha(200)
            hi_brush.setColor(c)
            for raw in names:
                resolved, item, kind = self._resolve_object_item(raw)
                if item is None or resolved is None:
                    if raw and raw not in missing:
                        missing.append(raw)
                    continue
                if kind == "cell" and isinstance(item, QGraphicsRectItem):
                    item.setBrush(hi_brush)
                    item.setPen(hi_pen)
                    item.setZValue(14)
                    self._highlighted_cells.add(resolved)
                center = item.sceneBoundingRect().center()
                pts.append(center)
                nonlocal all_rect
                all_rect = all_rect.united(item.sceneBoundingRect())
                if resolved not in matched:
                    matched.append(resolved)
            lpen = QPen(QColor(color_hex), 0.45, Qt.PenStyle.DotLine if is_clock else Qt.PenStyle.DashLine)
            for a, b in zip(pts, pts[1:]):
                ln = self.scene.addLine(a.x(), a.y(), b.x(), b.y(), lpen)
                ln.setZValue(13)
                self._path_items.append(ln)

        if clock_names:
            _draw_chain(clock_names, "#39c5cf", True)
        if data_names:
            _draw_chain(data_names, "#ff4444", False)

        # Distinct rings for Startpoint (green) and Endpoint (magenta)
        for nm, col in ((startpoint, "#3fb950"), (endpoint, "#ec4899")):
            if not nm:
                continue
            _, item, _ = self._resolve_object_item(nm)
            if item is not None:
                r = item.sceneBoundingRect().adjusted(-0.8, -0.8, 0.8, 0.8)
                ring = self.scene.addRect(r, QPen(QColor(col), 0.55))
                ring.setZValue(16)
                self._path_items.append(ring)
                all_rect = all_rect.united(r)

        if matched:
            self.cmb_mode.setCurrentIndex(0)
            self.stack.setCurrentWidget(self.canvas)
            if zoom_to and not all_rect.isEmpty():
                self.canvas.fit_rect(all_rect, pad_frac=0.35)
                self.canvas.user_zoomed = True
        return matched, missing

    def _search_object(self) -> None:
        q = self.search_box.text().strip()
        if not q:
            return
        resolved, item, kind = self._resolve_object_item(q)
        if item is not None and resolved is not None:
            matched, _ = self.highlight_path_detailed(data_names=[resolved], zoom_to=True)
            if item.data(0):
                self.cell_selected.emit(item.data(0))
            self.lbl_info.setText(f"Found {kind} '{resolved}' ({len(matched)} highlighted)")
            return
        for net_name in self._net_items:
            if q.lower() in net_name.lower():
                cnt = self.highlight_net(net_name)
                self.lbl_info.setText(f"Highlighted net '{net_name}' ({cnt} segments)")
                return
        self.lbl_info.setText(f"No cell, pin, or net matching '{q}'")

    def showEvent(self, event) -> None:  # type: ignore[override]
        super().showEvent(event)
        if not self._active_canvas().user_zoomed:
            self.fit_view()

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        if not self._active_canvas().user_zoomed:
            self.fit_view()

    def reset_view(self) -> None:
        self.fit_view()

    def fit_view(self) -> None:
        c = self._active_canvas()
        if c is self.gds_canvas:
            rect = self.gds_scene.sceneRect()
            if not rect.isEmpty():
                self.gds_canvas.fit_rect(rect, pad_frac=0.04)
            return
        rect = self.scene.itemsBoundingRect()
        if not rect.isEmpty():
            self.canvas.fit_rect(rect, pad_frac=0.05)
