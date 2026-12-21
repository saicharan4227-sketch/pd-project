# SPDX-License-Identifier: MIT
"""
SiliconClosure/timing/path_browser.py — Detailed OpenSTA timing path browser
parser and real-corner MCMM scenario matrix evaluator.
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
    logic_stages: int
    cell_delay_ns: float
    net_delay_ns: float
    steps: List[PathStep] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def load_cell_coords(coords_csv: Optional[Path]) -> Dict[str, Dict[str, Any]]:
    coords: Dict[str, Dict[str, Any]] = {}
    if not coords_csv or not coords_csv.is_file():
        return coords
    with coords_csv.open("r", encoding="utf-8", errors="replace") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            try:
                coords[row["name"]] = {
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


def parse_detailed_paths(
    report_text: str,
    *,
    corner: str = "typical",
    coords: Optional[Dict[str, Dict[str, Any]]] = None,
    max_paths: int = 40,
) -> List[DetailedTimingPath]:
    """Parse OpenSTA `report_checks -format full_clock_expanded -fields {slew cap input_pin fanout}`."""
    blocks = re.split(r"(?=^Startpoint:\s*)", report_text, flags=re.MULTILINE)
    paths: List[DetailedTimingPath] = []
    coord_map = coords or {}

    step_net_re = re.compile(
        rf"^\s*(\S+)\s+\(net\)\s+(\d+)\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s*$"
    )
    step_pin_re = re.compile(
        rf"^\s*(\S+)\s+\(([^)]+)\)\s+({FLOAT_RE})\s+({FLOAT_RE})\s+({FLOAT_RE})\s*(\^|v)?\s*$"
    )
    step_pin_simple_re = re.compile(
        rf"^\s*(\S+)\s+\(([^)]+)\)\s+({FLOAT_RE})\s+({FLOAT_RE})\s*(\^|v)?\s*$"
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
        clks = re.findall(rf"({FLOAT_RE})\s+clock network delay", blk, re.IGNORECASE)

        steps: List[PathStep] = []
        seen_insts = set()
        cell_delay = 0.0
        net_delay = 0.0
        in_data_section = False

        for line in blk.splitlines():
            if "-------" in line:
                in_data_section = True
                continue
            if "data arrival time" in line or "data required time" in line:
                in_data_section = False
                continue

            m_net = step_net_re.match(line)
            if m_net:
                d_inc = float(m_net.group(5))
                if in_data_section:
                    net_delay += max(0.0, d_inc)
                steps.append(PathStep(
                    pin=m_net.group(1),
                    cell_or_net="net",
                    fanout=int(m_net.group(2)),
                    cap_pf=float(m_net.group(3)),
                    slew_ns=float(m_net.group(4)),
                    incr_delay_ns=d_inc,
                    cum_delay_ns=float(m_net.group(6)),
                ))
                continue

            m_pin = step_pin_re.match(line)
            if m_pin:
                pin_name = m_pin.group(1)
                cell_type = m_pin.group(2)
                slew, d_inc, d_cum = float(m_pin.group(3)), float(m_pin.group(4)), float(m_pin.group(5))
                inst = pin_name.split("/")[0] if "/" in pin_name else pin_name
                if in_data_section and cell_type not in ("in", "out"):
                    cell_delay += max(0.0, d_inc)
                    if inst not in seen_insts and not re.search(r"__(?:df|dl)|dff", cell_type, re.IGNORECASE):
                        seen_insts.add(inst)
                xy = coord_map.get(inst)
                steps.append(PathStep(
                    pin=pin_name,
                    cell_or_net=cell_type,
                    fanout=None,
                    cap_pf=None,
                    slew_ns=slew,
                    incr_delay_ns=d_inc,
                    cum_delay_ns=d_cum,
                    edge=m_pin.group(6) or "",
                    x_um=xy["x_um"] if xy else None,
                    y_um=xy["y_um"] if xy else None,
                ))
                continue

            m_simp = step_pin_simple_re.match(line)
            if m_simp:
                pin_name = m_simp.group(1)
                cell_type = m_simp.group(2)
                if cell_type.lower() in ("net", "in", "out"):
                    continue
                d_inc, d_cum = float(m_simp.group(3)), float(m_simp.group(4))
                inst = pin_name.split("/")[0] if "/" in pin_name else pin_name
                if in_data_section:
                    cell_delay += max(0.0, d_inc)
                    if not re.search(r"__(?:df|dl)|dff", cell_type, re.IGNORECASE):
                        seen_insts.add(inst)
                xy = coord_map.get(inst)
                steps.append(PathStep(
                    pin=pin_name,
                    cell_or_net=cell_type,
                    fanout=None,
                    cap_pf=None,
                    slew_ns=None,
                    incr_delay_ns=d_inc,
                    cum_delay_ns=d_cum,
                    edge=m_simp.group(5) or "",
                    x_um=xy["x_um"] if xy else None,
                    y_um=xy["y_um"] if xy else None,
                ))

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
            launch_clock_latency_ns=float(clks[0]) if len(clks) >= 1 else None,
            capture_clock_latency_ns=float(clks[1]) if len(clks) >= 2 else None,
            logic_stages=len(seen_insts),
            cell_delay_ns=round(cell_delay, 4),
            net_delay_ns=round(net_delay, 4),
            steps=steps,
        ))
        if len(paths) >= max_paths:
            break

    # Prioritize synchronous clock paths worst-slack-first, then async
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
    status: str = "PENDING"  # PENDING | PASS | FAIL | UNAVAILABLE

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def evaluate_mcmm_matrix(scenarios: List[McmmScenario]) -> Dict[str, Any]:
    """
    Evaluate MCMM closure strictly across real executed mandatory scenarios.
    Never declares closure if any mandatory scenario is PENDING, UNAVAILABLE, or FAIL.
    """
    if not scenarios:
        return {
            "mcmm_closed": False,
            "worst_setup_scenario": None,
            "worst_hold_scenario": None,
            "reason": "no_scenarios_configured",
        }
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
