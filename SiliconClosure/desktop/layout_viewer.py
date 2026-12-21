# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/layout_viewer.py — Real-coordinate interactive chip
layout viewer (PySide6 QGraphicsView) supporting:
  - Genuine DEF / OpenDB cell_coords.csv rendering (never synthetic geometry)
  - Smooth zoom, drag pan, fit-to-screen
  - Layer visibility toggles (Die, Core, Standard Cells, Flip-Flops, Macros, Path)
  - Instance click inspection & timing-path cross-probing highlight
  - Real coordinate readout in microns (µm) and 2-point distance ruler
  - Embedded OpenROAD/KLayout raster snapshot viewer fallback
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Set

from PySide6.QtCore import QPointF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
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

from SiliconClosure.visualization.def_parser import LayoutCell, LayoutData


class _InteractiveCanvas(QGraphicsView):
    cell_selected = Signal(dict)
    cursor_moved = Signal(float, float)
    distance_measured = Signal(float)

    def __init__(self, scene: QGraphicsScene, parent: Optional[QWidget] = None) -> None:
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setBackgroundBrush(QBrush(QColor("#0b0f14")))
        self.measure_mode = False
        self._measure_start: Optional[QPointF] = None
        self._ruler_item: Optional[QGraphicsLineItem] = None
        self.setMouseTracking(True)

    def wheelEvent(self, event) -> None:  # type: ignore[override]
        factor = 1.22 if event.angleDelta().y() > 0 else (1.0 / 1.22)
        self.scale(factor, factor)

    def mouseMoveEvent(self, event) -> None:  # type: ignore[override]
        pt = self.mapToScene(event.position().toPoint())
        # Flip Y back to physical micron coordinates
        self.cursor_moved.emit(pt.x(), -pt.y())
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        if self.measure_mode and event.button() == Qt.MouseButton.LeftButton:
            pt = self.mapToScene(event.position().toPoint())
            if self._measure_start is None:
                self._measure_start = pt
            else:
                dx = pt.x() - self._measure_start.x()
                dy = pt.y() - self._measure_start.y()
                dist = math.hypot(dx, dy)
                if self._ruler_item:
                    self.scene().removeItem(self._ruler_item)
                self._ruler_item = self.scene().addLine(
                    self._measure_start.x(), self._measure_start.y(),
                    pt.x(), pt.y(),
                    QPen(QColor("#f2cc60"), 0.8),
                )
                self.distance_measured.emit(dist)
                self._measure_start = None
            return
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if item is not None and item.data(0) is not None:
                self.cell_selected.emit(item.data(0))
        super().mousePressEvent(event)


class LayoutViewerWidget(QWidget):
    cell_selected = Signal(dict)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._layout_data: Optional[LayoutData] = None
        self._cell_items: Dict[str, QGraphicsRectItem] = {}
        self._layer_groups: Dict[str, List] = {"die": [], "core": [], "std": [], "ff": [], "macro": []}
        self._highlighted: Set[str] = set()
        self._path_lines: List[QGraphicsLineItem] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        # Toolbar
        bar = QHBoxLayout()
        self.chk_die = QCheckBox("Die")
        self.chk_core = QCheckBox("Core")
        self.chk_std = QCheckBox("Std Cells")
        self.chk_ff = QCheckBox("Flip-Flops")
        self.chk_macro = QCheckBox("Macros")
        for c in (self.chk_die, self.chk_core, self.chk_std, self.chk_ff, self.chk_macro):
            c.setChecked(True)
            c.toggled.connect(self._apply_visibility)
            bar.addWidget(c)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Find instance...")
        self.search_box.setMaximumWidth(180)
        self.search_box.returnPressed.connect(self._search_instance)
        bar.addWidget(self.search_box)

        btn_fit = QPushButton("Fit")
        btn_fit.clicked.connect(self.fit_view)
        bar.addWidget(btn_fit)

        self.btn_ruler = QPushButton("Ruler")
        self.btn_ruler.setCheckable(True)
        self.btn_ruler.toggled.connect(self._toggle_ruler)
        bar.addWidget(self.btn_ruler)

        self.lbl_coord = QLabel("x: — µm, y: — µm")
        self.lbl_coord.setStyleSheet("color:#8b949e; padding-left:6px;")
        bar.addWidget(self.lbl_coord)
        bar.addStretch()
        root.addLayout(bar)

        self.stack = QStackedWidget()
        self.scene = QGraphicsScene(self)
        self.canvas = _InteractiveCanvas(self.scene, self)
        self.canvas.cell_selected.connect(self.cell_selected.emit)
        self.canvas.cursor_moved.connect(lambda x, y: self.lbl_coord.setText(f"x: {x:.2f} µm, y: {y:.2f} µm"))
        self.canvas.distance_measured.connect(lambda d: self.lbl_coord.setText(f"Distance: {d:.2f} µm"))
        self.stack.addWidget(self.canvas)

        # Fallback page for raster PNG layout renders (OpenROAD / KLayout)
        self.img_label = QLabel("No layout database or image loaded.\nRun a design or open a historical reference run from the left panel.")
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label.setStyleSheet("color:#8b949e; background:#0b0f14; font-size:10pt;")
        self.stack.addWidget(self.img_label)

        root.addWidget(self.stack, 1)

    def _toggle_ruler(self, checked: bool) -> None:
        self.canvas.measure_mode = checked
        self.canvas.setDragMode(
            QGraphicsView.DragMode.NoDrag if checked else QGraphicsView.DragMode.ScrollHandDrag
        )

    def _apply_visibility(self) -> None:
        mapping = {
            "die": self.chk_die.isChecked(),
            "core": self.chk_core.isChecked(),
            "std": self.chk_std.isChecked(),
            "ff": self.chk_ff.isChecked(),
            "macro": self.chk_macro.isChecked(),
        }
        for key, items in self._layer_groups.items():
            vis = mapping.get(key, True)
            for it in items:
                it.setVisible(vis)

    def load_layout_data(self, data: LayoutData) -> None:
        self.scene.clear()
        self._layout_data = data
        self._cell_items.clear()
        self._path_lines.clear()
        self._highlighted.clear()
        for k in self._layer_groups:
            self._layer_groups[k].clear()

        if not data.cells and data.die_bbox == (0.0, 0.0, 0.0, 0.0):
            self.stack.setCurrentWidget(self.img_label)
            self.img_label.setText(f"No physical geometry found in {data.source}")
            return

        dx0, dy0, dx1, dy1 = data.die_bbox
        die_item = self.scene.addRect(dx0, -dy1, dx1 - dx0, dy1 - dy0, QPen(QColor("#58a6ff"), 0.8), QBrush(QColor("#111722")))
        self._layer_groups["die"].append(die_item)

        if data.core_bbox:
            cx0, cy0, cx1, cy1 = data.core_bbox
            core_item = self.scene.addRect(cx0, -cy1, cx1 - cx0, cy1 - cy0, QPen(QColor("#3fb950"), 0.5, Qt.PenStyle.DashLine))
            self._layer_groups["core"].append(core_item)

        std_pen = QPen(QColor("#1f6feb"), 0.08)
        std_brush = QBrush(QColor(31, 111, 235, 130))
        ff_pen = QPen(QColor("#d29922"), 0.12)
        ff_brush = QBrush(QColor(210, 153, 34, 180))
        mac_pen = QPen(QColor("#a371f7"), 0.4)
        mac_brush = QBrush(QColor(163, 113, 247, 150))

        for cell in data.cells:
            rect = QGraphicsRectItem(cell.x_um, -(cell.y_um + cell.h_um), max(cell.w_um, 0.2), max(cell.h_um, 0.2))
            if cell.is_macro:
                rect.setPen(mac_pen)
                rect.setBrush(mac_brush)
                grp = "macro"
            elif cell.is_ff:
                rect.setPen(ff_pen)
                rect.setBrush(ff_brush)
                grp = "ff"
            else:
                rect.setPen(std_pen)
                rect.setBrush(std_brush)
                grp = "std"
            rect.setData(0, {
                "name": cell.name,
                "master": cell.master,
                "x_um": cell.x_um,
                "y_um": cell.y_um,
                "w_um": cell.w_um,
                "h_um": cell.h_um,
                "orient": cell.orient,
                "is_ff": cell.is_ff,
            })
            rect.setToolTip(f"{cell.name} ({cell.master}) @ ({cell.x_um:.2f}, {cell.y_um:.2f}) µm")
            self.scene.addItem(rect)
            self._cell_items[cell.name] = rect
            self._layer_groups[grp].append(rect)

        self.stack.setCurrentWidget(self.canvas)
        self._apply_visibility()
        self.fit_view()

    def load_image(self, png_path: Path, caption: str = "") -> None:
        if not png_path.is_file():
            return
        pm = QPixmap(str(png_path))
        if pm.isNull():
            return
        self.img_label.setPixmap(pm.scaled(1100, 760, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.img_label.setToolTip(caption or str(png_path))
        self.stack.setCurrentWidget(self.img_label)

    def highlight_instances(self, inst_names: List[str]) -> int:
        """Cross-probe highlight cells belonging to a selected timing path."""
        for name in self._highlighted:
            it = self._cell_items.get(name)
            if it:
                info = it.data(0) or {}
                if info.get("is_ff"):
                    it.setBrush(QBrush(QColor(210, 153, 34, 180)))
                    it.setPen(QPen(QColor("#d29922"), 0.12))
                else:
                    it.setBrush(QBrush(QColor(31, 111, 235, 130)))
                    it.setPen(QPen(QColor("#1f6feb"), 0.08))
        for ln in self._path_lines:
            self.scene.removeItem(ln)
        self._path_lines.clear()
        self._highlighted.clear()

        pts: List[QPointF] = []
        hi_pen = QPen(QColor("#ff5555"), 0.6)
        hi_brush = QBrush(QColor(255, 85, 85, 220))
        for name in inst_names:
            it = self._cell_items.get(name)
            if it:
                it.setBrush(hi_brush)
                it.setPen(hi_pen)
                it.setZValue(10)
                self._highlighted.add(name)
                r = it.rect()
                pts.append(r.center())

        line_pen = QPen(QColor("#ff7b72"), 0.7)
        for a, b in zip(pts, pts[1:]):
            ln = self.scene.addLine(a.x(), a.y(), b.x(), b.y(), line_pen)
            ln.setZValue(9)
            self._path_lines.append(ln)
        if pts:
            self.stack.setCurrentWidget(self.canvas)
        return len(self._highlighted)

    def _search_instance(self) -> None:
        q = self.search_box.text().strip().lower()
        if not q:
            return
        for name, item in self._cell_items.items():
            if q in name.lower():
                self.highlight_instances([name])
                self.canvas.centerOn(item)
                self.cell_selected.emit(item.data(0))
                return

    def fit_view(self) -> None:
        rect = self.scene.itemsBoundingRect()
        if not rect.isEmpty():
            self.canvas.fitInView(rect.adjusted(-5, -5, 5, 5), Qt.AspectRatioMode.KeepAspectRatio)
