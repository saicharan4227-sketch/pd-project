#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
classifier.py — Layer B Post-CTS Path Extractor & Rule-Based Bottleneck Classifier.

Documented heuristic thresholds (tuned for sky130hd planar 130 nm):
  - high_fanout     : max_fanout >= 16
  - wire_dominated  : wire_delay_share >= 0.45
  - weak_driver     : max_slew_ns >= 0.35
  - deep_logic      : logic_stages >= 22
  - clock_skew      : pure_clock_skew_ns >= 0.12
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List


@dataclass(frozen=True)
class Thresholds:
    high_fanout: int = 16
    wire_delay_share: float = 0.45
    weak_driver_slew_ns: float = 0.35
    deep_logic_stages: int = 22
    clock_skew_ns: float = 0.12


DEFAULT_THRESHOLDS = Thresholds()


def classify_path(path: Dict[str, Any], th: Thresholds = DEFAULT_THRESHOLDS) -> List[str]:
    """Returns all bottleneck labels triggered by a single timing path dict."""
    labels: List[str] = []
    if int(path.get("max_fanout") or 0) >= th.high_fanout:
        labels.append("high_fanout")
    if float(path.get("wire_delay_share") or 0.0) >= th.wire_delay_share:
        labels.append("wire_dominated")
    if float(path.get("max_slew_ns") or 0.0) >= th.weak_driver_slew_ns:
        labels.append("weak_driver")
    if int(path.get("logic_stages") or 0) >= th.deep_logic_stages:
        labels.append("deep_logic")
    if float(path.get("pure_clock_skew_ns") or 0.0) >= th.clock_skew_ns:
        labels.append("clock_skew")
    if not labels:
        labels.append("balanced_other")
    return labels


def extract_paths_from_opensta(report_text: str, max_paths: int = 20, pure_skew_ns: float = 0.0) -> List[Dict[str, Any]]:
    """
    Parses OpenSTA `report_checks -format full_clock_expanded -fields {slew cap input_pin fanout}`
    into structured JSON paths carrying fanout, slew, cap, logic stages, and wire delay share.
    """
    out: List[Dict[str, Any]] = []
    blocks = re.split(r"(?=^Startpoint:\s*)", report_text, flags=re.MULTILINE)
    float_re = r"[-+]?(?:\d+\.\d+|\d+)(?:[eE][-+]?\d+)?"

    for blk in blocks:
        if not blk.strip().startswith("Startpoint:"):
            continue
        sp = re.search(r"Startpoint:\s*(\S+)", blk)
        ep = re.search(r"Endpoint:\s*(\S+)", blk)
        pg = re.search(r"Path Group:\s*(\S+)", blk)
        sl = re.search(rf"({float_re})\s+slack\s+\((MET|VIOLATED)\)", blk, re.IGNORECASE)
        if pg and pg.group(1).lower() == "asynchronous":
            continue

        fanouts: List[int] = []
        slews: List[float] = []
        caps: List[float] = []
        net_delay = 0.0
        cell_delay = 0.0

        seen_cells = set()
        modern_full_re = re.compile(
            rf"^\s*(\d+)\s+({float_re})\s+({float_re})\s+({float_re})\s+({float_re})\s+(\^|v)\s+(\S+)\s+\(([^)]+)\)\s*$"
        )
        modern_short_re = re.compile(
            rf"^\s*({float_re})\s+({float_re})\s+({float_re})\s+(\^|v)\s+(\S+)\s+\(([^)]+)\)\s*$"
        )
        in_data = False
        seen_launch = False
        for line in blk.splitlines():
            if "-------" in line:
                in_data = (not seen_launch) and (not in_data)
                continue
            if "data arrival time" in line or "data required time" in line:
                in_data = False
                continue

            mm = modern_full_re.match(line)
            if mm:
                fo = int(mm.group(1))
                cap = float(mm.group(2))
                slew = float(mm.group(3))
                d_inc = max(0.0, float(mm.group(4)))
                pin_name = mm.group(7).replace("\\", "")
                cell_master = mm.group(8)
                if in_data:
                    fanouts.append(fo)
                    caps.append(cap)
                    slews.append(slew)
                    is_seq = bool(re.search(r"__(?:df|dl)|dff|sdff|latch", cell_master, re.IGNORECASE))
                    p_leaf = pin_name.split("/")[-1].upper() if "/" in pin_name else ""
                    is_out = p_leaf in ("X", "Y", "Z", "ZN", "Q", "QN", "Q_N", "LO", "HI", "SUM", "COUT", "S", "CO")
                    if cell_master.lower() == "in" and "clk" not in pin_name.lower():
                        seen_launch = True
                    elif is_seq and is_out:
                        seen_launch = True
                        cell_delay += d_inc
                    elif seen_launch and cell_master.lower() != "out":
                        if is_out:
                            cell_delay += d_inc
                        else:
                            net_delay += d_inc
                        if not is_seq and "/" in pin_name:
                            seen_cells.add(pin_name.split("/")[0])
                continue

            ms = modern_short_re.match(line)
            if ms:
                if in_data and seen_launch:
                    slews.append(float(ms.group(1)))
                    net_delay += max(0.0, float(ms.group(2)))
                continue

            # Classic OpenSTA row fallback containing "(net)" vs "(<cell_master>)"
            m_net = re.search(rf"\s+(\d+)\s+({float_re})\s+({float_re})\s+({float_re})\s+({float_re}).*\(net\)", line)
            if m_net:
                fanouts.append(int(m_net.group(1)))
                caps.append(float(m_net.group(2)))
                slews.append(float(m_net.group(3)))
                net_delay += max(0.0, float(m_net.group(4)))
                continue
            m_cell = re.search(
                rf"^\s*(\S+)/\S+\s+\((?!net\)|input|output)([^)]+)\)",
                line,
            )
            if m_cell:
                inst_name = m_cell.group(1)
                cell_master = m_cell.group(2)
                # Deduplicate input/output pins belonging to the same instance
                if inst_name not in seen_cells and not re.search(r"__(?:df|dl)", cell_master, re.IGNORECASE):
                    seen_cells.add(inst_name)
            m_dly = re.search(rf"({float_re})\s+({float_re})\s+({float_re}).*\((?!net\))[^)]+\)", line)
            if m_dly and not re.search(r"\((?:input|output)\b", line, re.IGNORECASE):
                slews.append(float(m_dly.group(1)))
                cell_delay += max(0.0, float(m_dly.group(2)))

        stages = len(seen_cells)
        total_delay = net_delay + cell_delay
        wire_share = round(net_delay / total_delay, 4) if total_delay > 0 else 0.0

        item: Dict[str, Any] = {
            "startpoint": sp.group(1) if sp else "unknown",
            "endpoint": ep.group(1) if ep else "unknown",
            "path_group": pg.group(1) if pg else "clk",
            "slack_ns": float(sl.group(1)) if sl else None,
            "status": sl.group(2).upper() if sl else "UNKNOWN",
            "logic_stages": stages,
            "max_fanout": max(fanouts) if fanouts else 0,
            "max_slew_ns": round(max(slews), 4) if slews else 0.0,
            "max_cap_pf": round(max(caps), 5) if caps else 0.0,
            "cell_delay_ns": round(cell_delay, 4),
            "net_delay_ns": round(net_delay, 4),
            "wire_delay_share": wire_share,
            "pure_clock_skew_ns": round(pure_skew_ns, 4),
        }
        item["labels"] = classify_path(item)
        out.append(item)
        if len(out) >= max_paths:
            break

    out.sort(key=lambda p: p["slack_ns"] if p["slack_ns"] is not None else 1e9)
    return out


def summarize_diagnosis(paths: List[Dict[str, Any]]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for p in paths:
        for lbl in p.get("labels", classify_path(p)):
            counts[lbl] = counts.get(lbl, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: kv[1], reverse=True))


def check_discrimination(paths: List[Dict[str, Any]], max_identical_fraction: float = 0.80) -> Dict[str, Any]:
    """
    Phase 4 guard: if >80% of analyzed paths share the exact same label set,
    the classifier is NOT discriminating root causes — emit a warning and
    recommend falling back to the generic `repair_timing` action set.
    """
    if not paths:
        return {"discriminative": False, "dominant_fraction": 0.0, "dominant_labels": [], "warning": "no paths analyzed"}
    sig_counts: Dict[tuple, int] = {}
    for p in paths:
        sig = tuple(sorted(p.get("labels", classify_path(p))))
        sig_counts[sig] = sig_counts.get(sig, 0) + 1
    dom_sig, dom_cnt = max(sig_counts.items(), key=lambda kv: kv[1])
    frac = dom_cnt / len(paths)
    disc = frac <= max_identical_fraction
    warn = None
    if not disc:
        warn = (
            f"Classifier non-discriminative: {dom_cnt}/{len(paths)} ({frac*100:.1f}%) paths "
            f"received identical labels {list(dom_sig)} (> {max_identical_fraction*100:.0f}% threshold). "
            "Falling back to generic action set."
        )
    return {
        "discriminative": disc,
        "dominant_fraction": round(frac, 4),
        "dominant_labels": list(dom_sig),
        "warning": warn,
    }


def evaluate_classifier_metrics(
    samples: List[Dict[str, Any]],
    th: Thresholds = DEFAULT_THRESHOLDS,
) -> Dict[str, Dict[str, float]]:
    """
    Computes per-label precision and recall against ground-truth injected faults.
    Each sample dict must contain a `ground_truth` list of labels.
    """
    labels = ["high_fanout", "wire_dominated", "weak_driver", "deep_logic", "clock_skew"]
    report: Dict[str, Dict[str, float]] = {}
    for lbl in labels:
        tp = fp = fn = 0
        for s in samples:
            pred = lbl in classify_path(s, th)
            truth = lbl in s["ground_truth"]
            if pred and truth:
                tp += 1
            elif pred and not truth:
                fp += 1
            elif not pred and truth:
                fn += 1
        prec = tp / (tp + fp) if (tp + fp) > 0 else 1.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 1.0
        report[lbl] = {"precision": round(prec, 4), "recall": round(rec, 4), "tp": tp, "fp": fp, "fn": fn}
    return report
