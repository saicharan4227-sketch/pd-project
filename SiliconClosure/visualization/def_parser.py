# SPDX-License-Identifier: MIT
"""
SiliconClosure/visualization/def_parser.py — Engineering-grade real physical
layout parser for DEF, LEF, OpenDB cell_coords.csv, and OpenROAD DRC reports.

Extracts ONLY genuine EDA geometry:
  - DIEAREA & exact CORE bounding box from ROW definitions / sta_summary.rpt
  - ROW placement rows & site widths
  - LEF standard-cell / macro dimensions (`MACRO <name> ... SIZE w BY h ;`)
  - COMPONENTS with exact category (ff, buf, inv, macro, tap_fill, std)
  - PINS (IO signal & power/ground pins with exact layer and bbox)
  - SPECIALNETS (real VDD/VSS power rails, stripes, and vias)
  - NETS (real routed Manhattan metal segments on li1/met1..met5, RECT patches, vias)
  - BLOCKAGES (placement/routing blockages when present)
  - DRC violation markers parsed from OpenROAD DRT report files

Never invents artificial routing wires or synthetic chip geometry.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass
class LayoutRow:
    name: str
    site: str
    x_um: float
    y_um: float
    w_um: float
    h_um: float
    orient: str


@dataclass
class LayoutCell:
    name: str
    master: str
    x_um: float
    y_um: float
    w_um: float
    h_um: float
    orient: str = "N"
    category: str = "std"  # "std" | "ff" | "buf" | "inv" | "macro" | "tap_fill"
    is_ff: bool = False
    is_macro: bool = False


@dataclass
class LayoutPin:
    name: str
    net: str
    layer: str
    direction: str
    use: str
    x_um: float
    y_um: float
    x0_um: float
    y0_um: float
    x1_um: float
    y1_um: float


@dataclass
class WireSegment:
    net: str
    layer: str
    x0_um: float
    y0_um: float
    x1_um: float
    y1_um: float
    width_um: float = 0.14
    is_special: bool = False  # True for VDD/VSS power grid
    shape: str = ""  # STRIPE | FOLLOWPIN | RING | ""
    use: str = "SIGNAL"  # SIGNAL | CLOCK | POWER | GROUND


@dataclass
class ViaPoint:
    net: str
    layer: str
    via_name: str
    x_um: float
    y_um: float
    is_special: bool = False


@dataclass
class DrcMarker:
    rule: str
    layer: str
    x0_um: float
    y0_um: float
    x1_um: float
    y1_um: float
    message: str = ""


@dataclass
class LayoutData:
    source: str
    die_bbox: Tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    core_bbox: Optional[Tuple[float, float, float, float]] = None
    rows: List[LayoutRow] = field(default_factory=list)
    cells: List[LayoutCell] = field(default_factory=list)
    pins: List[LayoutPin] = field(default_factory=list)
    wires: List[WireSegment] = field(default_factory=list)
    vias: List[ViaPoint] = field(default_factory=list)
    drc_markers: List[DrcMarker] = field(default_factory=list)
    metal_layers: List[str] = field(default_factory=list)
    dbu_per_micron: float = 1000.0
    warnings: List[str] = field(default_factory=list)
    has_routing: bool = False
    cell_dims_source: str = "fallback"


# Default visual widths (µm) strictly for rendering centerlines when DEF omits explicit width
_DEFAULT_LAYER_WIDTH_UM: Dict[str, float] = {
    "li1": 0.17, "met1": 0.14, "met2": 0.14, "met3": 0.30,
    "met4": 0.30, "met5": 1.60, "metal1": 0.14, "metal2": 0.14,
    "metal3": 0.20, "metal4": 0.28, "metal5": 0.40,
}


def classify_cell_master(master: str) -> str:
    low = master.lower()
    if any(t in low for t in ("fill", "decap", "tap", "endcap")):
        return "tap_fill"
    if any(t in low for t in ("sram", "macro", "pll", "rom", "rf_")):
        return "macro"
    if "__df" in low or "dff" in low or "sdff" in low or "__dl" in low:
        return "ff"
    if "clkbuf" in low or "__buf" in low or "buf_" in low or low.startswith("buf"):
        return "buf"
    if "clkinv" in low or "__inv" in low or "inv_" in low or low.startswith("inv"):
        return "inv"
    return "std"


def parse_lef_macro_sizes(lef_paths: List[Path]) -> Dict[str, Tuple[float, float]]:
    """Extract real MACRO WIDTH x HEIGHT (µm) from one or more LEF files."""
    sizes: Dict[str, Tuple[float, float]] = {}
    macro_re = re.compile(r"^\s*MACRO\s+(\S+)(.*?)^\s*END\s+\1\b", re.MULTILINE | re.DOTALL)
    size_re = re.compile(r"\bSIZE\s+([\d.]+)\s+BY\s+([\d.]+)\s*;", re.IGNORECASE)
    for lp in lef_paths:
        if not lp.is_file():
            continue
        txt = lp.read_text(encoding="utf-8", errors="replace")
        for m in macro_re.finditer(txt):
            sm = size_re.search(m.group(2))
            if sm:
                sizes[m.group(1)] = (float(sm.group(1)), float(sm.group(2)))
    return sizes


def _parse_bbox_from_sta_summary(path: Optional[Path]) -> Tuple[Optional[Tuple[float, float, float, float]], Optional[Tuple[float, float, float, float]]]:
    if not path or not path.is_file():
        return None, None
    stxt = path.read_text(encoding="utf-8", errors="replace")
    die = core = None
    md = re.search(r"===\s*DIE_BBOX_UM\s*===\s*\n\s*([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)", stxt)
    mc = re.search(r"===\s*CORE_BBOX_UM\s*===\s*\n\s*([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)", stxt)
    if md:
        die = tuple(float(md.group(i)) for i in range(1, 5))  # type: ignore[assignment]
    if mc:
        core = tuple(float(mc.group(i)) for i in range(1, 5))  # type: ignore[assignment]
    return die, core


def load_cell_dims_from_csv(csv_path: Optional[Path]) -> Tuple[Dict[str, Tuple[float, float]], Dict[str, Tuple[float, float]]]:
    """Return (by_instance_name, by_master_name) real cell sizes from OpenDB CSV."""
    by_inst: Dict[str, Tuple[float, float]] = {}
    by_master: Dict[str, Tuple[float, float]] = {}
    if not csv_path or not csv_path.is_file():
        return by_inst, by_master
    with csv_path.open("r", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            try:
                w, h = float(row["w_um"]), float(row["h_um"])
                by_inst[row["name"]] = (w, h)
                if row.get("master"):
                    by_master[row["master"]] = (w, h)
            except (KeyError, ValueError):
                continue
    return by_inst, by_master


def _parse_routing_stmt(
    stmt: str,
    *,
    net_name: str,
    dbu: float,
    is_special: bool,
    use: str,
    wires_out: List[WireSegment],
    vias_out: List[ViaPoint],
    layers_seen: set,
    max_wires: int,
) -> None:
    """
    Parse OpenROAD DEF `+ ROUTED` / `NEW` clauses faithfully, honoring `*`
    coordinate carryover, optional explicit width, `SHAPE`, `RECT`, and vias.
    """
    # Split clauses on `+ ROUTED` / `+ FIXED` / `NEW`
    parts = re.split(r"(?:\bNEW|\+\s*(?:ROUTED|FIXED|COVER))\s+", stmt)
    for part in parts[1:]:
        if len(wires_out) >= max_wires:
            return
        toks = part.strip().rstrip(";").split()
        if not toks:
            continue
        layer = toks[0]
        idx = 1
        width_um = _DEFAULT_LAYER_WIDTH_UM.get(layer.lower(), 0.14)
        shape = ""

        # Optional width integer right after layer name
        if idx < len(toks) and re.fullmatch(r"\d+", toks[idx]):
            w_val = int(toks[idx])
            if w_val > 0:
                width_um = w_val / dbu
            idx += 1

        # Optional + SHAPE <name> or + VIRTUAL
        while idx < len(toks):
            if toks[idx] == "+" and idx + 2 < len(toks) and toks[idx + 1] == "SHAPE":
                shape = toks[idx + 2]
                idx += 3
            elif toks[idx] == "+" and idx + 1 < len(toks) and toks[idx + 1] == "VIRTUAL":
                idx += 2
            elif toks[idx] == "+" and idx + 1 < len(toks) and toks[idx + 1] == "STYLE":
                idx += 3
            else:
                break

        # Collect points `( x y )` or `RECT ( x0 y0 x1 y1 )` or trailing via name
        prev_x: Optional[float] = None
        prev_y: Optional[float] = None
        pts: List[Tuple[float, float]] = []
        while idx < len(toks):
            tok = toks[idx]
            if tok == "RECT" and idx + 6 < len(toks) and toks[idx + 1] == "(":
                try:
                    rx0, ry0, rx1, ry1 = (int(toks[idx + 2 + k]) / dbu for k in range(4))
                    if prev_x is not None and prev_y is not None:
                        wires_out.append(WireSegment(
                            net=net_name, layer=layer,
                            x0_um=prev_x + rx0, y0_um=prev_y + ry0,
                            x1_um=prev_x + rx1, y1_um=prev_y + ry1,
                            width_um=max(abs(rx1 - rx0), abs(ry1 - ry0)),
                            is_special=is_special, shape=shape or "RECT", use=use,
                        ))
                        layers_seen.add(layer)
                except ValueError:
                    pass
                idx += 7
                continue
            if tok == "(":
                # Consume up to `)`
                try:
                    end_i = toks.index(")", idx + 1)
                except ValueError:
                    break
                coords = toks[idx + 1 : end_i]
                if len(coords) >= 2:
                    xs, ys = coords[0], coords[1]
                    x = prev_x if xs == "*" else int(xs) / dbu
                    y = prev_y if ys == "*" else int(ys) / dbu
                    if x is not None and y is not None:
                        pts.append((x, y))
                        prev_x, prev_y = x, y
                idx = end_i + 1
                continue
            # Trailing via identifier (e.g. M1M2_PR, L1M1_PR_MR, via4_5_...)
            if tok not in (";", "+") and prev_x is not None and prev_y is not None:
                vias_out.append(ViaPoint(
                    net=net_name, layer=layer, via_name=tok,
                    x_um=prev_x, y_um=prev_y, is_special=is_special,
                ))
            idx += 1

        if len(pts) >= 2:
            layers_seen.add(layer)
            for a, b in zip(pts, pts[1:]):
                wires_out.append(WireSegment(
                    net=net_name, layer=layer,
                    x0_um=a[0], y0_um=a[1], x1_um=b[0], y1_um=b[1],
                    width_um=width_um, is_special=is_special, shape=shape, use=use,
                ))


def parse_drc_report(drc_path: Optional[Path]) -> List[DrcMarker]:
    markers: List[DrcMarker] = []
    if not drc_path or not drc_path.is_file():
        return markers
    txt = drc_path.read_text(encoding="utf-8", errors="replace")
    cur_rule = "DRC"
    for line in txt.splitlines():
        mr = re.match(r"^\s*\[INFO\]\s*violation type:\s*(.+)", line, flags=re.IGNORECASE)
        if mr:
            cur_rule = mr.group(1).strip()
            continue
        mb = re.search(r"bbox\s*=?\s*\(\s*([\d.\-]+)\s*,\s*([\d.\-]+)\s*\)\s*-\s*\(\s*([\d.\-]+)\s*,\s*([\d.\-]+)\s*\)(?:\s*on\s*layer\s*(\S+))?", line, flags=re.IGNORECASE)
        if mb:
            markers.append(DrcMarker(
                rule=cur_rule,
                layer=mb.group(5) or "unknown",
                x0_um=float(mb.group(1)),
                y0_um=float(mb.group(2)),
                x1_um=float(mb.group(3)),
                y1_um=float(mb.group(4)),
                message=line.strip(),
            ))
    return markers


def load_layout_from_coords_csv(csv_path: Path, sta_summary_path: Optional[Path] = None) -> LayoutData:
    if not csv_path.is_file():
        return LayoutData(source=str(csv_path), warnings=[f"Missing coordinate CSV: {csv_path}"])
    cells: List[LayoutCell] = []
    min_x, min_y, max_x, max_y = 1e12, 1e12, -1e12, -1e12
    with csv_path.open("r", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            try:
                x, y = float(row["x_um"]), float(row["y_um"])
                w, h = float(row["w_um"]), float(row["h_um"])
                master = row.get("master", "")
                cat = classify_cell_master(master)
                cells.append(LayoutCell(
                    name=row["name"], master=master,
                    x_um=x, y_um=y, w_um=w, h_um=h,
                    orient=row.get("orient", "N"),
                    category=cat,
                    is_ff=(cat == "ff" or row.get("is_ff", "0") == "1"),
                    is_macro=(cat == "macro" or h > 10.0 or w > 20.0),
                ))
                min_x, min_y = min(min_x, x), min(min_y, y)
                max_x, max_y = max(max_x, x + w), max(max_y, y + h)
            except (KeyError, ValueError):
                continue

    die_s, core_s = _parse_bbox_from_sta_summary(sta_summary_path)
    die_bbox = die_s or ((0.0, 0.0, max_x + 5.0, max_y + 5.0) if cells else (0.0, 0.0, 0.0, 0.0))
    core_bbox = core_s or ((min_x, min_y, max_x, max_y) if cells else None)
    return LayoutData(
        source=str(csv_path), die_bbox=die_bbox, core_bbox=core_bbox,
        cells=cells, has_routing=False, cell_dims_source="opendb_csv",
    )


def load_layout_from_def(
    def_path: Path,
    *,
    lef_paths: Optional[List[Path]] = None,
    coords_csv: Optional[Path] = None,
    sta_summary_path: Optional[Path] = None,
    drc_report_path: Optional[Path] = None,
    include_fillers: bool = False,
    max_wires: int = 80000,
) -> LayoutData:
    """
    Parse real OpenROAD DEF including DIEAREA, ROWS (exact core bbox), COMPONENTS
    (real LEF/CSV sizes), PINS, SPECIALNETS (VDD/VSS power grid), NETS (actual
    routed metal segments & vias), and optional DRT DRC markers.
    """
    if not def_path.is_file():
        return LayoutData(source=str(def_path), warnings=[f"DEF file not found: {def_path}"])

    txt = def_path.read_text(encoding="utf-8", errors="replace")
    warnings: List[str] = []

    m_units = re.search(r"UNITS\s+DISTANCE\s+MICRONS\s+(\d+)", txt)
    dbu = float(m_units.group(1)) if m_units else 1000.0

    # Auto-discover sibling sta_reports/cell_coords.csv & sta_summary.rpt when present
    if coords_csv is None:
        cand_csv = def_path.parent / "sta_reports" / "cell_coords.csv"
        if cand_csv.is_file():
            coords_csv = cand_csv
    if sta_summary_path is None:
        cand_sum = def_path.parent / "sta_reports" / "sta_summary.rpt"
        if not cand_sum.is_file():
            cand_sum = def_path.parent / "sta_reports" / "stage_summary.rpt"
        if cand_sum.is_file():
            sta_summary_path = cand_sum

    # 1. Die area
    die_bbox = (0.0, 0.0, 0.0, 0.0)
    m_die = re.search(r"DIEAREA\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)", txt)
    if m_die:
        die_bbox = tuple(int(m_die.group(i)) / dbu for i in range(1, 5))  # type: ignore[assignment]

    # 2. Rows -> exact core bbox
    rows: List[LayoutRow] = []
    row_re = re.compile(
        r"^ROW\s+(\S+)\s+(\S+)\s+(-?\d+)\s+(-?\d+)\s+(\S+)\s+DO\s+(\d+)\s+BY\s+(\d+)\s+STEP\s+(\d+)\s+(\d+)",
        flags=re.MULTILINE,
    )
    row_list = list(row_re.finditer(txt))
    # Estimate row height from vertical spacing between consecutive rows
    ys = sorted({int(m.group(4)) / dbu for m in row_list})
    row_h = round(ys[1] - ys[0], 4) if len(ys) >= 2 else 2.72
    core_min_x = core_min_y = 1e12
    core_max_x = core_max_y = -1e12
    for m in row_list:
        rx, ry = int(m.group(3)) / dbu, int(m.group(4)) / dbu
        count_x = int(m.group(6))
        step_x = int(m.group(8)) / dbu
        rw = count_x * (step_x if step_x > 0 else 0.46)
        rows.append(LayoutRow(name=m.group(1), site=m.group(2), x_um=rx, y_um=ry, w_um=rw, h_um=row_h, orient=m.group(5)))
        core_min_x = min(core_min_x, rx)
        core_min_y = min(core_min_y, ry)
        core_max_x = max(core_max_x, rx + rw)
        core_max_y = max(core_max_y, ry + row_h)

    die_s, core_s = _parse_bbox_from_sta_summary(sta_summary_path)
    if die_bbox == (0.0, 0.0, 0.0, 0.0) and die_s:
        die_bbox = die_s
    core_bbox = core_s or ((core_min_x, core_min_y, core_max_x, core_max_y) if rows else None)

    # 3. Real cell dimensions (LEF takes priority, then OpenDB CSV, else documented fallback)
    lef_sizes = parse_lef_macro_sizes(lef_paths or [])
    inst_dims, master_dims = load_cell_dims_from_csv(coords_csv)
    if lef_sizes:
        dims_src = "lef"
    elif master_dims:
        dims_src = "opendb_csv"
    else:
        dims_src = "fallback_estimate"
        warnings.append("Real LEF / cell_coords.csv unavailable; using approximate site-based cell sizes.")

    # 4. Components
    cells: List[LayoutCell] = []
    m_comp = re.search(r"COMPONENTS\s+\d+\s*;(.*?)END\s+COMPONENTS", txt, flags=re.DOTALL)
    if m_comp:
        comp_re = re.compile(
            r"-\s+(\S+)\s+(\S+).*?(?:PLACED|FIXED)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)\s*(\S+)",
            flags=re.DOTALL,
        )
        for m in comp_re.finditer(m_comp.group(1)):
            name = m.group(1).replace("\\", "")
            master = m.group(2)
            cat = classify_cell_master(master)
            if cat == "tap_fill" and not include_fillers:
                continue
            dims = lef_sizes.get(master) or inst_dims.get(name) or master_dims.get(master)
            if dims:
                cw, ch = dims
            else:
                cw, ch = (2.3, row_h) if cat == "ff" else (1.38, row_h)
            cells.append(LayoutCell(
                name=name, master=master,
                x_um=int(m.group(3)) / dbu,
                y_um=int(m.group(4)) / dbu,
                w_um=cw, h_um=ch, orient=m.group(5),
                category=cat, is_ff=(cat == "ff"),
                is_macro=(cat == "macro" or ch > 10.0),
            ))

    # 5. IO Pins
    pins: List[LayoutPin] = []
    m_pins = re.search(r"PINS\s+\d+\s*;(.*?)END\s+PINS", txt, flags=re.DOTALL)
    if m_pins:
        for blk in re.split(r"(?=^\s*-\s+)", m_pins.group(1), flags=re.MULTILINE):
            mp = re.match(r"\s*-\s+(\S+)\s+\+\s+NET\s+(\S+)", blk)
            if not mp:
                continue
            pname, pnet = mp.group(1), mp.group(2)
            md = re.search(r"\+\s+DIRECTION\s+(\S+)", blk)
            mu = re.search(r"\+\s+USE\s+(\S+)", blk)
            ml = re.search(r"\+\s+LAYER\s+(\S+)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)", blk)
            mpl = re.search(r"\+\s+(?:PLACED|FIXED)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)", blk)
            if ml and mpl:
                px, py = int(mpl.group(1)) / dbu, int(mpl.group(2)) / dbu
                dx0, dy0, dx1, dy1 = (int(ml.group(i)) / dbu for i in range(2, 6))
                pins.append(LayoutPin(
                    name=pname, net=pnet, layer=ml.group(1),
                    direction=md.group(1) if md else "INOUT",
                    use=mu.group(1) if mu else "SIGNAL",
                    x_um=px, y_um=py,
                    x0_um=px + dx0, y0_um=py + dy0,
                    x1_um=px + dx1, y1_um=py + dy1,
                ))

    # 6. SPECIALNETS (real VDD/VSS power grid)
    wires: List[WireSegment] = []
    vias: List[ViaPoint] = []
    layers_seen: set = set()
    m_sp = re.search(r"SPECIALNETS\s+\d+\s*;(.*?)END\s+SPECIALNETS", txt, flags=re.DOTALL)
    if m_sp:
        for blk in re.split(r";\s*\n(?=\s*-\s+|\s*$)", m_sp.group(1)):
            ms = re.match(r"\s*-\s+(\S+)", blk)
            if not ms:
                continue
            snet = ms.group(1)
            mu = re.search(r"\+\s+USE\s+(\S+)", blk)
            use = mu.group(1) if mu else ("POWER" if "vdd" in snet.lower() else "GROUND")
            _parse_routing_stmt(
                blk, net_name=snet, dbu=dbu, is_special=True, use=use,
                wires_out=wires, vias_out=vias, layers_seen=layers_seen, max_wires=max_wires,
            )

    # 7. NETS (real signal & clock routed geometries!)
    m_nets = re.search(r"(?<!SPECIAL)NETS\s+\d+\s*;(.*?)END\s+NETS", txt, flags=re.DOTALL)
    if m_nets:
        for blk in re.split(r";\s*\n(?=\s*-\s+|\s*$)", m_nets.group(1)):
            mn = re.match(r"\s*-\s+(\S+)", blk)
            if not mn or "+ ROUTED" not in blk:
                continue
            nname = mn.group(1).replace("\\", "")
            mu = re.search(r"\+\s+USE\s+(\S+)", blk)
            use = mu.group(1) if mu else ("CLOCK" if "clk" in nname.lower() else "SIGNAL")
            _parse_routing_stmt(
                blk, net_name=nname, dbu=dbu, is_special=False, use=use,
                wires_out=wires, vias_out=vias, layers_seen=layers_seen, max_wires=max_wires,
            )

    drc_markers = parse_drc_report(drc_report_path)
    if len(wires) >= max_wires:
        warnings.append(f"Displayed wires capped at {max_wires} segments to protect 8 GB RAM responsiveness.")

    layer_order = ["li1", "met1", "met2", "met3", "met4", "met5", "metal1", "metal2", "metal3", "metal4", "metal5"]
    ordered_layers = [l for l in layer_order if l in layers_seen] + sorted(l for l in layers_seen if l not in layer_order)

    return LayoutData(
        source=str(def_path),
        die_bbox=die_bbox,
        core_bbox=core_bbox,
        rows=rows,
        cells=cells,
        pins=pins,
        wires=wires,
        vias=vias,
        drc_markers=drc_markers,
        metal_layers=ordered_layers,
        dbu_per_micron=dbu,
        warnings=warnings,
        has_routing=any(not w.is_special for w in wires),
        cell_dims_source=dims_src,
    )
