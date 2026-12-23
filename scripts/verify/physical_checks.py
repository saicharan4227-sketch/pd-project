#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
physical_checks.py — Structured implementation vs. physical verification reporting.

Strict policy:
  - OpenROAD detailed-route DRC & antenna checks are classified explicitly as
    `implementation_checks` (NOT foundry-certified physical signoff).
  - Netgen LVS is marked `UNSUPPORTED` / `NOT_EXECUTED` whenever unavailable;
    NEVER report `PASS` for unavailable, skipped, or missing checks.
  - Commercial foundry signoff is ALWAYS `UNSUPPORTED`.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any, Dict, Optional

VALID_STATUSES = {"PASS", "FAIL", "UNPROVEN", "NOT_EXECUTED", "UNAVAILABLE", "UNSUPPORTED", "ERROR"}


def build_verification_summary(
    metrics: Dict[str, Any],
    *,
    equiv_rtl_to_synth: Optional[Dict[str, Any]] = None,
    equiv_synth_to_final: Optional[Dict[str, Any]] = None,
    lvs_result: Optional[Dict[str, Any]] = None,
    magic_drc_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Builds an honest verification status summary attached to metrics.json."""
    routing = metrics.get("routing") or {}
    antenna = metrics.get("antenna") or {}
    drt = routing.get("drt_violations")
    ant_final = antenna.get("final_antenna_violations")

    if drt is None:
        drt_status = "NOT_EXECUTED"
        drt_detail = "Detailed-route DRC count unavailable in parsed logs."
    elif drt == 0:
        drt_status = "PASS"
        drt_detail = "0 TritonRoute implementation DRC violations (NOT foundry signoff)."
    else:
        drt_status = "FAIL"
        drt_detail = f"{drt} TritonRoute implementation DRC violation(s)."

    if ant_final is None:
        ant_status = "NOT_EXECUTED"
        ant_detail = "Antenna violation count unavailable in parsed GRT logs."
    elif ant_final == 0:
        ant_status = "PASS"
        ant_detail = "0 final antenna violations reported by OpenROAD GRT (implementation check)."
    else:
        ant_status = "FAIL"
        ant_detail = f"{ant_final} final antenna violation(s) remain."

    def _norm_check(obj: Optional[Dict[str, Any]], default_status: str, default_detail: str) -> Dict[str, Any]:
        if not obj:
            return {"status": default_status, "detail": default_detail}
        st = str(obj.get("status", default_status)).upper()
        if st not in VALID_STATUSES:
            st = "ERROR"
        return {**obj, "status": st}

    eq_r2s = _norm_check(
        equiv_rtl_to_synth,
        "NOT_EXECUTED",
        "RTL-to-synthesis equivalence check not executed in this run.",
    )
    eq_s2f = _norm_check(
        equiv_synth_to_final,
        "NOT_EXECUTED",
        "Synthesis-to-final netlist equivalence check not executed in this run.",
    )

    if lvs_result is None:
        netgen_bin = shutil.which("netgen")
        lvs_obj = {
            "status": "NOT_EXECUTED" if netgen_bin else "UNSUPPORTED",
            "engine": "netgen_lvs",
            "detail": (
                "Netgen binary detected, but chip-level LVS was not executed for this run."
                if netgen_bin
                else "Netgen LVS not available in this environment (or missing Magic SPICE extraction). Marked UNSUPPORTED — never PASS."
            ),
        }
    else:
        lvs_obj = _norm_check(lvs_result, "UNSUPPORTED", "Netgen LVS unavailable.")

    if magic_drc_result is None:
        magic_obj = {
            "status": "UNSUPPORTED",
            "engine": "magic_drc",
            "detail": "Magic foundry-rule physical DRC not executed/unsupported in this environment.",
        }
    else:
        magic_obj = _norm_check(magic_drc_result, "UNSUPPORTED", "Magic physical DRC unavailable.")

    return {
        "classification_note": (
            "OpenROAD DRT DRC and antenna checks are pre-signoff IMPLEMENTATION CHECKS. "
            "Unavailable or skipped checks are never reported as PASS."
        ),
        "implementation_checks": {
            "openroad_drt_drc": {
                "category": "implementation_check",
                "status": drt_status,
                "violations": drt,
                "detail": drt_detail,
            },
            "openroad_antenna": {
                "category": "implementation_check",
                "status": ant_status,
                "violations": ant_final,
                "detail": ant_detail,
            },
        },
        "equivalence": {
            "rtl_to_synth": eq_r2s,
            "synth_to_final": eq_s2f,
        },
        "lvs": {
            "netgen_lvs": lvs_obj,
        },
        "physical_drc": {
            "magic_drc": magic_obj,
        },
        "foundry_signoff": {
            "status": "UNSUPPORTED",
            "detail": "Not tape-out ready. Open-source PDK pre-silicon study only; no commercial foundry signoff.",
        },
    }


def detect_lvs_availability(setup_tcl: Optional[Path] = None) -> Dict[str, Any]:
    """Probes whether VLSI Netgen (not FEM meshgen) and setup tcl are usable."""
    netgen_bin = shutil.which("netgen")
    if not netgen_bin:
        return {"available": False, "status": "UNSUPPORTED", "reason": "netgen not found in PATH"}
    if setup_tcl is not None and not setup_tcl.is_file():
        return {"available": False, "status": "UNSUPPORTED", "reason": f"Missing Netgen setup Tcl: {setup_tcl}"}
    return {"available": True, "status": "READY", "netgen_path": netgen_bin}
