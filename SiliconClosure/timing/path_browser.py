# SPDX-License-Identifier: MIT
"""
SiliconClosure/timing/path_browser.py — Detailed OpenSTA timing path browser
parser (supporting BOTH OpenROAD 26Q4 `Fanout Cap Slew Delay Time ^ pin (cell)`
AND classic `pin (cell) slew delay time` formats) plus MCMM scenario matrix.

Never substitutes zero for missing timing metrics.
"""

from __future__ import annotations

import csv
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


FLOAT_RE = r"[-+]?(?:\d+\.\d+|\d+)(?:[eE][-+]?\d+)?"


@dataclass
class PathStep:
    pin: str
    cell_or_net: str
    fanout: Optional[int]
    cap_pf: Optional[float]
    slew_ns: Optional[float]
    incr_delay_ns: Optional[float]
    cum_delay_ns: Optional[float]
    edge: str = ""
    x_um: Optional[float] = None
    y_um: Optional[float] = None


@dataclass
class DetailedTimingPath:
    path_index: int
    startpoint: str
    endpoint: str
    path_group: str
    path_type: str
    corner: str
    slack_ns: Optional[float]
    status: str
    arrival_ns: Optional[float]
    required_ns: Optional[float]
    launch_clock_latency_ns: Optional[float]
    capture_clock_latency_ns: Optional[float]
    clock_uncertainty_ns: Optional[float]
    logic_stages: Optional[int]
    cell_delay_ns: Optional[float]
    net_delay_ns: Optional[float]
    steps: List[PathStep] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def load_cell_coords(coords_csv: Optional[Path]) -> Dict[str, Dict[str, Any]]:
    coords: Dict[str, Dict[str, Any]] = {}
    if not coords_csv or not coords_csv.is_file():
        return coords
    with coords_csv.open("r", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            try:
                raw_name = row["name"].replace("\\", "")
                coords[raw_name] = {
                    "master": row.get("master", ""),
                    "x_um": float(row["x_um"]),
                    "y_um": float(row["y_um"]),
                    "w_um": float(row["w_um"]),
                    "h_um": float(row["h_um"]),
                    "orient": row.get("orient", "N"),
                    "is_ff": row.get("is_ff", "0") == "1",
                }
            except (KeyError, ValueError):
                continue
    return coords


def _is_sequential(cell_type: str) -> bool:
    return bool(re.search(r"__(?:df|dl)|dff|sdff|latch", cell_type, re.IGNORECASE))


def _is_output_pin(pin_name: str, cell_type: str) -> bool:
    if "/" not in pin_name:
        return False
    p = pin_name.split("/")[-1].upper()
    if p in ("X", "Y", "Z", "ZN", "Q", "QN", "Q_N", "LO", "HI", "SUM", "COUT", "S", "CO"):
        return True
    if _is_sequential(cell_type) and p.startswith("Q"):
        return True
    return False


def parse_detailed_paths(
    report_text: str,
    *,
    corner: str = "typical",
    coords: Optional[Dict[str, Dict[str, Any]]] = None,
    max_paths: int = 40,
) -> List[DetailedTimingPath]:
    """
    Parse OpenSTA `report_checks` in BOTH:
      1. Modern OpenROAD 26Q4 column order: `[Fanout] [Cap] Slew Delay Time (^|v) pin (cell)`
      2. Classic column order: `pin (cell) [Slew] Delay Time (^|v)`
    """
    blocks = re.split(r"(?=^Startpoint:\s*)", report_text, flags=re.MULTILINE)
    paths: List[DetailedTimingPath] = []
    coord_map = coords or {}

    # Modern OpenROAD 26Q4 full_clock_expanded rows:
    modern_full_re = re.compile(
        rf"^\s*(\d+)\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s+(\^|v)\s+(\S+)\s+\(([^)]+)\)\s*$"
    )
    modern_short_re = re.compile(
        rf"^\s*({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s+(\^|v)\s+(\S+)\s+\(([^)]+)\)\s*$"
    )
    # Classic format rows:
    classic_net_re = re.compile(
        rf"^\s*(\S+)\s+\(net\)\s+(\d+)\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s*$"
    )
    classic_pin_re = re.compile(
        rf"^\s*(\S+)\s+\(([^)]+)\)\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s*(\^|v)?\s*$"
    )

    for idx, blk in enumerate(blocks):
        if not blk.strip().startswith("Startpoint:"):
            continue
        sp = re.search(r"Startpoint:\s*(\S+)", blk)
        ep = re.search(r"Endpoint:\s*(\S+)", blk)
        pg = re.search(r"Path Group:\s*(\S+)", blk)
        pt = re.search(r"Path Type:\s*(\S+)", blk)
        sl = re.search(rf"({FLOAT_RE})\s+slack\s+\((MET|VIOLATED)\)", blk, re.IGNORECASE)
        arr = re.search(rf"({FLOAT_RE})\s+data arrival time", blk, re.IGNORECASE)
        req = re.search(rf"({FLOAT_RE})\s+data required time", blk, re.IGNORECASE)
        unc = re.search(rf"^\s*({FLOAT_RE})\s+{FLOAT_RE}\s+clock uncertainty", blk, re.IGNORECASE | re.MULTILINE)
        if not unc:
            unc = re.search(rf"^\s*({FLOAT_RE})\s+clock uncertainty", blk, re.IGNORECASE | re.MULTILINE)
        clks = re.findall(rf"^\s*({FLOAT_RE})\s+{FLOAT_RE}\s+clock network delay", blk, re.IGNORECASE | re.MULTILINE)

        steps: List[PathStep] = []
        seen_comb_insts: set = set()
        cell_delay = 0.0
        net_delay = 0.0
        has_delay_samples = False
        in_data = False
        seen_launch_src = False

        for line in blk.splitlines():
            if "-------" in line:
                # Only the FIRST dashed separator enters the launch+data section;
                # subsequent separators enter the slack summary section.
                in_data = (not seen_launch_src) and (not in_data)
                continue
            if "data arrival time" in line or "data required time" in line:
                in_data = False
                continue

            # Parse modern OpenROAD 26Q4 rows FIRST
            mm_full = modern_full_re.match(line)
            if mm_full:
                fo = int(mm_full.group(1))
                cap = float(mm_full.group(2))
                slew = float(mm_full.group(3))
                d_inc = float(mm_full.group(4))
                d_cum = float(mm_full.group(5))
                edge = mm_full.group(6)
                pin_name = mm_full.group(7).replace("\\", "")
                cell_type = mm_full.group(8)
                inst = pin_name.split("/")[0] if "/" in pin_name else pin_name
                xy = coord_map.get(inst)
                if in_data:
                    if cell_type.lower() == "in" and "clk" not in pin_name.lower():
                        seen_launch_src = True
                    elif _is_sequential(cell_type) and _is_output_pin(pin_name, cell_type):
                        seen_launch_src = True
                        cell_delay += max(0.0, d_inc)
                        has_delay_samples = True
                    elif seen_launch_src and cell_type.lower() != "out":
                        has_delay_samples = True
                        if _is_output_pin(pin_name, cell_type):
                            cell_delay += max(0.0, d_inc)
                        else:
                            net_delay += max(0.0, d_inc)
                        if not _is_sequential(cell_type):
                            seen_comb_insts.add(inst)
                steps.append(PathStep(
                    pin=pin_name, cell_or_net=cell_type, fanout=fo, cap_pf=cap,
                    slew_ns=slew, incr_delay_ns=d_inc, cum_delay_ns=d_cum,
                    edge=edge, x_um=xy["x_um"] if xy else None, y_um=xy["y_um"] if xy else None,
                ))
                continue

            mm_short = modern_short_re.match(line)
            if mm_short:
                slew = float(mm_short.group(1))
                d_inc = float(mm_short.group(2))
                d_cum = float(mm_short.group(3))
                edge = mm_short.group(4)
                pin_name = mm_short.group(5)
                cell_type = mm_short.group(6)
                inst = pin_name.split("/")[0] if "/" in pin_name else pin_name
                xy = coord_map.get(inst)
                if in_data and seen_launch_src:
                    has_delay_samples = True
                    if cell_type.lower() == "out" or not _is_output_pin(pin_name, cell_type):
                        net_delay += max(0.0, d_inc)
                    else:
                        cell_delay += max(0.0, d_inc)
                    if cell_type.lower() not in ("in", "out") and not _is_sequential(cell_type):
                        seen_comb_insts.add(inst)
                steps.append(PathStep(
                    pin=pin_name, cell_or_net=cell_type, fanout=None, cap_pf=None,
                    slew_ns=slew, incr_delay_ns=d_inc, cum_delay_ns=d_cum,
                    edge=edge, x_um=xy["x_um"] if xy else None, y_um=xy["y_um"] if xy else None,
                ))
                continue

            # Classic format fallback
            mc_net = classic_net_re.match(line)
            if mc_net:
                d_inc = float(mc_net.group(5))
                if in_data:
                    net_delay += max(0.0, d_inc)
                    has_delay_samples = True
                steps.append(PathStep(
                    pin=mc_net.group(1), cell_or_net="net",
                    fanout=int(mc_net.group(2)), cap_pf=float(mc_net.group(3)),
                    slew_ns=float(mc_net.group(4)), incr_delay_ns=d_inc,
                    cum_delay_ns=float(mc_net.group(6)),
                ))
                continue

            mc_pin = classic_pin_re.match(line)
            if mc_pin:
                pin_name, cell_type = mc_pin.group(1), mc_pin.group(2)
                slew, d_inc, d_cum = float(mc_pin.group(3)), float(mc_pin.group(4)), float(mc_pin.group(5))
                inst = pin_name.split("/")[0] if "/" in pin_name else pin_name
                xy = coord_map.get(inst)
                if in_data and cell_type.lower() not in ("in", "out"):
                    cell_delay += max(0.0, d_inc)
                    has_delay_samples = True
                    if not _is_sequential(cell_type):
                        seen_comb_insts.add(inst)
                steps.append(PathStep(
                    pin=pin_name, cell_or_net=cell_type, fanout=None, cap_pf=None,
                    slew_ns=slew, incr_delay_ns=d_inc, cum_delay_ns=d_cum,
                    edge=mc_pin.group(6) or "",
                    x_um=xy["x_um"] if xy else None, y_um=xy["y_um"] if xy else None,
                ))

        # Extract launch clock latency (real launch FF /CLK arrival when reported)
        launch_lat = None
        for st in steps:
            if _is_sequential(st.cell_or_net) and st.pin.upper().endswith("/CLK") and st.cum_delay_ns is not None:
                launch_lat = st.cum_delay_ns
                break
        if launch_lat is None and len(clks) >= 1:
            launch_lat = float(clks[0])
        cap_lat = float(clks[0]) if len(clks) == 1 else (float(clks[1]) if len(clks) >= 2 else None)

        paths.append(DetailedTimingPath(
            path_index=idx,
            startpoint=sp.group(1) if sp else "unknown",
            endpoint=ep.group(1) if ep else "unknown",
            path_group=pg.group(1) if pg else "clk",
            path_type=pt.group(1) if pt else "max",
            corner=corner,
            slack_ns=float(sl.group(1)) if sl else None,
            status=sl.group(2).upper() if sl else "UNKNOWN",
            arrival_ns=float(arr.group(1)) if arr else None,
            required_ns=float(req.group(1)) if req else None,
            launch_clock_latency_ns=launch_lat,
            capture_clock_latency_ns=cap_lat,
            clock_uncertainty_ns=abs(float(unc.group(1))) if unc else None,
            logic_stages=len(seen_comb_insts) if steps else None,
            cell_delay_ns=round(cell_delay, 4) if has_delay_samples else None,
            net_delay_ns=round(net_delay, 4) if has_delay_samples else None,
            steps=steps,
        ))
        if len(paths) >= max_paths:
            break

    sync = sorted([p for p in paths if p.path_group.lower() != "asynchronous"], key=lambda p: p.slack_ns if p.slack_ns is not None else 1e9)
    asyn = sorted([p for p in paths if p.path_group.lower() == "asynchronous"], key=lambda p: p.slack_ns if p.slack_ns is not None else 1e9)
    return sync + asyn


@dataclass
class McmmScenario:
    name: str
    mode: str
    process_corner: str
    voltage_v: Optional[float]
    temperature_c: Optional[float]
    liberty_file: str
    rc_corner: str
    sdc_file: str
    mandatory: bool = True
    setup_wns_ns: Optional[float] = None
    setup_tns_ns: Optional[float] = None
    hold_wns_ns: Optional[float] = None
    hold_tns_ns: Optional[float] = None
    violating_endpoints: Optional[int] = None
    status: str = "PENDING"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def evaluate_mcmm_matrix(scenarios: List[McmmScenario]) -> Dict[str, Any]:
    if not scenarios:
        return {"mcmm_closed": False, "worst_setup_scenario": None, "worst_hold_scenario": None, "reason": "no_scenarios_configured"}
    mandatory = [s for s in scenarios if s.mandatory]
    incomplete = [s.name for s in mandatory if s.status not in ("PASS", "FAIL")]
    failed = [s.name for s in mandatory if s.status == "FAIL"]

    setup_candidates = [s for s in scenarios if s.setup_wns_ns is not None]
    hold_candidates = [s for s in scenarios if s.hold_wns_ns is not None]
    worst_setup = min(setup_candidates, key=lambda s: s.setup_wns_ns) if setup_candidates else None  # type: ignore[arg-type,return-value]
    worst_hold = min(hold_candidates, key=lambda s: s.hold_wns_ns) if hold_candidates else None  # type: ignore[arg-type,return-value]

    mcmm_closed = (
        len(mandatory) > 0
        and not incomplete
        and not failed
        and worst_setup is not None and worst_setup.setup_wns_ns is not None and worst_setup.setup_wns_ns >= 0
        and worst_hold is not None and worst_hold.hold_wns_ns is not None and worst_hold.hold_wns_ns >= 0
    )
    return {
        "mcmm_closed": mcmm_closed,
        "mandatory_count": len(mandatory),
        "incomplete_mandatory": incomplete,
        "failed_mandatory": failed,
        "worst_setup_scenario": worst_setup.name if worst_setup else None,
        "worst_setup_wns_ns": worst_setup.setup_wns_ns if worst_setup else None,
        "worst_hold_scenario": worst_hold.name if worst_hold else None,
        "worst_hold_wns_ns": worst_hold.hold_wns_ns if worst_hold else None,
    }
