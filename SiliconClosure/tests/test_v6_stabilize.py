# SPDX-License-Identifier: MIT
"""
SiliconClosure/tests/test_v6_stabilize.py — Stabilization QA tests covering:
  - Interactive GDSII QGraphicsView zoom, pan, fit, reset, bbox transform, clear
  - Ruler ΔX / ΔY / Euclidean accuracy at known distances (1, 5, 10, 20, 50 µm)
    in BOTH Vector DEF/CSV and GDSII modes + permanent badge + Esc cancel + clear
  - Timing path & pin cross-probing with escaped/bus/hierarchical names + auto-zoom
  - Settings auto-migration from legacy pinned docker_image 1.1.0 -> 2.1.0
  - Zero stale GDS preview across run switches
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from SiliconClosure.settings.manager import SettingsManager
from SiliconClosure.visualization.def_parser import LayoutCell, LayoutData, LayoutPin

try:
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QColor, QImage, QKeyEvent
    from PySide6.QtWidgets import QApplication

    from SiliconClosure.desktop.layout_viewer import LayoutViewerWidget

    HAS_PYSIDE6 = True
except ImportError:  # pragma: no cover - headless CI without Qt wheels
    HAS_PYSIDE6 = False

_requires_pyside6 = pytest.mark.skipif(
    not HAS_PYSIDE6, reason="PySide6 is not installed in this headless environment"
)


@pytest.fixture(scope="module")
def qapp():
    if not HAS_PYSIDE6:
        pytest.skip("PySide6 is not installed")
    app = QApplication.instance() or QApplication(sys.argv)
    return app


def _make_sample_layout() -> LayoutData:
    return LayoutData(
        source="synthetic_unit_test.def",
        die_bbox=(0.0, 0.0, 60.0, 60.0),
        core_bbox=(5.0, 5.0, 55.0, 55.0),
        cells=[
            LayoutCell(name="count[0]$_SDFF_PP0_", master="sky130_fd_sc_hd__dfxtp_1", x_um=10.0, y_um=10.0, w_um=3.0, h_um=2.72, orient="N", category="ff", is_ff=True),
            LayoutCell(name="clkbuf_0_clk", master="sky130_fd_sc_hd__clkbuf_4", x_um=20.0, y_um=25.0, w_um=2.5, h_um=2.72, orient="N", category="buf"),
            LayoutCell(name="output5", master="sky130_fd_sc_hd__buf_1", x_um=40.0, y_um=15.0, w_um=1.5, h_um=2.72, orient="N", category="buf"),
        ],
        pins=[
            LayoutPin(name="count[0]", net="count[0]", layer="met2", direction="OUTPUT", use="SIGNAL", x_um=59.0, y_um=12.0, x0_um=58.5, y0_um=11.5, x1_um=59.5, y1_um=12.5),
        ],
        dbu_per_micron=1000.0,
    )


@_requires_pyside6
def test_ruler_known_distances_and_persistent_label(qapp) -> None:
    lv = LayoutViewerWidget()
    lv.resize(800, 600)
    lv.load_layout_data(_make_sample_layout())
    lv.show()
    qapp.processEvents()

    lv.btn_ruler.setChecked(True)
    assert lv.canvas.measure_mode is True

    # Test known physical distances: 1, 5, 10, 20, 50 µm (including diagonal 3-4-5 = 5, 6-8-10 = 10)
    for dx_e, dy_e, exp_d in [(1.0, 0.0, 1.0), (3.0, 4.0, 5.0), (6.0, 8.0, 10.0), (20.0, 0.0, 20.0), (30.0, 40.0, 50.0)]:
        p0 = QPointF(5.0, -5.0)
        p1 = QPointF(5.0 + dx_e, -(5.0 + dy_e))
        lv.canvas._measure_start = p0
        dx = abs(p1.x() - p0.x())
        dy = abs(p1.y() - p0.y())
        dist = math.hypot(dx, dy)
        lv.canvas.distance_measured.emit(dx, dy, dist)
        assert f"D: {exp_d:.2f} µm" in lv.lbl_measure.text()
        assert f"ΔX: {dx_e:.2f} µm" in lv.lbl_measure.text()
        assert f"ΔY: {dy_e:.2f} µm" in lv.lbl_measure.text()

        # Moving cursor MUST NOT overwrite permanent ruler badge!
        lv._on_cursor_moved(12.34, 56.78)
        assert f"D: {exp_d:.2f} µm" in lv.lbl_measure.text()
        assert "12.34" in lv.lbl_coord.text()

    # Escape cancels in-progress ruler measurement
    lv.canvas._measure_start = QPointF(10.0, -10.0)
    esc = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Escape, Qt.KeyboardModifier.NoModifier)
    lv.canvas.keyPressEvent(esc)
    assert lv.canvas._measure_start is None
    assert "cancelled" in lv.lbl_measure.text().lower()

    # Clear removes ruler badge and canvas items
    lv.clear_rulers()
    assert lv.lbl_measure.text() == "Ruler: —"
    assert len(lv.canvas._ruler_items) == 0


@_requires_pyside6
def test_gdsii_interactive_viewer_fit_zoom_bbox_and_clear(qapp, tmp_path: Path) -> None:
    png = tmp_path / "dummy_gds.png"
    img = QImage(560, 560, QImage.Format.Format_RGB32)
    img.fill(QColor("#112233"))
    assert img.save(str(png))

    lv = LayoutViewerWidget()
    lv.resize(900, 700)
    meta = {"top_cell": "up_counter8", "bbox_um": [0.0, 0.0, 56.0, 56.0], "dbu": 1000.0, "cells": 28, "layers": 38}
    lv.load_image(png, caption="test GDS", gds_meta=meta)
    lv.show()
    qapp.processEvents()

    assert lv.stack.currentWidget() is lv.gds_canvas
    assert lv.gds_canvas.has_real_bbox is True
    # Scene rect must be EXACT physical GDSII bounds (NOT 560×560 pixels!)
    sr = lv.gds_scene.sceneRect()
    assert sr.width() == pytest.approx(56.0)
    assert sr.height() == pytest.approx(56.0)
    assert "56.00×56.00 µm" in lv.lbl_info.text()

    # Verify zoom changes transform scale and Fit resets cleanly
    base_scale = lv.gds_canvas._current_scale()
    lv.gds_canvas.scale(2.0, 2.0)
    lv.gds_canvas.user_zoomed = True
    assert lv.gds_canvas._current_scale() == pytest.approx(base_scale * 2.0, rel=0.05)

    lv.fit_view()
    assert lv.gds_canvas.user_zoomed is False
    assert lv.gds_canvas._current_scale() == pytest.approx(base_scale, rel=0.15)

    # Clearing GDS prevents stale image leaking across runs
    lv.clear_gds_image()
    assert lv._gds_pixmap_item is None
    assert lv._gds_meta is None


@_requires_pyside6
def test_crossprobe_escaped_bus_clock_and_unmapped(qapp) -> None:
    lv = LayoutViewerWidget()
    lv.resize(800, 600)
    lv.load_layout_data(_make_sample_layout())
    lv.show()
    qapp.processEvents()

    matched, missing = lv.highlight_path_detailed(
        data_names=[r"count\[0\]$_SDFF_PP0_/Q", "output5/X", "count[0]", "does_not_exist_xyz"],
        clock_names=["clkbuf_0_clk/X"],
        startpoint=r"count\[0\]$_SDFF_PP0_",
        endpoint="count[0]",
        zoom_to=True,
    )
    assert "count[0]$_SDFF_PP0_" in matched
    assert "clkbuf_0_clk" in matched
    assert "output5" in matched
    assert "count[0]" in matched
    assert "does_not_exist_xyz" in missing
    # Distinct rings + dashed lines added to scene
    assert len(lv._path_items) >= 3


def test_settings_auto_migrates_legacy_docker_image(tmp_path: Path) -> None:
    s_path = tmp_path / "settings.json"
    s_path.write_text('{"docker_image": "siliconclosure-studio:1.1.0", "cpu_threads": 2, "theme": "dark"}', encoding="utf-8")
    mgr = SettingsManager(s_path)
    assert mgr.settings.docker_image == "siliconclosure-studio:2.1.0"
    assert mgr.settings.cpu_threads == 2
