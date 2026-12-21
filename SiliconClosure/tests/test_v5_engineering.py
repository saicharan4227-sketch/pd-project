# SPDX-License-Identifier: MIT
"""
SiliconClosure/tests/test_v5_engineering.py — Engineering regression tests for
SiliconClosure Studio v5.0 Engineering Edition.
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from SiliconClosure.optimization.workspace_runner import _decode_cfg, _encode_cfg, _scalar_reward
from SiliconClosure.settings.manager import SettingsManager, StudioSettings
from SiliconClosure.timing.path_browser import load_cell_coords, parse_detailed_paths
from SiliconClosure.verification.runner import run_integrated_verification
from SiliconClosure.visualization.def_parser import load_layout_from_def, parse_drc_report
from scripts.eco.classifier import classify_path, extract_paths_from_opensta


SAMPLE_OPENROAD_26Q4_RPT = """\
Startpoint: count[3]$_SDFF_PP0_ (rising edge-triggered flip-flop clocked by clk)
Endpoint: count[3] (output port clocked by clk)
Path Group: clk
Path Type: max

Fanout     Cap    Slew   Delay    Time   Description
-----------------------------------------------------------------------------
                          0.0000  0.0000 ^ clock clk (rise edge)
                          0.0000  0.0000   clock source latency
     1  0.0056  0.0150    0.0001  0.0001 ^ clk (in)
     2  0.0110  0.0420    0.1110  0.1111 ^ clkbuf_0_clk/X (sky130_fd_sc_hd__clkbuf_4)
     1  0.0040  0.0250    0.0002  0.1113 ^ clkbuf_1_0__f_clk/A (sky130_fd_sc_hd__clkbuf_4)
     4  0.0180  0.0550    0.1327  0.2440 ^ clkbuf_1_0__f_clk/X (sky130_fd_sc_hd__clkbuf_4)
     1  0.0020  0.0250    0.0002  0.2441 ^ count[3]$_SDFF_PP0_/CLK (sky130_fd_sc_hd__dfxtp_1)
     1  0.0032  0.0400    0.4313  0.6755 ^ count[3]$_SDFF_PP0_/Q (sky130_fd_sc_hd__dfxtp_1)
     1  0.0025  0.0400    0.0001  0.6756 ^ output5/A (sky130_fd_sc_hd__buf_1)
     1  0.0100  0.0600    0.0977  0.7733 ^ output5/X (sky130_fd_sc_hd__buf_1)
                          0.0000  0.7733 ^ count[3] (out)
                                  0.7733   data arrival time

                          10.0000 10.0000  clock clk (rise edge)
                          0.0000  10.0000  clock network delay (ideal)
                         -0.1000   9.9000  clock uncertainty
                         -1.0000   8.9000  output external delay
                                   8.9000  data required time
-----------------------------------------------------------------------------
                                   8.9000  data required time
                                  -0.7733  data arrival time
-----------------------------------------------------------------------------
                                   8.1267  slack (MET)
"""

SAMPLE_DEF = """\
VERSION 5.8 ;
UNITS DISTANCE MICRONS 1000 ;
DIEAREA ( 0 0 ) ( 56000 56000 ) ;
ROW ROW_0 unithd 6440 8160 N DO 94 BY 1 STEP 460 0 ;
ROW ROW_1 unithd 6440 10880 FS DO 94 BY 1 STEP 460 0 ;
COMPONENTS 2 ;
- count\\[0\\]_reg sky130_fd_sc_hd__dfxtp_1 + PLACED ( 14720 16320 ) N ;
- output5 sky130_fd_sc_hd__buf_1 + PLACED ( 23920 8160 ) N ;
END COMPONENTS
PINS 1 ;
- clk + NET clk + DIRECTION INPUT + USE CLOCK
  + PORT
  + LAYER met2 ( -70 -200 ) ( 70 200 )
  + PLACED ( 1000 0 ) N ;
END PINS
SPECIALNETS 1 ;
- VDD ( * VPWR ) + USE POWER
  + ROUTED met4 1600 ( 10000 6000 ) ( 10000 50000 ) ;
END SPECIALNETS
NETS 1 ;
- n1 ( count\\[0\\]_reg Q ) ( output5 A ) + USE SIGNAL
  + ROUTED met2 ( 15000 16500 ) ( 24000 * ) via1_14
  NEW met1 ( 24000 16500 ) ( * 8500 ) ;
END NETS
END DESIGN
"""


def test_settings_manager_roundtrip_and_validation(tmp_path: Path) -> None:
    cfg_path = tmp_path / "settings.json"
    mgr = SettingsManager(cfg_path)
    assert mgr.settings.cpu_threads == 2
    assert mgr.settings.sequential_jobs is True
    assert mgr.settings.memory_limit_gb == 2.0

    bad = StudioSettings(cpu_threads=0, default_clock_period_ns=-1.0, theme="neon")
    errs = mgr.save(bad)
    assert len(errs) >= 3
    assert not cfg_path.exists()

    good = StudioSettings(theme="light", cpu_threads=4, default_core_utilization=50, default_place_density=0.62)
    assert mgr.save(good) == []
    reloaded = SettingsManager(cfg_path)
    assert reloaded.settings.theme == "light"
    fp = reloaded.settings.to_flow_params()
    assert fp["CORE_UTILIZATION"] == 50
    assert fp["PLACE_DENSITY"] == 0.62
    assert fp["NUM_CORES"] == 4

    reloaded.add_recent_project("proj_a")
    reloaded.add_recent_project("proj_b")
    assert reloaded.settings.recent_projects[:2] == ["proj_b", "proj_a"]

    restored = reloaded.restore_defaults()
    assert restored.theme == "dark"
    assert restored.cpu_threads == 2


def test_openroad_26q4_timing_path_browser_and_classifier(tmp_path: Path) -> None:
    csv_path = tmp_path / "cell_coords.csv"
    csv_path.write_text(
        "name,master,x_um,y_um,w_um,h_um,orient,is_ff\n"
        "count\\[3\\]$_SDFF_PP0_,sky130_fd_sc_hd__dfxtp_1,14.72,16.32,2.76,2.72,N,1\n"
        "output5,sky130_fd_sc_hd__buf_1,23.92,8.16,1.38,2.72,N,0\n",
        encoding="utf-8",
    )
    coords = load_cell_coords(csv_path)
    assert "count[3]$_SDFF_PP0_" in coords

    paths = parse_detailed_paths(SAMPLE_OPENROAD_26Q4_RPT, coords=coords)
    assert len(paths) == 1
    p = paths[0]
    assert p.slack_ns == pytest.approx(8.1267, abs=1e-4)
    assert p.logic_stages == 1
    assert p.cell_delay_ns == pytest.approx(0.5290, abs=1e-3)
    assert p.net_delay_ns == pytest.approx(0.0001, abs=1e-4)
    assert p.launch_clock_latency_ns == pytest.approx(0.2441, abs=1e-4)
    assert p.clock_uncertainty_ns == pytest.approx(0.1, abs=1e-4)
    ff_step = next(s for s in p.steps if s.pin == "count[3]$_SDFF_PP0_/Q")
    assert ff_step.x_um == pytest.approx(14.72)
    assert ff_step.y_um == pytest.approx(16.32)

    eco_paths = extract_paths_from_opensta(SAMPLE_OPENROAD_26Q4_RPT)
    assert len(eco_paths) == 1
    assert eco_paths[0]["logic_stages"] == 1
    assert eco_paths[0]["cell_delay_ns"] == pytest.approx(0.5290, abs=1e-3)
    assert "balanced_other" in classify_path(eco_paths[0])


def test_def_parser_wires_vias_pdn_and_drc(tmp_path: Path) -> None:
    def_path = tmp_path / "6_final.def"
    def_path.write_text(SAMPLE_DEF, encoding="utf-8")
    layout = load_layout_from_def(def_path)

    assert layout.die_bbox == (0.0, 0.0, 56.0, 56.0)
    assert len(layout.rows) == 2
    assert len(layout.cells) == 2
    assert any(c.category == "ff" for c in layout.cells)
    assert any(c.category == "buf" for c in layout.cells)
    assert len(layout.pins) == 1
    assert any(w.is_special for w in layout.wires)
    assert any(not w.is_special for w in layout.wires)
    assert len(layout.vias) >= 1

    drc_path = tmp_path / "5_route_drc.rpt"
    drc_path.write_text(
        "[INFO] Violation type: Metal Spacing\n"
        "  srcs: net:a net:b\n"
        "  bbox = ( 10.500, 12.250 ) - ( 11.000, 12.750 ) on Layer met2\n",
        encoding="utf-8",
    )
    markers = parse_drc_report(drc_path)
    assert len(markers) == 1
    assert markers[0].layer == "met2"
    assert (markers[0].x0_um, markers[0].y0_um, markers[0].x1_um, markers[0].y1_um) == (10.5, 12.25, 11.0, 12.75)


def test_verification_runner_honest_statuses_without_docker(tmp_path: Path) -> None:
    class _OfflineRuntime:
        def probe(self, deep: bool = True):
            return SimpleNamespace(
                available=False,
                backend="none",
                docker_image="",
                iverilog_available=False,
                magic_available=False,
                netgen_available=False,
                verilator_available=False,
                gtkwave_available=False,
            )

    res = run_integrated_verification(
        runtime=_OfflineRuntime(),  # type: ignore[arg-type]
        run_dir=tmp_path,
        rtl_files=[],
        top_module="demo",
        metrics={
            "stage": "finish",
            "synthesis": {"check_problems": 0},
            "timing": {
                "wns_setup_ns": -0.35,
                "tns_setup_ns": -1.2,
                "wns_hold_ns": 0.25,
                "tns_hold_ns": 0.0,
                "unconstrained_endpoint_count": 0,
                "drv_violator_lines": 0,
            },
            "routing": {"drt_violations": 0},
            "antenna": {"final_antenna_violations": None},
        },
    )
    by_name = {item["check"]: item["status"] for item in res["checks"]}
    assert by_name["Yosys Structural Check"] == "PASS"
    assert by_name["Setup Timing (WNS>=0, TNS=0)"] == "FAIL"
    assert by_name["Hold Timing (WNS>=0, TNS=0)"] == "PASS"
    assert by_name["OpenROAD DRT DRC"] == "PASS"
    assert by_name["Antenna Check"] == "UNAVAILABLE"
    assert by_name["KLayout GDSII Integrity"] == "UNAVAILABLE"
    assert by_name["Icarus Verilog Simulation"] in ("NOT RUN", "UNAVAILABLE")
    assert res["overall_passed"] is False


def test_optimization_workspace_encoding_and_penalty() -> None:
    bounds = {"CORE_UTILIZATION": (30.0, 58.0), "PLACE_DENSITY": (0.45, 0.78), "ABC_AREA": (0.0, 1.0)}
    base = {"CORE_UTILIZATION": 45, "PLACE_DENSITY": 0.50, "ABC_AREA": 0}
    vec = _encode_cfg(base, bounds)
    assert vec.shape == (3,)
    dec = _decode_cfg(np.array([1.0, 0.0, 1.0]), bounds, base)
    assert dec["CORE_UTILIZATION"] == 58
    assert dec["ABC_AREA"] == 1
    # Density must be bumped above utilization + 0.10
    assert dec["PLACE_DENSITY"] >= 0.68

    good = {
        "timing": {"wns_setup_ns": 1.2},
        "area": {"design_area_um2": 1000.0},
        "power": {"total_power_w": 0.001},
        "routing": {"drt_violations": 0},
        "feasibility": {"timing_closed": True},
    }
    bad = {
        "timing": {"wns_setup_ns": -0.5},
        "area": {"design_area_um2": 500.0},
        "power": {"total_power_w": 0.0005},
        "routing": {"drt_violations": 3},
        "feasibility": {"timing_closed": False},
    }
    assert _scalar_reward(good, "balanced_ppa") > _scalar_reward(bad, "balanced_ppa")


def test_deliberate_bad_design_and_constraint_validation(tmp_path: Path) -> None:
    from SiliconClosure.design_import.validator import validate_design_inputs

    bad_rtl = tmp_path / "broken.v"
    bad_rtl.write_text("module broken(input clk, output y); assign y = ; endmodule\n", encoding="utf-8")
    good_rtl = tmp_path / "ok.v"
    good_rtl.write_text("module ok(input clk, output reg q); always @(posedge clk) q <= ~q; endmodule\n", encoding="utf-8")

    # Missing file
    r_missing = validate_design_inputs([tmp_path / "does_not_exist.v"], top_module="ok", sdc_file=None)
    assert not r_missing.ok
    assert any("missing" in i.message.lower() or "not found" in i.message.lower() for i in r_missing.issues if i.severity == "ERROR")

    # Wrong top module
    r_wrong = validate_design_inputs([good_rtl], top_module="nonexistent_top", sdc_file=None)
    assert not r_wrong.ok
    assert any("top" in i.message.lower() or "module" in i.message.lower() for i in r_wrong.issues if i.severity == "ERROR")

    # Missing clock in SDC
    bad_sdc = tmp_path / "no_clk.sdc"
    bad_sdc.write_text("set_max_fanout 10 [current_design]\n", encoding="utf-8")
    r_sdc = validate_design_inputs([good_rtl], top_module="ok", sdc_file=bad_sdc)
    assert any("create_clock" in (i.message + i.code).lower() or "clock" in i.message.lower() for i in r_sdc.issues)


def test_real_up_counter8_def_if_present() -> None:
    proj = Path(r"C:\Users\saich\SiliconClosureProjects\up_counter8_82d150d8")
    defs = sorted(proj.rglob("6_final.def"))
    if not defs:
        pytest.skip("up_counter8 6_final.def not present on this machine")
    layout = load_layout_from_def(defs[-1])
    assert layout.die_bbox == (0.0, 0.0, 56.0, 56.0)
    assert len(layout.rows) >= 10
    assert len(layout.cells) >= 30
    assert len(layout.pins) >= 10
    assert len([w for w in layout.wires if not w.is_special]) >= 100
    assert len([w for w in layout.wires if w.is_special]) >= 20
    assert len(layout.vias) >= 100
    assert "met1" in layout.metal_layers
