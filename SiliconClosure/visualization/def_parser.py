# SPDX-License-Identifier: MIT
"""
SiliconClosure/visualization/def_parser.py — Real physical layout coordinate
parser for DEF files, OpenDB cell_coords.csv, and timing-path cross-probing.
Never invents artificial chip geometry: returns empty lists when files are absent.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class LayoutCell:
    name: str
    master: str
    x_um: float
    y_um: float
    w_um: float
    h_um: float
    orient: str = "N"
    is_ff: bool = False
    is_macro: bool = False


@dataclass
class LayoutData:
    source: str
    die_bbox: Tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    core_bbox: Optional[Tuple[float, float, float, float]] = None
    cells: List[LayoutCell] = field(default_factory=list)
    dbu_per_micron: float = 1000.0
    warnings: List[str] = field(default_factory=list)


def load_layout_from_coords_csv(csv_path: Path, sta_summary_path: Optional[Path] = None) -> LayoutData:
    """Load real physical coordinates exported by post_route_sta.tcl."""
    if not csv_path.is_file():
        return LayoutData(source=str(csv_path), warnings=[f"Missing coordinate CSV: {csv_path}"])
    cells: List[LayoutCell] = []
    min_x, min_y, max_x, max_y = 1e12, 1e12, -1e12, -1e12
    with csv_path.open("r", encoding="utf-8", errors="replace") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            try:
                x, y = float(row["x_um"]), float(row["y_um"])
                w, h = float(row["w_um"]), float(row["h_um"])
                cells.append(LayoutCell(
                    name=row["name"],
                    master=row.get("master", ""),
                    x_um=x, y_um=y, w_um=w, h_um=h,
                    orient=row.get("orient", "N"),
                    is_ff=row.get("is_ff", "0") == "1",
                    is_macro=(h > 10.0 or w > 20.0),
                ))
                min_x, min_y = min(min_x, x), min(min_y, y)
                max_x, max_y = max(max_x, x + w), max(max_y, y + h)
            except (KeyError, ValueError):
                continue

    die_bbox = (0.0, 0.0, max_x + 5.0, max_y + 5.0) if cells else (0.0, 0.0, 0.0, 0.0)
    core_bbox = (min_x, min_y, max_x, max_y) if cells else None

    if sta_summary_path and sta_summary_path.is_file():
        stxt = sta_summary_path.read_text(encoding="utf-8", errors="replace")
        md = re.search(r"===\s*DIE_BBOX_UM\s*===\s*\n\s*([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)", stxt)
        mc = re.search(r"===\s*CORE_BBOX_UM\s*===\s*\n\s*([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)", stxt)
        if md:
            die_bbox = tuple(float(md.group(i)) for i in range(1, 5))  # type: ignore[assignment]
        if mc:
            core_bbox = tuple(float(mc.group(i)) for i in range(1, 5))  # type: ignore[assignment]

    return LayoutData(source=str(csv_path), die_bbox=die_bbox, core_bbox=core_bbox, cells=cells)


def load_layout_from_def(def_path: Path, default_cell_w_um: float = 2.0, default_cell_h_um: float = 2.72) -> LayoutData:
    """
    Lightweight pure-Python DEF DIEAREA + COMPONENTS parser so real DEF layouts
    render natively inside SiliconClosure Studio with zero external binaries.
    """
    if not def_path.is_file():
        return LayoutData(source=str(def_path), warnings=[f"DEF file not found: {def_path}"])
    txt = def_path.read_text(encoding="utf-8", errors="replace")
    m_units = re.search(r"UNITS\s+DISTANCE\s+MICRONS\s+(\d+)", txt)
    dbu = float(m_units.group(1)) if m_units else 1000.0

    die_bbox = (0.0, 0.0, 0.0, 0.0)
    m_die = re.search(r"DIEAREA\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)", txt)
    if m_die:
        die_bbox = (
            int(m_die.group(1)) / dbu,
            int(m_die.group(2)) / dbu,
            int(m_die.group(3)) / dbu,
            int(m_die.group(4)) / dbu,
        )

    cells: List[LayoutCell] = []
    m_comp = re.search(r"COMPONENTS\s+\d+\s*;(.*?)END\s+COMPONENTS", txt, flags=re.DOTALL)
    if m_comp:
        comp_re = re.compile(
            r"-\s+(\S+)\s+(\S+).*?(?:PLACED|FIXED)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)\s*(\S+)",
            flags=re.DOTALL,
        )
        for m in comp_re.finditer(m_comp.group(1)):
            master = m.group(2)
            if any(tok in master.lower() for tok in ("fill", "decap", "tap", "endcap")):
                continue
            cells.append(LayoutCell(
                name=m.group(1),
                master=master,
                x_um=int(m.group(3)) / dbu,
                y_um=int(m.group(4)) / dbu,
                w_um=default_cell_w_um,
                h_um=default_cell_h_um,
                orient=m.group(5),
                is_ff=("__df" in master.lower() or "dff" in master.lower()),
            ))
    return LayoutData(source=str(def_path), die_bbox=die_bbox, core_bbox=None, cells=cells, dbu_per_micron=dbu)
