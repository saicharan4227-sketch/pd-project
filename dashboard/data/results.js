window.VLSI_RESULTS = {
  "schema_version": "1.0",
  "generated_at_utc": "2026-12-19T13:43:14.268632+00:00",
  "data_status": "verified_cloud_eda",
  "disclaimer": "All timing, area, congestion, and DRC metrics come from actual OpenROAD/OpenSTA/Yosys runs on SkyWater sky130hd in GitHub Actions. Power numbers are pre-silicon Liberty/default-activity ESTIMATES, not measured silicon power. Not manufactured/taped-out silicon.",
  "stage1_alu8": {
    "design": "pipelined_alu8",
    "run_id": "base",
    "params": {},
    "clock_period_ns": 10.0,
    "timing": {
      "wns_setup_ns": 3.7899657818151904,
      "tns_setup_ns": 0.0,
      "wns_hold_ns": 0.25153788097720503,
      "tns_hold_ns": 0.0,
      "effective_period_ns": 6.21,
      "achieved_fmax_mhz": 161.03
    },
    "power": {
      "internal_power_w": 0.000367,
      "switching_power_w": 0.000247,
      "leakage_power_w": 2.8e-09,
      "total_power_w": 0.000614,
      "power_source": "OpenSTA estimated (default activity, pre-silicon)"
    },
    "area": {
      "design_area_um2": null,
      "utilization_pct": null
    },
    "congestion": {
      "total_overflow": null,
      "global_wirelength_um": 31581.0,
      "max_layer_usage_pct": null,
      "layers": []
    },
    "routing": {
      "drt_violations": 0,
      "detailed_wirelength_um": 20226.0,
      "total_vias": 5554
    },
    "synthesis": {
      "cell_count": null,
      "flip_flop_count": null,
      "chip_area_um2": null
    },
    "critical_paths_setup": [],
    "critical_paths_hold": [],
    "setup_endpoints": [],
    "hold_endpoints": [],
    "diagnostics": [
      "Timing and detailed routing checks are clean at the evaluated corner."
    ],
    "raw_sources": [
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/1_1_yosys_canonicalize.log",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/5_1_grt.log",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/5_2_route.log",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/6_report.log",
      "/__w/pd-project/pd-project/out/stage1_alu8/sta_reports/sta_summary.rpt",
      "/OpenROAD-flow-scripts/flow/reports/sky130hd/pipelined_alu8/base/6_finish.rpt"
    ]
  },
  "stage2_simd_mac": {
    "design": "simd_mac_engine",
    "platform": "sky130hd",
    "clock_period_ns": 6.5,
    "sklearn_enabled": true,
    "baseline_run_id": "iter00_baseline",
    "best_run_id": "iter04_gaussian",
    "pareto_run_ids": [],
    "feature_importance": [
      {
        "knob": "ABC_AREA",
        "importance": 0.2393
      },
      {
        "knob": "CORE_UTILIZATION",
        "importance": 0.185
      },
      {
        "knob": "HOLD_SLACK_MARGIN",
        "importance": 0.1096
      },
      {
        "knob": "ROUTING_LAYER_ADJUSTMENT",
        "importance": 0.0966
      },
      {
        "knob": "PLACE_DENSITY",
        "importance": 0.0942
      },
      {
        "knob": "TNS_END_PERCENT",
        "importance": 0.0796
      },
      {
        "knob": "CTS_CLUSTER_SIZE",
        "importance": 0.0774
      },
      {
        "knob": "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT",
        "importance": 0.0618
      },
      {
        "knob": "SETUP_SLACK_MARGIN",
        "importance": 0.0564
      }
    ],
    "total_runs": 5,
    "successful_runs": 5,
    "history": [
      {
        "run_id": "iter00_baseline",
        "status": "ok",
        "elapsed_s": 406.92,
        "params": {
          "CORE_UTILIZATION": 50,
          "PLACE_DENSITY": 0.72,
          "TNS_END_PERCENT": 50,
          "SETUP_SLACK_MARGIN": 0.0,
          "HOLD_SLACK_MARGIN": 0.0,
          "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 0,
          "CTS_CLUSTER_SIZE": 30,
          "ROUTING_LAYER_ADJUSTMENT": 0.3,
          "ABC_AREA": 0
        },
        "metrics": {
          "design": "simd_mac_engine",
          "run_id": "iter00_baseline",
          "params": {
            "CORE_UTILIZATION": 50,
            "PLACE_DENSITY": 0.72,
            "TNS_END_PERCENT": 50,
            "SETUP_SLACK_MARGIN": 0.0,
            "HOLD_SLACK_MARGIN": 0.0,
            "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 0,
            "CTS_CLUSTER_SIZE": 30,
            "ROUTING_LAYER_ADJUSTMENT": 0.3,
            "ABC_AREA": 0
          },
          "clock_period_ns": 6.5,
          "timing": {
            "wns_setup_ns": -0.44224580804754066,
            "tns_setup_ns": -2.3413729395786635,
            "wns_hold_ns": 0.24238400861355455,
            "tns_hold_ns": 0.0,
            "effective_period_ns": 6.9422,
            "achieved_fmax_mhz": 144.05
          },
          "power": {
            "internal_power_w": 0.0122,
            "switching_power_w": 0.00935,
            "leakage_power_w": 4.46e-08,
            "total_power_w": 0.0215,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": null,
            "utilization_pct": null
          },
          "congestion": {
            "total_overflow": null,
            "global_wirelength_um": 383384.0,
            "max_layer_usage_pct": null,
            "layers": []
          },
          "routing": {
            "drt_violations": 0,
            "detailed_wirelength_um": 247320.0,
            "total_vias": 63537
          },
          "synthesis": {
            "cell_count": null,
            "flip_flop_count": null,
            "chip_area_um2": null
          },
          "critical_paths_setup": [],
          "critical_paths_hold": [],
          "setup_endpoints": [],
          "hold_endpoints": [],
          "diagnostics": [
            "Setup violation detected (WNS=-0.4422 ns, TNS=-2.3414 ns). Recommend increasing TNS_END_PERCENT, adding setup slack margin, tuning PLACE_DENSITY, or adjusting CTS clustering."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/1_1_yosys_canonicalize.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter00_baseline/sta_reports/sta_summary.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter00_baseline/6_finish.rpt"
          ]
        },
        "score": -150.8842,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter00_baseline/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter00_baseline/6_final.odb",
        "strategy": "baseline"
      },
      {
        "run_id": "iter01_doe_seed",
        "status": "ok",
        "elapsed_s": 316.83,
        "params": {
          "CORE_UTILIZATION": 38,
          "PLACE_DENSITY": 0.56,
          "TNS_END_PERCENT": 100,
          "SETUP_SLACK_MARGIN": 0.15,
          "HOLD_SLACK_MARGIN": 0.1,
          "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
          "CTS_CLUSTER_SIZE": 24,
          "ROUTING_LAYER_ADJUSTMENT": 0.2,
          "ABC_AREA": 0
        },
        "metrics": {
          "design": "simd_mac_engine",
          "run_id": "iter01_doe_seed",
          "params": {
            "CORE_UTILIZATION": 38,
            "PLACE_DENSITY": 0.56,
            "TNS_END_PERCENT": 100,
            "SETUP_SLACK_MARGIN": 0.15,
            "HOLD_SLACK_MARGIN": 0.1,
            "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
            "CTS_CLUSTER_SIZE": 24,
            "ROUTING_LAYER_ADJUSTMENT": 0.2,
            "ABC_AREA": 0
          },
          "clock_period_ns": 6.5,
          "timing": {
            "wns_setup_ns": -0.6707510292600397,
            "tns_setup_ns": -2.9483811782108957,
            "wns_hold_ns": 0.21743019111712752,
            "tns_hold_ns": 0.0,
            "effective_period_ns": 7.1708,
            "achieved_fmax_mhz": 139.46
          },
          "power": {
            "internal_power_w": 0.0129,
            "switching_power_w": 0.0102,
            "leakage_power_w": 4.58e-08,
            "total_power_w": 0.023,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": null,
            "utilization_pct": null
          },
          "congestion": {
            "total_overflow": null,
            "global_wirelength_um": 447044.0,
            "max_layer_usage_pct": null,
            "layers": []
          },
          "routing": {
            "drt_violations": 0,
            "detailed_wirelength_um": 294533.0,
            "total_vias": 63892
          },
          "synthesis": {
            "cell_count": null,
            "flip_flop_count": null,
            "chip_area_um2": null
          },
          "critical_paths_setup": [],
          "critical_paths_hold": [],
          "setup_endpoints": [],
          "hold_endpoints": [],
          "diagnostics": [
            "Setup violation detected (WNS=-0.6708 ns, TNS=-2.9484 ns). Recommend increasing TNS_END_PERCENT, adding setup slack margin, tuning PLACE_DENSITY, or adjusting CTS clustering."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/1_1_yosys_canonicalize.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter01_doe_seed/sta_reports/sta_summary.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter01_doe_seed/6_finish.rpt"
          ]
        },
        "score": -229.2246,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter01_doe_seed/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter01_doe_seed/6_final.odb",
        "strategy": "doe_seed"
      },
      {
        "run_id": "iter02_doe_seed",
        "status": "ok",
        "elapsed_s": 330.64,
        "params": {
          "CORE_UTILIZATION": 44,
          "PLACE_DENSITY": 0.62,
          "TNS_END_PERCENT": 100,
          "SETUP_SLACK_MARGIN": 0.25,
          "HOLD_SLACK_MARGIN": 0.15,
          "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 1,
          "CTS_CLUSTER_SIZE": 20,
          "ROUTING_LAYER_ADJUSTMENT": 0.25,
          "ABC_AREA": 0
        },
        "metrics": {
          "design": "simd_mac_engine",
          "run_id": "iter02_doe_seed",
          "params": {
            "CORE_UTILIZATION": 44,
            "PLACE_DENSITY": 0.62,
            "TNS_END_PERCENT": 100,
            "SETUP_SLACK_MARGIN": 0.25,
            "HOLD_SLACK_MARGIN": 0.15,
            "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 1,
            "CTS_CLUSTER_SIZE": 20,
            "ROUTING_LAYER_ADJUSTMENT": 0.25,
            "ABC_AREA": 0
          },
          "clock_period_ns": 6.5,
          "timing": {
            "wns_setup_ns": -0.6280518505253408,
            "tns_setup_ns": -2.0165705232003868,
            "wns_hold_ns": 0.2501592892529631,
            "tns_hold_ns": 0.0,
            "effective_period_ns": 7.1281,
            "achieved_fmax_mhz": 140.29
          },
          "power": {
            "internal_power_w": 0.0128,
            "switching_power_w": 0.00975,
            "leakage_power_w": 4.55e-08,
            "total_power_w": 0.0225,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": null,
            "utilization_pct": null
          },
          "congestion": {
            "total_overflow": null,
            "global_wirelength_um": 422217.0,
            "max_layer_usage_pct": null,
            "layers": []
          },
          "routing": {
            "drt_violations": 0,
            "detailed_wirelength_um": 275932.0,
            "total_vias": 63826
          },
          "synthesis": {
            "cell_count": null,
            "flip_flop_count": null,
            "chip_area_um2": null
          },
          "critical_paths_setup": [],
          "critical_paths_hold": [],
          "setup_endpoints": [],
          "hold_endpoints": [],
          "diagnostics": [
            "Setup violation detected (WNS=-0.6281 ns, TNS=-2.0166 ns). Recommend increasing TNS_END_PERCENT, adding setup slack margin, tuning PLACE_DENSITY, or adjusting CTS clustering."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/1_1_yosys_canonicalize.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter02_doe_seed/sta_reports/sta_summary.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter02_doe_seed/6_finish.rpt"
          ]
        },
        "score": -210.9033,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter02_doe_seed/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter02_doe_seed/6_final.odb",
        "strategy": "doe_seed"
      },
      {
        "run_id": "iter03_doe_seed",
        "status": "ok",
        "elapsed_s": 345.11,
        "params": {
          "CORE_UTILIZATION": 35,
          "PLACE_DENSITY": 0.52,
          "TNS_END_PERCENT": 85,
          "SETUP_SLACK_MARGIN": 0.1,
          "HOLD_SLACK_MARGIN": 0.12,
          "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
          "CTS_CLUSTER_SIZE": 32,
          "ROUTING_LAYER_ADJUSTMENT": 0.18,
          "ABC_AREA": 1
        },
        "metrics": {
          "design": "simd_mac_engine",
          "run_id": "iter03_doe_seed",
          "params": {
            "CORE_UTILIZATION": 35,
            "PLACE_DENSITY": 0.52,
            "TNS_END_PERCENT": 85,
            "SETUP_SLACK_MARGIN": 0.1,
            "HOLD_SLACK_MARGIN": 0.12,
            "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
            "CTS_CLUSTER_SIZE": 32,
            "ROUTING_LAYER_ADJUSTMENT": 0.18,
            "ABC_AREA": 1
          },
          "clock_period_ns": 6.5,
          "timing": {
            "wns_setup_ns": 0.06216538570980834,
            "tns_setup_ns": 0.0,
            "wns_hold_ns": 0.17597224175906406,
            "tns_hold_ns": 0.0,
            "effective_period_ns": 6.4378,
            "achieved_fmax_mhz": 155.33
          },
          "power": {
            "internal_power_w": 0.0118,
            "switching_power_w": 0.0104,
            "leakage_power_w": 5.49e-08,
            "total_power_w": 0.0222,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": null,
            "utilization_pct": null
          },
          "congestion": {
            "total_overflow": null,
            "global_wirelength_um": 496061.0,
            "max_layer_usage_pct": null,
            "layers": []
          },
          "routing": {
            "drt_violations": 0,
            "detailed_wirelength_um": 330521.0,
            "total_vias": 73427
          },
          "synthesis": {
            "cell_count": null,
            "flip_flop_count": null,
            "chip_area_um2": null
          },
          "critical_paths_setup": [],
          "critical_paths_hold": [],
          "setup_endpoints": [],
          "hold_endpoints": [],
          "diagnostics": [
            "Timing and detailed routing checks are clean at the evaluated corner."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/1_1_yosys_canonicalize.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter03_doe_seed/sta_reports/sta_summary.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter03_doe_seed/6_finish.rpt"
          ]
        },
        "score": 6.1575,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter03_doe_seed/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter03_doe_seed/6_final.odb",
        "strategy": "doe_seed"
      },
      {
        "run_id": "iter04_gaussian",
        "status": "ok",
        "elapsed_s": 340.42,
        "params": {
          "CORE_UTILIZATION": 34,
          "PLACE_DENSITY": 0.598,
          "TNS_END_PERCENT": 69,
          "SETUP_SLACK_MARGIN": 0.098,
          "HOLD_SLACK_MARGIN": 0.101,
          "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
          "CTS_CLUSTER_SIZE": 26,
          "ROUTING_LAYER_ADJUSTMENT": 0.202,
          "ABC_AREA": 1
        },
        "metrics": {
          "design": "simd_mac_engine",
          "run_id": "iter04_gaussian",
          "params": {
            "CORE_UTILIZATION": 34,
            "PLACE_DENSITY": 0.598,
            "TNS_END_PERCENT": 69,
            "SETUP_SLACK_MARGIN": 0.098,
            "HOLD_SLACK_MARGIN": 0.101,
            "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT": 2,
            "CTS_CLUSTER_SIZE": 26,
            "ROUTING_LAYER_ADJUSTMENT": 0.202,
            "ABC_AREA": 1
          },
          "clock_period_ns": 6.5,
          "timing": {
            "wns_setup_ns": 0.0729660796880362,
            "tns_setup_ns": 0.0,
            "wns_hold_ns": 0.19986851628347502,
            "tns_hold_ns": 0.0,
            "effective_period_ns": 6.427,
            "achieved_fmax_mhz": 155.59
          },
          "power": {
            "internal_power_w": 0.0117,
            "switching_power_w": 0.0103,
            "leakage_power_w": 5.5e-08,
            "total_power_w": 0.022,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": null,
            "utilization_pct": null
          },
          "congestion": {
            "total_overflow": null,
            "global_wirelength_um": 498890.0,
            "max_layer_usage_pct": null,
            "layers": []
          },
          "routing": {
            "drt_violations": 0,
            "detailed_wirelength_um": 333474.0,
            "total_vias": 73675
          },
          "synthesis": {
            "cell_count": null,
            "flip_flop_count": null,
            "chip_area_um2": null
          },
          "critical_paths_setup": [],
          "critical_paths_hold": [],
          "setup_endpoints": [],
          "hold_endpoints": [],
          "diagnostics": [
            "Timing and detailed routing checks are clean at the evaluated corner."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/1_1_yosys_canonicalize.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter04_gaussian/sta_reports/sta_summary.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter04_gaussian/6_finish.rpt"
          ]
        },
        "score": 7.8257,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter04_gaussian/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter04_gaussian/6_final.odb",
        "strategy": "gaussian_process_ei"
      }
    ]
  },
  "charts": [
    "assets/chart_01_optimization_trajectory.png",
    "assets/chart_02_before_after_ppa.png",
    "assets/chart_03_ppa_pareto.png",
    "assets/chart_06_feature_importance.png",
    "assets/chart_07_power_breakdown.png"
  ],
  "layouts": [
    "assets/layout_simd_baseline_gds_klayout.png",
    "assets/layout_simd_baseline_layout_full.png",
    "assets/layout_simd_optimized_gds_klayout.png",
    "assets/layout_simd_optimized_layout_full.png",
    "assets/layout_stage1_alu8_gds_klayout.png",
    "assets/layout_stage1_alu8_layout_full.png"
  ]
};
