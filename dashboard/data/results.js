window.VLSI_RESULTS = {
  "schema_version": "1.0",
  "generated_at_utc": "2026-12-19T15:53:20.694405+00:00",
  "data_status": "verified_cloud_eda",
  "disclaimer": "All timing, area, congestion, and DRC metrics come from actual OpenROAD/OpenSTA/Yosys runs on SkyWater sky130hd in GitHub Actions. Power numbers are pre-silicon Liberty/default-activity ESTIMATES, not measured silicon power. Not manufactured/taped-out silicon.",
  "stage1_alu8": {
    "design": "pipelined_alu8",
    "run_id": "base",
    "params": {},
    "clock_period_ns": 10.0,
    "timing": {
      "clock_skew_setup_ns": 0.251851,
      "clock_skew_hold_ns": 0.101683,
      "setup_violation_count": 0,
      "hold_violation_count": 0,
      "wns_setup_ns": 3.7899657818151904,
      "tns_setup_ns": 0.0,
      "wns_hold_ns": 0.25153788097720503,
      "tns_hold_ns": 0.0,
      "drv_violator_lines": 0,
      "effective_period_ns": 6.21,
      "achieved_fmax_mhz": 161.03
    },
    "power": {
      "internal_power_w": 0.0003665263,
      "switching_power_w": 0.000246976,
      "leakage_power_w": 2.797115e-09,
      "total_power_w": 0.0006135051,
      "power_source": "OpenSTA estimated (default activity, pre-silicon)"
    },
    "area": {
      "design_area_um2": 6217.21,
      "utilization_pct": 48.48,
      "die_area_um2": 15264.6,
      "core_area_um2": 12824.8
    },
    "congestion": {
      "total_overflow": 0,
      "global_wirelength_um": 31581.0,
      "max_layer_usage_pct": 40.96,
      "layers": [
        {
          "layer": "li1",
          "dir": "V",
          "resource": 0,
          "demand": 0,
          "usage_pct": 0.0,
          "overflow_h": 0,
          "overflow_v": 0,
          "overflow_total": 0
        },
        {
          "layer": "met1",
          "dir": "H",
          "resource": 3800,
          "demand": 1402,
          "usage_pct": 36.9,
          "overflow_h": 0,
          "overflow_v": 0,
          "overflow_total": 0
        },
        {
          "layer": "met2",
          "dir": "V",
          "resource": 3655,
          "demand": 1497,
          "usage_pct": 40.96,
          "overflow_h": 0,
          "overflow_v": 0,
          "overflow_total": 0
        },
        {
          "layer": "met3",
          "dir": "H",
          "resource": 2526,
          "demand": 196,
          "usage_pct": 7.75,
          "overflow_h": 0,
          "overflow_v": 0,
          "overflow_total": 0
        },
        {
          "layer": "met4",
          "dir": "V",
          "resource": 1619,
          "demand": 118,
          "usage_pct": 7.29,
          "overflow_h": 0,
          "overflow_v": 0,
          "overflow_total": 0
        },
        {
          "layer": "met5",
          "dir": "H",
          "resource": 310,
          "demand": 0,
          "usage_pct": 0.0,
          "overflow_h": 0,
          "overflow_v": 0,
          "overflow_total": 0
        }
      ]
    },
    "routing": {
      "drt_violations": 0,
      "detailed_wirelength_um": 20226.0,
      "total_vias": 5554
    },
    "synthesis": {
      "cell_count": 719,
      "flip_flop_count": 41,
      "total_inst_count": 2157
    },
    "critical_paths_setup": [
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "zero_out$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 3.79,
        "status": "MET",
        "arrival_ns": 6.183,
        "required_ns": 9.973,
        "logic_stages": 44
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "carry_out$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.2489,
        "status": "MET",
        "arrival_ns": 5.6398,
        "required_ns": 9.8887,
        "logic_stages": 44
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[14]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.4125,
        "status": "MET",
        "arrival_ns": 5.455,
        "required_ns": 9.8675,
        "logic_stages": 40
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[12]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.4453,
        "status": "MET",
        "arrival_ns": 5.4015,
        "required_ns": 9.8468,
        "logic_stages": 40
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[15]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.4858,
        "status": "MET",
        "arrival_ns": 5.3926,
        "required_ns": 9.8784,
        "logic_stages": 38
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[7]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.6089,
        "status": "MET",
        "arrival_ns": 5.2886,
        "required_ns": 9.8975,
        "logic_stages": 38
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[11]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.6322,
        "status": "MET",
        "arrival_ns": 5.3327,
        "required_ns": 9.9649,
        "logic_stages": 36
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[13]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.6594,
        "status": "MET",
        "arrival_ns": 5.2271,
        "required_ns": 9.8865,
        "logic_stages": 38
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[10]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.6754,
        "status": "MET",
        "arrival_ns": 5.2012,
        "required_ns": 9.8766,
        "logic_stages": 38
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[5]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.7413,
        "status": "MET",
        "arrival_ns": 5.1635,
        "required_ns": 9.9047,
        "logic_stages": 38
      },
      {
        "startpoint": "b_s1[2]$_DFF_PN0_",
        "endpoint": "result_out[6]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.7924,
        "status": "MET",
        "arrival_ns": 5.1171,
        "required_ns": 9.9094,
        "logic_stages": 36
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[4]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.8077,
        "status": "MET",
        "arrival_ns": 5.0629,
        "required_ns": 9.8706,
        "logic_stages": 32
      },
      {
        "startpoint": "b_s1[2]$_DFF_PN0_",
        "endpoint": "result_out[8]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.8959,
        "status": "MET",
        "arrival_ns": 5.0671,
        "required_ns": 9.963,
        "logic_stages": 38
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[9]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 4.9549,
        "status": "MET",
        "arrival_ns": 5.0073,
        "required_ns": 9.9623,
        "logic_stages": 38
      },
      {
        "startpoint": "b_s1[2]$_DFF_PN0_",
        "endpoint": "result_out[3]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 5.9202,
        "status": "MET",
        "arrival_ns": 3.9831,
        "required_ns": 9.9033,
        "logic_stages": 36
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[1]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 6.2155,
        "status": "MET",
        "arrival_ns": 3.7093,
        "required_ns": 9.9247,
        "logic_stages": 28
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[0]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 6.2535,
        "status": "MET",
        "arrival_ns": 3.6735,
        "required_ns": 9.927,
        "logic_stages": 28
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_",
        "endpoint": "result_out[2]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 6.29,
        "status": "MET",
        "arrival_ns": 3.586,
        "required_ns": 9.876,
        "logic_stages": 28
      },
      {
        "startpoint": "b_s1[1]$_DFF_PN0_",
        "endpoint": "overflow_out$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 6.3321,
        "status": "MET",
        "arrival_ns": 3.5732,
        "required_ns": 9.9052,
        "logic_stages": 32
      },
      {
        "startpoint": "result_out[10]$_DFF_PN0_",
        "endpoint": "result_out[10]",
        "path_group": "clk",
        "path_type": "max",
        "slack_ns": 6.7522,
        "status": "MET",
        "arrival_ns": 0.9978,
        "required_ns": 7.75,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[1]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3474,
        "status": "MET",
        "arrival_ns": 2.6978,
        "required_ns": 10.0452,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[2]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3476,
        "status": "MET",
        "arrival_ns": 2.6976,
        "required_ns": 10.0451,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[0]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3477,
        "status": "MET",
        "arrival_ns": 2.6973,
        "required_ns": 10.045,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[2]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3483,
        "status": "MET",
        "arrival_ns": 2.6967,
        "required_ns": 10.045,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[1]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3484,
        "status": "MET",
        "arrival_ns": 2.6967,
        "required_ns": 10.0452,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[2]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3486,
        "status": "MET",
        "arrival_ns": 2.6966,
        "required_ns": 10.0452,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[3]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3492,
        "status": "MET",
        "arrival_ns": 2.6961,
        "required_ns": 10.0453,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[3]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3493,
        "status": "MET",
        "arrival_ns": 2.6962,
        "required_ns": 10.0454,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[4]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3504,
        "status": "MET",
        "arrival_ns": 2.6951,
        "required_ns": 10.0455,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[3]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3504,
        "status": "MET",
        "arrival_ns": 2.6951,
        "required_ns": 10.0455,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[1]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3513,
        "status": "MET",
        "arrival_ns": 2.6982,
        "required_ns": 10.0495,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[0]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3515,
        "status": "MET",
        "arrival_ns": 2.6983,
        "required_ns": 10.0498,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[0]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3515,
        "status": "MET",
        "arrival_ns": 2.6984,
        "required_ns": 10.0499,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[1]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3516,
        "status": "MET",
        "arrival_ns": 2.6984,
        "required_ns": 10.05,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[2]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3516,
        "status": "MET",
        "arrival_ns": 2.6984,
        "required_ns": 10.05,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[3]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3516,
        "status": "MET",
        "arrival_ns": 2.698,
        "required_ns": 10.0496,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[4]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3535,
        "status": "MET",
        "arrival_ns": 2.6963,
        "required_ns": 10.0499,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[4]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3535,
        "status": "MET",
        "arrival_ns": 2.6943,
        "required_ns": 10.0478,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[0]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3536,
        "status": "MET",
        "arrival_ns": 2.6963,
        "required_ns": 10.0499,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[6]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "max",
        "slack_ns": 7.3552,
        "status": "MET",
        "arrival_ns": 2.6926,
        "required_ns": 10.0478,
        "logic_stages": 8
      }
    ],
    "critical_paths_hold": [
      {
        "startpoint": "valid_s1$_DFF_PN0_",
        "endpoint": "valid_out$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.2515,
        "status": "MET",
        "arrival_ns": 0.6005,
        "required_ns": 0.349,
        "logic_stages": 12
      },
      {
        "startpoint": "b_s1[7]$_DFF_PN0_",
        "endpoint": "carry_out$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.7967,
        "status": "MET",
        "arrival_ns": 1.1445,
        "required_ns": 0.3478,
        "logic_stages": 18
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "overflow_out$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.818,
        "status": "MET",
        "arrival_ns": 1.1508,
        "required_ns": 0.3328,
        "logic_stages": 18
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "result_out[11]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9071,
        "status": "MET",
        "arrival_ns": 1.256,
        "required_ns": 0.349,
        "logic_stages": 18
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "result_out[8]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9086,
        "status": "MET",
        "arrival_ns": 1.2555,
        "required_ns": 0.3469,
        "logic_stages": 18
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "result_out[9]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9151,
        "status": "MET",
        "arrival_ns": 1.2609,
        "required_ns": 0.3459,
        "logic_stages": 18
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "result_out[13]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9204,
        "status": "MET",
        "arrival_ns": 1.2647,
        "required_ns": 0.3443,
        "logic_stages": 18
      },
      {
        "startpoint": "opcode_s1[2]$_DFF_PN0_",
        "endpoint": "result_out[0]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.929,
        "status": "MET",
        "arrival_ns": 1.2794,
        "required_ns": 0.3505,
        "logic_stages": 22
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "result_out[15]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.937,
        "status": "MET",
        "arrival_ns": 1.276,
        "required_ns": 0.339,
        "logic_stages": 18
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "result_out[10]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9437,
        "status": "MET",
        "arrival_ns": 1.2819,
        "required_ns": 0.3382,
        "logic_stages": 18
      },
      {
        "startpoint": "opcode_s1[2]$_DFF_PN0_",
        "endpoint": "result_out[2]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9512,
        "status": "MET",
        "arrival_ns": 1.2809,
        "required_ns": 0.3297,
        "logic_stages": 18
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "result_out[14]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9644,
        "status": "MET",
        "arrival_ns": 1.2982,
        "required_ns": 0.3338,
        "logic_stages": 18
      },
      {
        "startpoint": "a_s1[1]$_DFF_PN0_",
        "endpoint": "result_out[1]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.973,
        "status": "MET",
        "arrival_ns": 1.3213,
        "required_ns": 0.3484,
        "logic_stages": 20
      },
      {
        "startpoint": "b_s1[6]$_DFF_PN0_",
        "endpoint": "result_out[6]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9949,
        "status": "MET",
        "arrival_ns": 1.3318,
        "required_ns": 0.337,
        "logic_stages": 20
      },
      {
        "startpoint": "opcode_s1[3]$_DFF_PN0_",
        "endpoint": "result_out[7]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 0.9993,
        "status": "MET",
        "arrival_ns": 1.3363,
        "required_ns": 0.337,
        "logic_stages": 22
      },
      {
        "startpoint": "opcode_s1[0]$_DFF_PN0_",
        "endpoint": "result_out[4]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 1.0206,
        "status": "MET",
        "arrival_ns": 1.3597,
        "required_ns": 0.3391,
        "logic_stages": 22
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_",
        "endpoint": "result_out[12]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 1.022,
        "status": "MET",
        "arrival_ns": 1.3434,
        "required_ns": 0.3214,
        "logic_stages": 18
      },
      {
        "startpoint": "opcode_s1[3]$_DFF_PN0_",
        "endpoint": "result_out[5]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 1.0297,
        "status": "MET",
        "arrival_ns": 1.3675,
        "required_ns": 0.3378,
        "logic_stages": 22
      },
      {
        "startpoint": "opcode_s1[3]$_DFF_PN0_",
        "endpoint": "zero_out$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 1.0655,
        "status": "MET",
        "arrival_ns": 1.4138,
        "required_ns": 0.3482,
        "logic_stages": 22
      },
      {
        "startpoint": "opcode_s1[1]$_DFF_PN0_",
        "endpoint": "result_out[3]$_DFF_PN0_",
        "path_group": "clk",
        "path_type": "min",
        "slack_ns": 1.088,
        "status": "MET",
        "arrival_ns": 1.4194,
        "required_ns": 0.3314,
        "logic_stages": 18
      },
      {
        "startpoint": "rst_n",
        "endpoint": "valid_s1$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7519,
        "status": "MET",
        "arrival_ns": 2.6824,
        "required_ns": 0.9306,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "valid_out$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7528,
        "status": "MET",
        "arrival_ns": 2.6833,
        "required_ns": 0.9305,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[12]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7538,
        "status": "MET",
        "arrival_ns": 2.6843,
        "required_ns": 0.9306,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[7]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7571,
        "status": "MET",
        "arrival_ns": 2.687,
        "required_ns": 0.93,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[7]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7573,
        "status": "MET",
        "arrival_ns": 2.6879,
        "required_ns": 0.9306,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[14]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7574,
        "status": "MET",
        "arrival_ns": 2.6886,
        "required_ns": 0.9312,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[9]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7575,
        "status": "MET",
        "arrival_ns": 2.6887,
        "required_ns": 0.9312,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[13]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7576,
        "status": "MET",
        "arrival_ns": 2.6883,
        "required_ns": 0.9307,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[11]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7581,
        "status": "MET",
        "arrival_ns": 2.6896,
        "required_ns": 0.9315,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "carry_out$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7581,
        "status": "MET",
        "arrival_ns": 2.6896,
        "required_ns": 0.9315,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[7]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7582,
        "status": "MET",
        "arrival_ns": 2.6895,
        "required_ns": 0.9313,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[8]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7583,
        "status": "MET",
        "arrival_ns": 2.6892,
        "required_ns": 0.9309,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[15]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7583,
        "status": "MET",
        "arrival_ns": 2.6896,
        "required_ns": 0.9313,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "zero_out$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7583,
        "status": "MET",
        "arrival_ns": 2.6899,
        "required_ns": 0.9316,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[10]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7583,
        "status": "MET",
        "arrival_ns": 2.6901,
        "required_ns": 0.9317,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[6]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7584,
        "status": "MET",
        "arrival_ns": 2.69,
        "required_ns": 0.9317,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[5]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7586,
        "status": "MET",
        "arrival_ns": 2.6886,
        "required_ns": 0.93,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[5]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7596,
        "status": "MET",
        "arrival_ns": 2.6894,
        "required_ns": 0.9299,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[5]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.76,
        "status": "MET",
        "arrival_ns": 2.6903,
        "required_ns": 0.9303,
        "logic_stages": 8
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[6]$_DFF_PN0_",
        "path_group": "asynchronous",
        "path_type": "min",
        "slack_ns": 1.7623,
        "status": "MET",
        "arrival_ns": 2.6918,
        "required_ns": 0.9295,
        "logic_stages": 8
      }
    ],
    "setup_endpoints": [
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "zero_out$_DFF_PN0_/D",
        "slack_ns": 3.79,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "carry_out$_DFF_PN0_/D",
        "slack_ns": 4.25,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[14]$_DFF_PN0_/D",
        "slack_ns": 4.41,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[12]$_DFF_PN0_/D",
        "slack_ns": 4.45,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[15]$_DFF_PN0_/D",
        "slack_ns": 4.49,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[7]$_DFF_PN0_/D",
        "slack_ns": 4.61,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[11]$_DFF_PN0_/D",
        "slack_ns": 4.63,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[13]$_DFF_PN0_/D",
        "slack_ns": 4.66,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[10]$_DFF_PN0_/D",
        "slack_ns": 4.68,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[5]$_DFF_PN0_/D",
        "slack_ns": 4.74,
        "status": "MET"
      },
      {
        "startpoint": "b_s1[2]$_DFF_PN0_/Q",
        "endpoint": "result_out[6]$_DFF_PN0_/D",
        "slack_ns": 4.79,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[4]$_DFF_PN0_/D",
        "slack_ns": 4.81,
        "status": "MET"
      },
      {
        "startpoint": "b_s1[2]$_DFF_PN0_/Q",
        "endpoint": "result_out[8]$_DFF_PN0_/D",
        "slack_ns": 4.9,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[9]$_DFF_PN0_/D",
        "slack_ns": 4.95,
        "status": "MET"
      },
      {
        "startpoint": "b_s1[2]$_DFF_PN0_/Q",
        "endpoint": "result_out[3]$_DFF_PN0_/D",
        "slack_ns": 5.92,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[1]$_DFF_PN0_/D",
        "slack_ns": 6.22,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[0]$_DFF_PN0_/D",
        "slack_ns": 6.25,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[2]$_DFF_PN0_/D",
        "slack_ns": 6.29,
        "status": "MET"
      },
      {
        "startpoint": "b_s1[1]$_DFF_PN0_/Q",
        "endpoint": "overflow_out$_DFF_PN0_/D",
        "slack_ns": 6.33,
        "status": "MET"
      },
      {
        "startpoint": "result_out[10]$_DFF_PN0_/Q",
        "endpoint": "result_out[10]",
        "slack_ns": 6.75,
        "status": "MET"
      },
      {
        "startpoint": "zero_out$_DFF_PN0_/Q",
        "endpoint": "zero_out",
        "slack_ns": 6.76,
        "status": "MET"
      },
      {
        "startpoint": "result_out[6]$_DFF_PN0_/Q",
        "endpoint": "result_out[6]",
        "slack_ns": 6.77,
        "status": "MET"
      },
      {
        "startpoint": "result_out[15]$_DFF_PN0_/Q",
        "endpoint": "result_out[15]",
        "slack_ns": 6.78,
        "status": "MET"
      },
      {
        "startpoint": "result_out[15]$_DFF_PN0_/Q",
        "endpoint": "neg_out",
        "slack_ns": 6.78,
        "status": "MET"
      },
      {
        "startpoint": "result_out[4]$_DFF_PN0_/Q",
        "endpoint": "result_out[4]",
        "slack_ns": 6.79,
        "status": "MET"
      },
      {
        "startpoint": "result_out[9]$_DFF_PN0_/Q",
        "endpoint": "result_out[9]",
        "slack_ns": 6.8,
        "status": "MET"
      },
      {
        "startpoint": "result_out[8]$_DFF_PN0_/Q",
        "endpoint": "result_out[8]",
        "slack_ns": 6.8,
        "status": "MET"
      },
      {
        "startpoint": "result_out[11]$_DFF_PN0_/Q",
        "endpoint": "result_out[11]",
        "slack_ns": 6.8,
        "status": "MET"
      },
      {
        "startpoint": "result_out[13]$_DFF_PN0_/Q",
        "endpoint": "result_out[13]",
        "slack_ns": 6.8,
        "status": "MET"
      },
      {
        "startpoint": "carry_out$_DFF_PN0_/Q",
        "endpoint": "carry_out",
        "slack_ns": 6.8,
        "status": "MET"
      },
      {
        "startpoint": "result_out[14]$_DFF_PN0_/Q",
        "endpoint": "result_out[14]",
        "slack_ns": 6.8,
        "status": "MET"
      },
      {
        "startpoint": "valid_out$_DFF_PN0_/Q",
        "endpoint": "valid_out",
        "slack_ns": 6.81,
        "status": "MET"
      },
      {
        "startpoint": "overflow_out$_DFF_PN0_/Q",
        "endpoint": "overflow_out",
        "slack_ns": 6.81,
        "status": "MET"
      },
      {
        "startpoint": "result_out[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[7]",
        "slack_ns": 6.81,
        "status": "MET"
      },
      {
        "startpoint": "result_out[5]$_DFF_PN0_/Q",
        "endpoint": "result_out[5]",
        "slack_ns": 6.81,
        "status": "MET"
      },
      {
        "startpoint": "result_out[12]$_DFF_PN0_/Q",
        "endpoint": "result_out[12]",
        "slack_ns": 6.81,
        "status": "MET"
      },
      {
        "startpoint": "result_out[2]$_DFF_PN0_/Q",
        "endpoint": "result_out[2]",
        "slack_ns": 6.82,
        "status": "MET"
      },
      {
        "startpoint": "result_out[0]$_DFF_PN0_/Q",
        "endpoint": "result_out[0]",
        "slack_ns": 6.82,
        "status": "MET"
      },
      {
        "startpoint": "result_out[3]$_DFF_PN0_/Q",
        "endpoint": "result_out[3]",
        "slack_ns": 6.82,
        "status": "MET"
      },
      {
        "startpoint": "result_out[1]$_DFF_PN0_/Q",
        "endpoint": "result_out[1]",
        "slack_ns": 6.82,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[1]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[2]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[0]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[2]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[1]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[2]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[3]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[3]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[4]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[3]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[1]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[0]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[0]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[1]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[2]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[3]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[4]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[4]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[0]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.35,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[6]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "overflow_out$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[6]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[5]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[5]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[5]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[6]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[10]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "zero_out$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[15]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[8]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[7]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "carry_out$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[11]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[13]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[9]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[7]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[14]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[7]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[12]$_DFF_PN0_/RESET_B",
        "slack_ns": 7.36,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "valid_out$_DFF_PN0_/RESET_B",
        "slack_ns": 7.37,
        "status": "MET"
      }
    ],
    "hold_endpoints": [
      {
        "startpoint": "valid_s1$_DFF_PN0_/Q",
        "endpoint": "valid_out$_DFF_PN0_/D",
        "slack_ns": 0.25,
        "status": "MET"
      },
      {
        "startpoint": "b_s1[7]$_DFF_PN0_/Q",
        "endpoint": "carry_out$_DFF_PN0_/D",
        "slack_ns": 0.8,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "overflow_out$_DFF_PN0_/D",
        "slack_ns": 0.82,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[11]$_DFF_PN0_/D",
        "slack_ns": 0.91,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[8]$_DFF_PN0_/D",
        "slack_ns": 0.91,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[9]$_DFF_PN0_/D",
        "slack_ns": 0.92,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[13]$_DFF_PN0_/D",
        "slack_ns": 0.92,
        "status": "MET"
      },
      {
        "startpoint": "opcode_s1[2]$_DFF_PN0_/Q",
        "endpoint": "result_out[0]$_DFF_PN0_/D",
        "slack_ns": 0.93,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[15]$_DFF_PN0_/D",
        "slack_ns": 0.94,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[10]$_DFF_PN0_/D",
        "slack_ns": 0.94,
        "status": "MET"
      },
      {
        "startpoint": "opcode_s1[2]$_DFF_PN0_/Q",
        "endpoint": "result_out[2]$_DFF_PN0_/D",
        "slack_ns": 0.95,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[14]$_DFF_PN0_/D",
        "slack_ns": 0.96,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[1]$_DFF_PN0_/Q",
        "endpoint": "result_out[1]$_DFF_PN0_/D",
        "slack_ns": 0.97,
        "status": "MET"
      },
      {
        "startpoint": "b_s1[6]$_DFF_PN0_/Q",
        "endpoint": "result_out[6]$_DFF_PN0_/D",
        "slack_ns": 0.99,
        "status": "MET"
      },
      {
        "startpoint": "opcode_s1[3]$_DFF_PN0_/Q",
        "endpoint": "result_out[7]$_DFF_PN0_/D",
        "slack_ns": 1.0,
        "status": "MET"
      },
      {
        "startpoint": "opcode_s1[0]$_DFF_PN0_/Q",
        "endpoint": "result_out[4]$_DFF_PN0_/D",
        "slack_ns": 1.02,
        "status": "MET"
      },
      {
        "startpoint": "a_s1[7]$_DFF_PN0_/Q",
        "endpoint": "result_out[12]$_DFF_PN0_/D",
        "slack_ns": 1.02,
        "status": "MET"
      },
      {
        "startpoint": "opcode_s1[3]$_DFF_PN0_/Q",
        "endpoint": "result_out[5]$_DFF_PN0_/D",
        "slack_ns": 1.03,
        "status": "MET"
      },
      {
        "startpoint": "opcode_s1[3]$_DFF_PN0_/Q",
        "endpoint": "zero_out$_DFF_PN0_/D",
        "slack_ns": 1.07,
        "status": "MET"
      },
      {
        "startpoint": "opcode_s1[1]$_DFF_PN0_/Q",
        "endpoint": "result_out[3]$_DFF_PN0_/D",
        "slack_ns": 1.09,
        "status": "MET"
      },
      {
        "startpoint": "a_in[4]",
        "endpoint": "a_s1[4]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "a_in[6]",
        "endpoint": "a_s1[6]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "b_in[4]",
        "endpoint": "b_s1[4]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "b_in[7]",
        "endpoint": "b_s1[7]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "opcode_in[1]",
        "endpoint": "opcode_s1[1]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "b_in[3]",
        "endpoint": "b_s1[3]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "b_in[6]",
        "endpoint": "b_s1[6]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "a_in[2]",
        "endpoint": "a_s1[2]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "b_in[0]",
        "endpoint": "b_s1[0]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "a_in[3]",
        "endpoint": "a_s1[3]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "valid_in",
        "endpoint": "valid_s1$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "a_in[1]",
        "endpoint": "a_s1[1]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "a_in[7]",
        "endpoint": "a_s1[7]$_DFF_PN0_/D",
        "slack_ns": 1.73,
        "status": "MET"
      },
      {
        "startpoint": "b_in[1]",
        "endpoint": "b_s1[1]$_DFF_PN0_/D",
        "slack_ns": 1.74,
        "status": "MET"
      },
      {
        "startpoint": "a_in[5]",
        "endpoint": "a_s1[5]$_DFF_PN0_/D",
        "slack_ns": 1.74,
        "status": "MET"
      },
      {
        "startpoint": "b_in[5]",
        "endpoint": "b_s1[5]$_DFF_PN0_/D",
        "slack_ns": 1.74,
        "status": "MET"
      },
      {
        "startpoint": "a_in[0]",
        "endpoint": "a_s1[0]$_DFF_PN0_/D",
        "slack_ns": 1.74,
        "status": "MET"
      },
      {
        "startpoint": "opcode_in[0]",
        "endpoint": "opcode_s1[0]$_DFF_PN0_/D",
        "slack_ns": 1.74,
        "status": "MET"
      },
      {
        "startpoint": "opcode_in[3]",
        "endpoint": "opcode_s1[3]$_DFF_PN0_/D",
        "slack_ns": 1.74,
        "status": "MET"
      },
      {
        "startpoint": "opcode_in[2]",
        "endpoint": "opcode_s1[2]$_DFF_PN0_/D",
        "slack_ns": 1.75,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "valid_s1$_DFF_PN0_/RESET_B",
        "slack_ns": 1.75,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "valid_out$_DFF_PN0_/RESET_B",
        "slack_ns": 1.75,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[12]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.75,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[7]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[7]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[14]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[9]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[13]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[11]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "carry_out$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[7]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[8]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[15]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "zero_out$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[10]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[6]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[5]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[5]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[5]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[6]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "overflow_out$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[6]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[4]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[0]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[4]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.76,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[2]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[3]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[1]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[0]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[0]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[1]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[3]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[4]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[3]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[3]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "result_out[2]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[1]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "a_s1[2]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "b_s1[0]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      },
      {
        "startpoint": "rst_n",
        "endpoint": "opcode_s1[2]$_DFF_PN0_/RESET_B",
        "slack_ns": 1.77,
        "status": "MET"
      }
    ],
    "diagnostics": [
      "Timing and detailed routing checks are clean at the evaluated corner (0 DRC violations)."
    ],
    "raw_sources": [
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/1_synth.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/2_1_floorplan.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/2_2_floorplan_macro.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/2_3_floorplan_tapcell.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/2_4_floorplan_pdn.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/3_1_place_gp_skip_io.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/3_2_place_iop.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/3_3_place_gp.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/3_4_place_resized.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/3_5_place_dp.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/4_1_cts.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/5_1_grt.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/5_2_route.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/5_3_fillcell.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/6_1_fill.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/6_report.json",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/5_1_grt.log",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/5_2_route.log",
      "/OpenROAD-flow-scripts/flow/logs/sky130hd/pipelined_alu8/base/6_report.log",
      "/__w/pd-project/pd-project/out/stage1_alu8/sta_reports/sta_summary.rpt",
      "/__w/pd-project/pd-project/out/stage1_alu8/sta_reports/power.rpt",
      "/OpenROAD-flow-scripts/flow/reports/sky130hd/pipelined_alu8/base/6_finish.rpt"
    ],
    "antenna": {
      "initial_antenna_violations": 0,
      "final_antenna_violations": 0,
      "antenna_jumpers_inserted": null,
      "antenna_diodes_inserted": null
    }
  },
  "stage2_simd_mac": {
    "design": "simd_mac_engine",
    "platform": "sky130hd",
    "clock_period_ns": 6.5,
    "sklearn_enabled": true,
    "baseline_run_id": "iter00_baseline",
    "best_run_id": "iter04_gaussian",
    "pareto_run_ids": [
      "iter00_baseline",
      "iter04_gaussian"
    ],
    "feature_importance": [
      {
        "knob": "CORE_UTILIZATION",
        "importance": 0.2969
      },
      {
        "knob": "ABC_AREA",
        "importance": 0.162
      },
      {
        "knob": "TNS_END_PERCENT",
        "importance": 0.1197
      },
      {
        "knob": "PLACE_DENSITY",
        "importance": 0.1128
      },
      {
        "knob": "ROUTING_LAYER_ADJUSTMENT",
        "importance": 0.0871
      },
      {
        "knob": "HOLD_SLACK_MARGIN",
        "importance": 0.0734
      },
      {
        "knob": "SETUP_SLACK_MARGIN",
        "importance": 0.0665
      },
      {
        "knob": "CTS_CLUSTER_SIZE",
        "importance": 0.046
      },
      {
        "knob": "CELL_PAD_IN_SITES_GLOBAL_PLACEMENT",
        "importance": 0.0355
      }
    ],
    "total_runs": 5,
    "successful_runs": 5,
    "history": [
      {
        "run_id": "iter00_baseline",
        "status": "ok",
        "elapsed_s": 370.48,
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
            "clock_skew_setup_ns": 0.303767,
            "clock_skew_hold_ns": 0.134892,
            "setup_violation_count": 20,
            "hold_violation_count": 0,
            "wns_setup_ns": -0.44224580804754066,
            "tns_setup_ns": -2.3413729395786635,
            "wns_hold_ns": 0.24238400861355455,
            "tns_hold_ns": 0.0,
            "drv_violator_lines": 0,
            "effective_period_ns": 6.9422,
            "achieved_fmax_mhz": 144.05
          },
          "power": {
            "internal_power_w": 0.01217911,
            "switching_power_w": 0.009346048,
            "leakage_power_w": 4.455374e-08,
            "total_power_w": 0.0215252,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": 98339.32,
            "utilization_pct": 58.03,
            "die_area_um2": 181003.45,
            "core_area_um2": 169471.29
          },
          "congestion": {
            "total_overflow": 0,
            "global_wirelength_um": 383384.0,
            "max_layer_usage_pct": 37.58,
            "layers": [
              {
                "layer": "li1",
                "dir": "V",
                "resource": 0,
                "demand": 0,
                "usage_pct": 0.0,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met1",
                "dir": "H",
                "resource": 46084,
                "demand": 17320,
                "usage_pct": 37.58,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met2",
                "dir": "V",
                "resource": 47154,
                "demand": 17263,
                "usage_pct": 36.61,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met3",
                "dir": "H",
                "resource": 31775,
                "demand": 3186,
                "usage_pct": 10.03,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met4",
                "dir": "V",
                "resource": 20526,
                "demand": 1954,
                "usage_pct": 9.52,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met5",
                "dir": "H",
                "resource": 3648,
                "demand": 112,
                "usage_pct": 3.07,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              }
            ]
          },
          "routing": {
            "drt_violations": 0,
            "detailed_wirelength_um": 247320.0,
            "total_vias": 63537
          },
          "synthesis": {
            "cell_count": 8767,
            "flip_flop_count": 727,
            "total_inst_count": 24251
          },
          "critical_paths_setup": [
            {
              "startpoint": "s1_b0[5]$_DFF_PN0_",
              "endpoint": "s2_pos_mask[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.4422,
              "status": "VIOLATED",
              "arrival_ns": 7.3149,
              "required_ns": 6.8727,
              "logic_stages": 56
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_",
              "endpoint": "s2_p0[30]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.4412,
              "status": "VIOLATED",
              "arrival_ns": 7.2893,
              "required_ns": 6.848,
              "logic_stages": 60
            },
            {
              "startpoint": "s1_b2[4]$_DFF_PN0_",
              "endpoint": "s2_pos_mask[2]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.3458,
              "status": "VIOLATED",
              "arrival_ns": 7.1823,
              "required_ns": 6.8365,
              "logic_stages": 56
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_",
              "endpoint": "s2_p0[28]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.2313,
              "status": "VIOLATED",
              "arrival_ns": 7.1294,
              "required_ns": 6.8981,
              "logic_stages": 56
            },
            {
              "startpoint": "s1_b3[3]$_DFF_PN0_",
              "endpoint": "s2_pos_mask[3]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.1549,
              "status": "VIOLATED",
              "arrival_ns": 6.9838,
              "required_ns": 6.8288,
              "logic_stages": 54
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_",
              "endpoint": "s3_val[35]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.1247,
              "status": "VIOLATED",
              "arrival_ns": 6.9366,
              "required_ns": 6.8119,
              "logic_stages": 64
            },
            {
              "startpoint": "s2_p2[8]$_DFF_PN0_",
              "endpoint": "s3_val[37]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.1219,
              "status": "VIOLATED",
              "arrival_ns": 6.9978,
              "required_ns": 6.8759,
              "logic_stages": 62
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_",
              "endpoint": "acc_reg[35]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.1108,
              "status": "VIOLATED",
              "arrival_ns": 6.9348,
              "required_ns": 6.8241,
              "logic_stages": 64
            },
            {
              "startpoint": "s2_p2[8]$_DFF_PN0_",
              "endpoint": "s3_val[39]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0711,
              "status": "VIOLATED",
              "arrival_ns": 6.9555,
              "required_ns": 6.8844,
              "logic_stages": 62
            },
            {
              "startpoint": "s2_p3[24]$_DFF_PN0_",
              "endpoint": "s3_val[4]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0697,
              "status": "VIOLATED",
              "arrival_ns": 6.8855,
              "required_ns": 6.8158,
              "logic_stages": 72
            },
            {
              "startpoint": "s1_b1[1]$_DFF_PN0_",
              "endpoint": "s2_pos_mask[1]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0444,
              "status": "VIOLATED",
              "arrival_ns": 6.879,
              "required_ns": 6.8346,
              "logic_stages": 56
            },
            {
              "startpoint": "s2_p0[13]$_DFF_PN0_",
              "endpoint": "s3_val[38]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0431,
              "status": "VIOLATED",
              "arrival_ns": 6.9262,
              "required_ns": 6.8831,
              "logic_stages": 66
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[27]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0324,
              "status": "VIOLATED",
              "arrival_ns": 6.8613,
              "required_ns": 6.8289,
              "logic_stages": 58
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[1]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0315,
              "status": "VIOLATED",
              "arrival_ns": 6.8558,
              "required_ns": 6.8242,
              "logic_stages": 56
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_",
              "endpoint": "s3_val[17]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0267,
              "status": "VIOLATED",
              "arrival_ns": 6.9178,
              "required_ns": 6.8911,
              "logic_stages": 68
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_",
              "endpoint": "acc_reg[37]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0235,
              "status": "VIOLATED",
              "arrival_ns": 6.9181,
              "required_ns": 6.8946,
              "logic_stages": 66
            },
            {
              "startpoint": "s2_p3[24]$_DFF_PN0_",
              "endpoint": "s3_val[9]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0116,
              "status": "VIOLATED",
              "arrival_ns": 6.8731,
              "required_ns": 6.8615,
              "logic_stages": 74
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_",
              "endpoint": "s2_p0[31]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0109,
              "status": "VIOLATED",
              "arrival_ns": 6.8956,
              "required_ns": 6.8848,
              "logic_stages": 58
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_",
              "endpoint": "s2_p0[29]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0029,
              "status": "VIOLATED",
              "arrival_ns": 6.8475,
              "required_ns": 6.8446,
              "logic_stages": 58
            },
            {
              "startpoint": "s2_p2[8]$_DFF_PN0_",
              "endpoint": "s3_val[29]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": -0.0008,
              "status": "VIOLATED",
              "arrival_ns": 6.7952,
              "required_ns": 6.7944,
              "logic_stages": 58
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p2[24]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2533,
              "status": "MET",
              "arrival_ns": 2.7761,
              "required_ns": 7.0293,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p2[25]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2545,
              "status": "MET",
              "arrival_ns": 2.775,
              "required_ns": 7.0294,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2609,
              "status": "MET",
              "arrival_ns": 2.7828,
              "required_ns": 7.0438,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.261,
              "status": "MET",
              "arrival_ns": 2.7828,
              "required_ns": 7.0438,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "acc_reg[34]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.271,
              "status": "MET",
              "arrival_ns": 2.7743,
              "required_ns": 7.0453,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "result_out[22]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2711,
              "status": "MET",
              "arrival_ns": 2.7806,
              "required_ns": 7.0517,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "result_out[19]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2711,
              "status": "MET",
              "arrival_ns": 2.7806,
              "required_ns": 7.0517,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "result_out[2]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2711,
              "status": "MET",
              "arrival_ns": 2.7805,
              "required_ns": 7.0516,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "result_out[3]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2724,
              "status": "MET",
              "arrival_ns": 2.7804,
              "required_ns": 7.0528,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "result_out[27]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2725,
              "status": "MET",
              "arrival_ns": 2.7802,
              "required_ns": 7.0528,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "result_out[31]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2728,
              "status": "MET",
              "arrival_ns": 2.7801,
              "required_ns": 7.0529,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s3_mode[0]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.273,
              "status": "MET",
              "arrival_ns": 2.7806,
              "required_ns": 7.0536,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s3_mode[1]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2731,
              "status": "MET",
              "arrival_ns": 2.7805,
              "required_ns": 7.0535,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s3_mode[2]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2732,
              "status": "MET",
              "arrival_ns": 2.7803,
              "required_ns": 7.0535,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "sat_flag_out$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2732,
              "status": "MET",
              "arrival_ns": 2.78,
              "required_ns": 7.0533,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_bias[28]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2734,
              "status": "MET",
              "arrival_ns": 2.7802,
              "required_ns": 7.0535,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_bias[28]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2742,
              "status": "MET",
              "arrival_ns": 2.7792,
              "required_ns": 7.0534,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[8]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2792,
              "status": "MET",
              "arrival_ns": 2.7552,
              "required_ns": 7.0344,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_bias[29]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2823,
              "status": "MET",
              "arrival_ns": 2.7806,
              "required_ns": 7.0629,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[24]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2825,
              "status": "MET",
              "arrival_ns": 2.7829,
              "required_ns": 7.0654,
              "logic_stages": 16
            }
          ],
          "critical_paths_hold": [
            {
              "startpoint": "vec_a_in[51]",
              "endpoint": "s1_a3[3]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2424,
              "status": "MET",
              "arrival_ns": 1.0521,
              "required_ns": 0.8097,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[35]",
              "endpoint": "s1_a2[3]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.257,
              "status": "MET",
              "arrival_ns": 1.0621,
              "required_ns": 0.8051,
              "logic_stages": 10
            },
            {
              "startpoint": "s1_mode[0]$_DFF_PN0_",
              "endpoint": "s2_mode[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2571,
              "status": "MET",
              "arrival_ns": 1.0293,
              "required_ns": 0.7721,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_bias[28]$_DFF_PN0_",
              "endpoint": "s2_bias[28]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2574,
              "status": "MET",
              "arrival_ns": 1.02,
              "required_ns": 0.7626,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_mode[2]$_DFF_PN0_",
              "endpoint": "s2_mode[2]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2576,
              "status": "MET",
              "arrival_ns": 1.0296,
              "required_ns": 0.772,
              "logic_stages": 16
            },
            {
              "startpoint": "vec_a_in[34]",
              "endpoint": "s1_a2[2]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.258,
              "status": "MET",
              "arrival_ns": 1.0617,
              "required_ns": 0.8037,
              "logic_stages": 10
            },
            {
              "startpoint": "s2_pos_mask[0]$_DFF_PN0_",
              "endpoint": "s3_pos_mask[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2591,
              "status": "MET",
              "arrival_ns": 1.066,
              "required_ns": 0.8068,
              "logic_stages": 16
            },
            {
              "startpoint": "vec_a_in[0]",
              "endpoint": "s1_a0[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2592,
              "status": "MET",
              "arrival_ns": 1.0622,
              "required_ns": 0.803,
              "logic_stages": 10
            },
            {
              "startpoint": "s2_pos_mask[2]$_DFF_PN0_",
              "endpoint": "s3_pos_mask[2]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2596,
              "status": "MET",
              "arrival_ns": 1.0421,
              "required_ns": 0.7826,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_mode[1]$_DFF_PN0_",
              "endpoint": "s2_mode[1]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2607,
              "status": "MET",
              "arrival_ns": 1.0324,
              "required_ns": 0.7718,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_bias[0]$_DFF_PN0_",
              "endpoint": "s2_bias[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.261,
              "status": "MET",
              "arrival_ns": 1.0405,
              "required_ns": 0.7795,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_bias[11]$_DFF_PN0_",
              "endpoint": "s2_bias[11]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2611,
              "status": "MET",
              "arrival_ns": 1.0406,
              "required_ns": 0.7795,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_shift[2]$_DFF_PN0_",
              "endpoint": "s2_shift[2]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2618,
              "status": "MET",
              "arrival_ns": 1.0317,
              "required_ns": 0.7699,
              "logic_stages": 16
            },
            {
              "startpoint": "vec_a_in[6]",
              "endpoint": "s1_a0[6]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2621,
              "status": "MET",
              "arrival_ns": 1.0642,
              "required_ns": 0.8022,
              "logic_stages": 10
            },
            {
              "startpoint": "s2_pos_mask[1]$_DFF_PN0_",
              "endpoint": "s3_pos_mask[1]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2628,
              "status": "MET",
              "arrival_ns": 1.0427,
              "required_ns": 0.7799,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_shift[0]$_DFF_PN0_",
              "endpoint": "s2_shift[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2631,
              "status": "MET",
              "arrival_ns": 1.0418,
              "required_ns": 0.7787,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_shift[3]$_DFF_PN0_",
              "endpoint": "s2_shift[3]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2632,
              "status": "MET",
              "arrival_ns": 1.0333,
              "required_ns": 0.7701,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_bias[13]$_DFF_PN0_",
              "endpoint": "s2_bias[13]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2635,
              "status": "MET",
              "arrival_ns": 1.043,
              "required_ns": 0.7795,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_bias[30]$_DFF_PN0_",
              "endpoint": "s2_bias[30]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2635,
              "status": "MET",
              "arrival_ns": 1.0336,
              "required_ns": 0.7701,
              "logic_stages": 16
            },
            {
              "startpoint": "s1_bias[17]$_DFF_PN0_",
              "endpoint": "s2_bias[17]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2639,
              "status": "MET",
              "arrival_ns": 1.0449,
              "required_ns": 0.781,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[0][44]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2947,
              "status": "MET",
              "arrival_ns": 1.523,
              "required_ns": 1.2283,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][44]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2982,
              "status": "MET",
              "arrival_ns": 1.5264,
              "required_ns": 1.2282,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][44]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3016,
              "status": "MET",
              "arrival_ns": 1.53,
              "required_ns": 1.2284,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[1][44]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3053,
              "status": "MET",
              "arrival_ns": 1.5341,
              "required_ns": 1.2288,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][6]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3157,
              "status": "MET",
              "arrival_ns": 1.5507,
              "required_ns": 1.2349,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[1][6]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3164,
              "status": "MET",
              "arrival_ns": 1.5507,
              "required_ns": 1.2343,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[1][7]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3164,
              "status": "MET",
              "arrival_ns": 1.5536,
              "required_ns": 1.2372,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][6]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3176,
              "status": "MET",
              "arrival_ns": 1.5528,
              "required_ns": 1.2352,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][7]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3196,
              "status": "MET",
              "arrival_ns": 1.5574,
              "required_ns": 1.2378,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][7]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3197,
              "status": "MET",
              "arrival_ns": 1.5575,
              "required_ns": 1.2379,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][8]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3198,
              "status": "MET",
              "arrival_ns": 1.5575,
              "required_ns": 1.2377,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[0][7]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3205,
              "status": "MET",
              "arrival_ns": 1.5568,
              "required_ns": 1.2363,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][9]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3206,
              "status": "MET",
              "arrival_ns": 1.5573,
              "required_ns": 1.2367,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[1][9]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3208,
              "status": "MET",
              "arrival_ns": 1.5575,
              "required_ns": 1.2367,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][9]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3212,
              "status": "MET",
              "arrival_ns": 1.5587,
              "required_ns": 1.2375,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[0][8]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3226,
              "status": "MET",
              "arrival_ns": 1.5608,
              "required_ns": 1.2383,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[1][8]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3242,
              "status": "MET",
              "arrival_ns": 1.563,
              "required_ns": 1.2388,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][8]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3249,
              "status": "MET",
              "arrival_ns": 1.564,
              "required_ns": 1.239,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b3[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.327,
              "status": "MET",
              "arrival_ns": 1.5675,
              "required_ns": 1.2405,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][62]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.3273,
              "status": "MET",
              "arrival_ns": 1.566,
              "required_ns": 1.2387,
              "logic_stages": 12
            }
          ],
          "setup_endpoints": [
            {
              "startpoint": "s1_b0[5]$_DFF_PN0_/Q",
              "endpoint": "s2_pos_mask[0]$_DFF_PN0_/D",
              "slack_ns": -0.44,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[30]$_DFF_PN0_/D",
              "slack_ns": -0.44,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s1_b2[4]$_DFF_PN0_/Q",
              "endpoint": "s2_pos_mask[2]$_DFF_PN0_/D",
              "slack_ns": -0.35,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[28]$_DFF_PN0_/D",
              "slack_ns": -0.23,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s1_b3[3]$_DFF_PN0_/Q",
              "endpoint": "s2_pos_mask[3]$_DFF_PN0_/D",
              "slack_ns": -0.15,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_/Q",
              "endpoint": "s3_val[35]$_DFFE_PN0P_/D",
              "slack_ns": -0.12,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p2[8]$_DFF_PN0_/Q",
              "endpoint": "s3_val[37]$_DFFE_PN0P_/D",
              "slack_ns": -0.12,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[35]$_DFFE_PN0P_/D",
              "slack_ns": -0.11,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p2[8]$_DFF_PN0_/Q",
              "endpoint": "s3_val[39]$_DFFE_PN0P_/D",
              "slack_ns": -0.07,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p3[24]$_DFF_PN0_/Q",
              "endpoint": "s3_val[4]$_DFFE_PN0P_/D",
              "slack_ns": -0.07,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s1_b1[1]$_DFF_PN0_/Q",
              "endpoint": "s2_pos_mask[1]$_DFF_PN0_/D",
              "slack_ns": -0.04,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p0[13]$_DFF_PN0_/Q",
              "endpoint": "s3_val[38]$_DFFE_PN0P_/D",
              "slack_ns": -0.04,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[27]$_DFFE_PN0P_/D",
              "slack_ns": -0.03,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[1]$_DFFE_PN0P_/D",
              "slack_ns": -0.03,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_/Q",
              "endpoint": "s3_val[17]$_DFFE_PN0P_/D",
              "slack_ns": -0.03,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[37]$_DFFE_PN0P_/D",
              "slack_ns": -0.02,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s2_p3[24]$_DFF_PN0_/Q",
              "endpoint": "s3_val[9]$_DFFE_PN0P_/D",
              "slack_ns": -0.01,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[31]$_DFF_PN0_/D",
              "slack_ns": -0.01,
              "status": "VIOLATED"
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[29]$_DFF_PN0_/D",
              "slack_ns": 0.0,
              "status": "MET"
            },
            {
              "startpoint": "s2_p2[8]$_DFF_PN0_/Q",
              "endpoint": "s3_val[29]$_DFFE_PN0P_/D",
              "slack_ns": 0.0,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[13]$_DFF_PN0_/Q",
              "endpoint": "s3_val[31]$_DFFE_PN0P_/D",
              "slack_ns": 0.0,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[13]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[38]$_DFFE_PN0P_/D",
              "slack_ns": 0.01,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[39]$_DFFE_PN0P_/D",
              "slack_ns": 0.02,
              "status": "MET"
            },
            {
              "startpoint": "s1_b3[3]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[31]$_DFF_PN0_/D",
              "slack_ns": 0.02,
              "status": "MET"
            },
            {
              "startpoint": "s2_p2[6]$_DFF_PN0_/Q",
              "endpoint": "s3_val[36]$_DFFE_PN0P_/D",
              "slack_ns": 0.03,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_/Q",
              "endpoint": "s3_val[24]$_DFFE_PN0P_/D",
              "slack_ns": 0.03,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[22]$_DFFE_PN0P_/D",
              "slack_ns": 0.03,
              "status": "MET"
            },
            {
              "startpoint": "s1_b2[2]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[28]$_DFF_PN0_/D",
              "slack_ns": 0.03,
              "status": "MET"
            },
            {
              "startpoint": "s1_b2[2]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[30]$_DFF_PN0_/D",
              "slack_ns": 0.04,
              "status": "MET"
            },
            {
              "startpoint": "s1_b1[1]$_DFF_PN0_/Q",
              "endpoint": "s2_p1[30]$_DFF_PN0_/D",
              "slack_ns": 0.04,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[10]$_DFFE_PN0P_/D",
              "slack_ns": 0.04,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[21]$_DFFE_PN0P_/D",
              "slack_ns": 0.04,
              "status": "MET"
            },
            {
              "startpoint": "s1_a3[15]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[30]$_DFF_PN0_/D",
              "slack_ns": 0.05,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[7]$_DFFE_PN0P_/D",
              "slack_ns": 0.05,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[13]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[34]$_DFFE_PN0P_/D",
              "slack_ns": 0.05,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[8]$_DFFE_PN0P_/D",
              "slack_ns": 0.06,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[13]$_DFF_PN0_/Q",
              "endpoint": "s3_val[34]$_DFFE_PN0P_/D",
              "slack_ns": 0.06,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_/Q",
              "endpoint": "s3_val[3]$_DFFE_PN0P_/D",
              "slack_ns": 0.06,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[20]$_DFFE_PN0P_/D",
              "slack_ns": 0.06,
              "status": "MET"
            },
            {
              "startpoint": "s1_b2[2]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[24]$_DFF_PN0_/D",
              "slack_ns": 0.07,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[19]$_DFFE_PN0P_/D",
              "slack_ns": 0.07,
              "status": "MET"
            },
            {
              "startpoint": "s2_p2[8]$_DFF_PN0_/Q",
              "endpoint": "s3_val[33]$_DFFE_PN0P_/D",
              "slack_ns": 0.07,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[30]$_DFFE_PN0P_/D",
              "slack_ns": 0.07,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_/Q",
              "endpoint": "s3_val[15]$_DFFE_PN0P_/D",
              "slack_ns": 0.07,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[6]$_DFFE_PN0P_/D",
              "slack_ns": 0.08,
              "status": "MET"
            },
            {
              "startpoint": "s2_p2[8]$_DFF_PN0_/Q",
              "endpoint": "s3_val[32]$_DFFE_PN0P_/D",
              "slack_ns": 0.08,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_/Q",
              "endpoint": "s3_val[26]$_DFFE_PN0P_/D",
              "slack_ns": 0.09,
              "status": "MET"
            },
            {
              "startpoint": "s1_b2[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[31]$_DFF_PN0_/D",
              "slack_ns": 0.1,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[5]$_DFFE_PN0P_/D",
              "slack_ns": 0.1,
              "status": "MET"
            },
            {
              "startpoint": "s2_p3[24]$_DFF_PN0_/Q",
              "endpoint": "s3_val[16]$_DFFE_PN0P_/D",
              "slack_ns": 0.11,
              "status": "MET"
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[26]$_DFF_PN0_/D",
              "slack_ns": 0.12,
              "status": "MET"
            },
            {
              "startpoint": "s1_a0[6]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[27]$_DFF_PN0_/D",
              "slack_ns": 0.12,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_/Q",
              "endpoint": "s3_val[11]$_DFFE_PN0P_/D",
              "slack_ns": 0.12,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[23]$_DFFE_PN0P_/D",
              "slack_ns": 0.12,
              "status": "MET"
            },
            {
              "startpoint": "s2_p2[6]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[36]$_DFFE_PN0P_/D",
              "slack_ns": 0.15,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_/Q",
              "endpoint": "s3_val[25]$_DFFE_PN0P_/D",
              "slack_ns": 0.15,
              "status": "MET"
            },
            {
              "startpoint": "s1_b3[3]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[29]$_DFF_PN0_/D",
              "slack_ns": 0.15,
              "status": "MET"
            },
            {
              "startpoint": "s1_b1[2]$_DFF_PN0_/Q",
              "endpoint": "s2_p1[31]$_DFF_PN0_/D",
              "slack_ns": 0.16,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[0]$_DFFE_PN0P_/D",
              "slack_ns": 0.16,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[2]$_DFFE_PN0P_/D",
              "slack_ns": 0.16,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[13]$_DFFE_PN0P_/D",
              "slack_ns": 0.17,
              "status": "MET"
            },
            {
              "startpoint": "s2_p3[24]$_DFF_PN0_/Q",
              "endpoint": "s3_val[14]$_DFFE_PN0P_/D",
              "slack_ns": 0.17,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[31]$_DFFE_PN0P_/D",
              "slack_ns": 0.17,
              "status": "MET"
            },
            {
              "startpoint": "s1_b1[1]$_DFF_PN0_/Q",
              "endpoint": "s2_p1[28]$_DFF_PN0_/D",
              "slack_ns": 0.18,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[33]$_DFFE_PN0P_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "s2_p3[24]$_DFF_PN0_/Q",
              "endpoint": "s3_val[12]$_DFFE_PN0P_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[28]$_DFFE_PN0P_/D",
              "slack_ns": 0.25,
              "status": "MET"
            },
            {
              "startpoint": "s1_b3[6]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[21]$_DFF_PN0_/D",
              "slack_ns": 0.25,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[9]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[27]$_DFFE_PN0P_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[17]$_DFF_PN0_/Q",
              "endpoint": "s3_val[18]$_DFFE_PN0P_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "s1_b1[2]$_DFF_PN0_/Q",
              "endpoint": "s2_p1[29]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "s1_b1[1]$_DFF_PN0_/Q",
              "endpoint": "s2_p1[26]$_DFF_PN0_/D",
              "slack_ns": 0.29,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[23]$_DFFE_PN0P_/D",
              "slack_ns": 0.29,
              "status": "MET"
            },
            {
              "startpoint": "s1_b2[2]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[26]$_DFF_PN0_/D",
              "slack_ns": 0.3,
              "status": "MET"
            },
            {
              "startpoint": "s1_a3[15]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[28]$_DFF_PN0_/D",
              "slack_ns": 0.31,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[21]$_DFFE_PN0P_/D",
              "slack_ns": 0.32,
              "status": "MET"
            },
            {
              "startpoint": "s3_shift[0]$_DFF_PN0_/Q",
              "endpoint": "sat_flag_out$_DFF_PN0_/D",
              "slack_ns": 0.32,
              "status": "MET"
            },
            {
              "startpoint": "s1_b2[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[29]$_DFF_PN0_/D",
              "slack_ns": 0.32,
              "status": "MET"
            },
            {
              "startpoint": "s3_shift[0]$_DFF_PN0_/Q",
              "endpoint": "result_out[1]$_DFF_PN0_/D",
              "slack_ns": 0.34,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[19]$_DFFE_PN0P_/D",
              "slack_ns": 0.34,
              "status": "MET"
            }
          ],
          "hold_endpoints": [
            {
              "startpoint": "vec_a_in[51]",
              "endpoint": "s1_a3[3]$_DFF_PN0_/D",
              "slack_ns": 0.24,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[35]",
              "endpoint": "s1_a2[3]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_mode[0]$_DFF_PN0_/Q",
              "endpoint": "s2_mode[0]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[28]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[28]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_mode[2]$_DFF_PN0_/Q",
              "endpoint": "s2_mode[2]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[34]",
              "endpoint": "s1_a2[2]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s2_pos_mask[0]$_DFF_PN0_/Q",
              "endpoint": "s3_pos_mask[0]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[0]",
              "endpoint": "s1_a0[0]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s2_pos_mask[2]$_DFF_PN0_/Q",
              "endpoint": "s3_pos_mask[2]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_mode[1]$_DFF_PN0_/Q",
              "endpoint": "s2_mode[1]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[0]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[0]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[11]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[11]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_shift[2]$_DFF_PN0_/Q",
              "endpoint": "s2_shift[2]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[6]",
              "endpoint": "s1_a0[6]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s2_pos_mask[1]$_DFF_PN0_/Q",
              "endpoint": "s3_pos_mask[1]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_shift[0]$_DFF_PN0_/Q",
              "endpoint": "s2_shift[0]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_shift[3]$_DFF_PN0_/Q",
              "endpoint": "s2_shift[3]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[13]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[13]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[30]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[30]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[17]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[17]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[12]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[12]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[5]",
              "endpoint": "s1_a0[5]$_DFF_PN0_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s1_shift[1]$_DFF_PN0_/Q",
              "endpoint": "s2_shift[1]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[10]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[10]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[21]",
              "endpoint": "s1_a1[5]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[19]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[19]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[55]",
              "endpoint": "s1_a3[7]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[25]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[25]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[22]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[22]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s3_pos_mask[3]$_DFF_PN0_/Q",
              "endpoint": "lane_pos_mask[3]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[5]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[5]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[32]",
              "endpoint": "s1_a2[0]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[20]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[20]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[18]",
              "endpoint": "s1_bias[18]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[14]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[14]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[26]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[26]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[14]",
              "endpoint": "s1_bias[14]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[17]",
              "endpoint": "s1_a1[1]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[9]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[9]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[12]",
              "endpoint": "s1_bias[12]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[15]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[15]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[18]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[18]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[16]",
              "endpoint": "s1_a1[0]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[23]",
              "endpoint": "s1_a1[7]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[19]",
              "endpoint": "s1_bias[19]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[56]",
              "endpoint": "s1_a3[8]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[21]",
              "endpoint": "s1_bias[21]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[24]",
              "endpoint": "s1_a1[8]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[26]",
              "endpoint": "s1_bias[26]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[7]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[7]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[4]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[4]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[5]",
              "endpoint": "s1_bias[5]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[6]",
              "endpoint": "s1_bias[6]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "post_shift[0]",
              "endpoint": "s1_shift[0]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[13]",
              "endpoint": "s1_bias[13]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[24]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[24]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[27]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[27]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[15]",
              "endpoint": "s1_bias[15]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[0]",
              "endpoint": "s1_bias[0]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[20]",
              "endpoint": "s1_bias[20]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[50]",
              "endpoint": "s1_a3[2]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[3]",
              "endpoint": "s1_bias[3]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[16]",
              "endpoint": "s1_bias[16]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[36]",
              "endpoint": "s1_a2[4]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[3]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[3]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[17]",
              "endpoint": "s1_bias[17]$_DFF_PN0_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[18]",
              "endpoint": "s1_a1[2]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[31]",
              "endpoint": "s1_bias[31]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[23]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[23]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[19]",
              "endpoint": "s1_a1[3]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[22]",
              "endpoint": "s1_a1[6]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[22]",
              "endpoint": "s1_bias[22]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[25]",
              "endpoint": "s1_bias[25]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[49]",
              "endpoint": "s1_a3[1]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "s1_valid$_DFF_PN0_/Q",
              "endpoint": "s2_valid$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[53]",
              "endpoint": "s1_a3[5]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "s1_bias[29]$_DFF_PN0_/Q",
              "endpoint": "s2_bias[29]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[11]",
              "endpoint": "s1_bias[11]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "valid_in",
              "endpoint": "s1_valid$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[33]",
              "endpoint": "s1_a2[1]$_DFF_PN0_/D",
              "slack_ns": 0.28,
              "status": "MET"
            }
          ],
          "diagnostics": [
            "Setup violation detected (WNS=-0.4422 ns, TNS=-2.3414 ns). Recommend enabling ABC_AREA optimization, lowering CORE_UTILIZATION for buffering headroom, or increasing TNS_END_PERCENT."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/1_synth.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/2_1_floorplan.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/2_2_floorplan_macro.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/2_3_floorplan_tapcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/2_4_floorplan_pdn.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/3_1_place_gp_skip_io.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/3_2_place_iop.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/3_3_place_gp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/3_4_place_resized.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/3_5_place_dp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/4_1_cts.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/5_1_grt.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/5_2_route.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/5_3_fillcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/6_1_fill.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/6_report.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter00_baseline/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter00_baseline/sta_reports/sta_summary.rpt",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter00_baseline/sta_reports/power.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter00_baseline/6_finish.rpt"
          ],
          "antenna": {
            "initial_antenna_violations": 8,
            "final_antenna_violations": 0,
            "antenna_jumpers_inserted": 5,
            "antenna_diodes_inserted": 4
          }
        },
        "score": -150.8842,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter00_baseline/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter00_baseline/6_final.odb",
        "strategy": "baseline"
      },
      {
        "run_id": "iter01_doe_seed",
        "status": "ok",
        "elapsed_s": 283.73,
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
            "clock_skew_setup_ns": 0.310729,
            "clock_skew_hold_ns": 0.13566,
            "setup_violation_count": 15,
            "hold_violation_count": 0,
            "wns_setup_ns": -0.6707510292600397,
            "tns_setup_ns": -2.9483811782108957,
            "wns_hold_ns": 0.21743019111712752,
            "tns_hold_ns": 0.0,
            "drv_violator_lines": 0,
            "effective_period_ns": 7.1708,
            "achieved_fmax_mhz": 139.46
          },
          "power": {
            "internal_power_w": 0.01285615,
            "switching_power_w": 0.0101613,
            "leakage_power_w": 4.576152e-08,
            "total_power_w": 0.0230175,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": 101173.28,
            "utilization_pct": 45.38,
            "die_area_um2": 236443.93,
            "core_area_um2": 222951.33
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
            "cell_count": 8939,
            "flip_flop_count": 727,
            "total_inst_count": 32118
          },
          "critical_paths_setup": [
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[6]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2642,
              "status": "MET",
              "arrival_ns": 2.8724,
              "required_ns": 7.1367,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.269,
              "status": "MET",
              "arrival_ns": 2.8746,
              "required_ns": 7.1436,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2711,
              "status": "MET",
              "arrival_ns": 2.8738,
              "required_ns": 7.1449,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[7]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2715,
              "status": "MET",
              "arrival_ns": 2.8725,
              "required_ns": 7.144,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2717,
              "status": "MET",
              "arrival_ns": 2.8732,
              "required_ns": 7.1449,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2717,
              "status": "MET",
              "arrival_ns": 2.8723,
              "required_ns": 7.144,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[27]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2736,
              "status": "MET",
              "arrival_ns": 2.8793,
              "required_ns": 7.1529,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[23]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2738,
              "status": "MET",
              "arrival_ns": 2.8792,
              "required_ns": 7.153,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[28]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2738,
              "status": "MET",
              "arrival_ns": 2.8792,
              "required_ns": 7.153,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[30]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2739,
              "status": "MET",
              "arrival_ns": 2.8792,
              "required_ns": 7.1531,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[25]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.274,
              "status": "MET",
              "arrival_ns": 2.8789,
              "required_ns": 7.1529,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[29]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.274,
              "status": "MET",
              "arrival_ns": 2.8791,
              "required_ns": 7.1531,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[31]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2743,
              "status": "MET",
              "arrival_ns": 2.8786,
              "required_ns": 7.1529,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[21]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2744,
              "status": "MET",
              "arrival_ns": 2.8784,
              "required_ns": 7.1528,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[26]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2748,
              "status": "MET",
              "arrival_ns": 2.8782,
              "required_ns": 7.153,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[17]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2764,
              "status": "MET",
              "arrival_ns": 2.8775,
              "required_ns": 7.1539,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[20]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2772,
              "status": "MET",
              "arrival_ns": 2.8768,
              "required_ns": 7.154,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[16]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2776,
              "status": "MET",
              "arrival_ns": 2.8764,
              "required_ns": 7.1541,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[18]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2783,
              "status": "MET",
              "arrival_ns": 2.8758,
              "required_ns": 7.1541,
              "logic_stages": 16
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[22]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2858,
              "status": "MET",
              "arrival_ns": 2.8785,
              "required_ns": 7.1643,
              "logic_stages": 16
            }
          ],
          "critical_paths_hold": [
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[8]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2174,
              "status": "MET",
              "arrival_ns": 1.5649,
              "required_ns": 1.3475,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[7]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2188,
              "status": "MET",
              "arrival_ns": 1.5662,
              "required_ns": 1.3474,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[6]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2193,
              "status": "MET",
              "arrival_ns": 1.5669,
              "required_ns": 1.3476,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[5]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2203,
              "status": "MET",
              "arrival_ns": 1.5679,
              "required_ns": 1.3476,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][11]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6809,
              "status": "MET",
              "arrival_ns": 1.9176,
              "required_ns": 1.2366,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[9]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.685,
              "status": "MET",
              "arrival_ns": 1.92,
              "required_ns": 1.235,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6951,
              "status": "MET",
              "arrival_ns": 1.9308,
              "required_ns": 1.2358,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6979,
              "status": "MET",
              "arrival_ns": 1.934,
              "required_ns": 1.2361,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7026,
              "status": "MET",
              "arrival_ns": 1.9397,
              "required_ns": 1.237,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7051,
              "status": "MET",
              "arrival_ns": 1.9422,
              "required_ns": 1.2371,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7103,
              "status": "MET",
              "arrival_ns": 1.9483,
              "required_ns": 1.238,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a3[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.711,
              "status": "MET",
              "arrival_ns": 1.9423,
              "required_ns": 1.2314,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a3[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.711,
              "status": "MET",
              "arrival_ns": 1.9424,
              "required_ns": 1.2314,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a3[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7134,
              "status": "MET",
              "arrival_ns": 1.9449,
              "required_ns": 1.2316,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7156,
              "status": "MET",
              "arrival_ns": 1.9499,
              "required_ns": 1.2343,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a3[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7159,
              "status": "MET",
              "arrival_ns": 1.9478,
              "required_ns": 1.2319,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "lane_pos_mask[0]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7212,
              "status": "MET",
              "arrival_ns": 1.9627,
              "required_ns": 1.2415,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a3[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7218,
              "status": "MET",
              "arrival_ns": 1.9542,
              "required_ns": 1.2325,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a3[8]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7238,
              "status": "MET",
              "arrival_ns": 1.9563,
              "required_ns": 1.2325,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b3[8]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7252,
              "status": "MET",
              "arrival_ns": 1.9755,
              "required_ns": 1.2504,
              "logic_stages": 12
            }
          ],
          "setup_endpoints": [],
          "hold_endpoints": [],
          "diagnostics": [
            "Setup violation detected (WNS=-0.6708 ns, TNS=-2.9484 ns). Recommend enabling ABC_AREA optimization, lowering CORE_UTILIZATION for buffering headroom, or increasing TNS_END_PERCENT."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/1_synth.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/2_1_floorplan.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/2_2_floorplan_macro.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/2_3_floorplan_tapcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/2_4_floorplan_pdn.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/3_1_place_gp_skip_io.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/3_2_place_iop.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/3_3_place_gp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/3_4_place_resized.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/3_5_place_dp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/4_1_cts.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/5_1_grt.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/5_2_route.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/5_3_fillcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/6_1_fill.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/6_report.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter01_doe_seed/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter01_doe_seed/sta_reports/sta_summary.rpt",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter01_doe_seed/sta_reports/power.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter01_doe_seed/6_finish.rpt"
          ]
        },
        "score": -230.0715,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter01_doe_seed/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter01_doe_seed/6_final.odb",
        "strategy": "doe_seed"
      },
      {
        "run_id": "iter02_doe_seed",
        "status": "ok",
        "elapsed_s": 313.07,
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
            "clock_skew_setup_ns": 0.308451,
            "clock_skew_hold_ns": 0.150853,
            "setup_violation_count": 13,
            "hold_violation_count": 0,
            "wns_setup_ns": -0.6280518505253408,
            "tns_setup_ns": -2.0165705232003868,
            "wns_hold_ns": 0.2501592892529631,
            "tns_hold_ns": 0.0,
            "drv_violator_lines": 0,
            "effective_period_ns": 7.1281,
            "achieved_fmax_mhz": 140.29
          },
          "power": {
            "internal_power_w": 0.01279132,
            "switching_power_w": 0.009752248,
            "leakage_power_w": 4.545024e-08,
            "total_power_w": 0.02254361,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": 101145.76,
            "utilization_pct": 52.47,
            "die_area_um2": 204968.98,
            "core_area_um2": 192781.14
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
            "cell_count": 8864,
            "flip_flop_count": 727,
            "total_inst_count": 27828
          },
          "critical_paths_setup": [
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1177,
              "status": "MET",
              "arrival_ns": 2.8568,
              "required_ns": 6.9746,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1182,
              "status": "MET",
              "arrival_ns": 2.8567,
              "required_ns": 6.975,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[5]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1394,
              "status": "MET",
              "arrival_ns": 2.8596,
              "required_ns": 6.9991,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[6]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1395,
              "status": "MET",
              "arrival_ns": 2.8596,
              "required_ns": 6.9991,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1415,
              "status": "MET",
              "arrival_ns": 2.856,
              "required_ns": 6.9975,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[3]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1439,
              "status": "MET",
              "arrival_ns": 2.8596,
              "required_ns": 7.0035,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[2]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1439,
              "status": "MET",
              "arrival_ns": 2.8597,
              "required_ns": 7.0036,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[4]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1446,
              "status": "MET",
              "arrival_ns": 2.8591,
              "required_ns": 7.0037,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.148,
              "status": "MET",
              "arrival_ns": 2.8452,
              "required_ns": 6.9932,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1481,
              "status": "MET",
              "arrival_ns": 2.845,
              "required_ns": 6.9931,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1567,
              "status": "MET",
              "arrival_ns": 2.8359,
              "required_ns": 6.9926,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[8]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1581,
              "status": "MET",
              "arrival_ns": 2.8345,
              "required_ns": 6.9927,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[9]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1597,
              "status": "MET",
              "arrival_ns": 2.833,
              "required_ns": 6.9928,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[7]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1602,
              "status": "MET",
              "arrival_ns": 2.8326,
              "required_ns": 6.9929,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a2[6]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1645,
              "status": "MET",
              "arrival_ns": 2.8331,
              "required_ns": 6.9976,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[0][21]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1722,
              "status": "MET",
              "arrival_ns": 2.8597,
              "required_ns": 7.0319,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[0][23]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.173,
              "status": "MET",
              "arrival_ns": 2.8601,
              "required_ns": 7.0331,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][23]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1732,
              "status": "MET",
              "arrival_ns": 2.8603,
              "required_ns": 7.0334,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][23]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1732,
              "status": "MET",
              "arrival_ns": 2.8602,
              "required_ns": 7.0334,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][21]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.1732,
              "status": "MET",
              "arrival_ns": 2.86,
              "required_ns": 7.0332,
              "logic_stages": 14
            }
          ],
          "critical_paths_hold": [
            {
              "startpoint": "rst_n",
              "endpoint": "acc_reg[23]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2762,
              "status": "MET",
              "arrival_ns": 1.594,
              "required_ns": 1.3178,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "acc_reg[25]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2768,
              "status": "MET",
              "arrival_ns": 1.5945,
              "required_ns": 1.3177,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "acc_reg[24]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2769,
              "status": "MET",
              "arrival_ns": 1.5946,
              "required_ns": 1.3177,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "acc_reg[22]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.288,
              "status": "MET",
              "arrival_ns": 1.5938,
              "required_ns": 1.3058,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7421,
              "status": "MET",
              "arrival_ns": 1.9139,
              "required_ns": 1.1718,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7423,
              "status": "MET",
              "arrival_ns": 1.9138,
              "required_ns": 1.1716,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7424,
              "status": "MET",
              "arrival_ns": 1.9139,
              "required_ns": 1.1715,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7426,
              "status": "MET",
              "arrival_ns": 1.914,
              "required_ns": 1.1714,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[9]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7426,
              "status": "MET",
              "arrival_ns": 1.914,
              "required_ns": 1.1713,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.743,
              "status": "MET",
              "arrival_ns": 1.9148,
              "required_ns": 1.1719,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7433,
              "status": "MET",
              "arrival_ns": 1.9151,
              "required_ns": 1.1718,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[1][8]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7589,
              "status": "MET",
              "arrival_ns": 1.9745,
              "required_ns": 1.2156,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][8]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7592,
              "status": "MET",
              "arrival_ns": 1.9748,
              "required_ns": 1.2156,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[0][2]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7603,
              "status": "MET",
              "arrival_ns": 1.9777,
              "required_ns": 1.2174,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "lane_pos_mask[3]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.761,
              "status": "MET",
              "arrival_ns": 1.9779,
              "required_ns": 1.2169,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][4]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.761,
              "status": "MET",
              "arrival_ns": 1.9777,
              "required_ns": 1.2166,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][5]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7614,
              "status": "MET",
              "arrival_ns": 1.9772,
              "required_ns": 1.2158,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[3][4]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7615,
              "status": "MET",
              "arrival_ns": 1.9778,
              "required_ns": 1.2163,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[2][5]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7615,
              "status": "MET",
              "arrival_ns": 1.977,
              "required_ns": 1.2155,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[0][5]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7615,
              "status": "MET",
              "arrival_ns": 1.9762,
              "required_ns": 1.2146,
              "logic_stages": 12
            }
          ],
          "setup_endpoints": [],
          "hold_endpoints": [],
          "diagnostics": [
            "Setup violation detected (WNS=-0.6281 ns, TNS=-2.0166 ns). Recommend enabling ABC_AREA optimization, lowering CORE_UTILIZATION for buffering headroom, or increasing TNS_END_PERCENT."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/1_synth.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/2_1_floorplan.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/2_2_floorplan_macro.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/2_3_floorplan_tapcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/2_4_floorplan_pdn.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/3_1_place_gp_skip_io.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/3_2_place_iop.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/3_3_place_gp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/3_4_place_resized.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/3_5_place_dp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/4_1_cts.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/5_1_grt.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/5_2_route.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/5_3_fillcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/6_1_fill.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/6_report.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter02_doe_seed/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter02_doe_seed/sta_reports/sta_summary.rpt",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter02_doe_seed/sta_reports/power.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter02_doe_seed/6_finish.rpt"
          ]
        },
        "score": -211.7915,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter02_doe_seed/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter02_doe_seed/6_final.odb",
        "strategy": "doe_seed"
      },
      {
        "run_id": "iter03_doe_seed",
        "status": "ok",
        "elapsed_s": 321.07,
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
            "clock_skew_setup_ns": 0.313799,
            "clock_skew_hold_ns": 0.141458,
            "setup_violation_count": 0,
            "hold_violation_count": 0,
            "wns_setup_ns": 0.06216538570980834,
            "tns_setup_ns": 0.0,
            "wns_hold_ns": 0.17597224175906406,
            "tns_hold_ns": 0.0,
            "drv_violator_lines": 0,
            "effective_period_ns": 6.4378,
            "achieved_fmax_mhz": 155.33
          },
          "power": {
            "internal_power_w": 0.0117769,
            "switching_power_w": 0.01040477,
            "leakage_power_w": 5.492816e-08,
            "total_power_w": 0.02218173,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": 98328.05,
            "utilization_pct": 39.51,
            "die_area_um2": 262707.5,
            "core_area_um2": 248889.96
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
            "cell_count": 11645,
            "flip_flop_count": 727,
            "total_inst_count": 40127
          },
          "critical_paths_setup": [
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3814,
              "status": "MET",
              "arrival_ns": 2.6538,
              "required_ns": 7.0352,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[8]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4044,
              "status": "MET",
              "arrival_ns": 2.6622,
              "required_ns": 7.0665,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4049,
              "status": "MET",
              "arrival_ns": 2.6621,
              "required_ns": 7.0669,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4058,
              "status": "MET",
              "arrival_ns": 2.662,
              "required_ns": 7.0678,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.406,
              "status": "MET",
              "arrival_ns": 2.6618,
              "required_ns": 7.0678,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4063,
              "status": "MET",
              "arrival_ns": 2.6616,
              "required_ns": 7.0679,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[9]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4063,
              "status": "MET",
              "arrival_ns": 2.6616,
              "required_ns": 7.0679,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4098,
              "status": "MET",
              "arrival_ns": 2.661,
              "required_ns": 7.0708,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4105,
              "status": "MET",
              "arrival_ns": 2.6603,
              "required_ns": 7.0708,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[19]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4106,
              "status": "MET",
              "arrival_ns": 2.6593,
              "required_ns": 7.0699,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[16]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4111,
              "status": "MET",
              "arrival_ns": 2.6594,
              "required_ns": 7.0704,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[17]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4116,
              "status": "MET",
              "arrival_ns": 2.6586,
              "required_ns": 7.0701,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[23]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4122,
              "status": "MET",
              "arrival_ns": 2.658,
              "required_ns": 7.0701,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[21]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4133,
              "status": "MET",
              "arrival_ns": 2.6569,
              "required_ns": 7.0702,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[18]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4143,
              "status": "MET",
              "arrival_ns": 2.6594,
              "required_ns": 7.0737,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p2[30]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4152,
              "status": "MET",
              "arrival_ns": 2.6417,
              "required_ns": 7.0569,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p2[27]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4152,
              "status": "MET",
              "arrival_ns": 2.6414,
              "required_ns": 7.0566,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p2[29]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4152,
              "status": "MET",
              "arrival_ns": 2.6417,
              "required_ns": 7.0569,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p2[28]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4152,
              "status": "MET",
              "arrival_ns": 2.6416,
              "required_ns": 7.0568,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[22]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.4153,
              "status": "MET",
              "arrival_ns": 2.6551,
              "required_ns": 7.0704,
              "logic_stages": 14
            }
          ],
          "critical_paths_hold": [
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.176,
              "status": "MET",
              "arrival_ns": 1.6119,
              "required_ns": 1.4359,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.178,
              "status": "MET",
              "arrival_ns": 1.614,
              "required_ns": 1.4359,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.1833,
              "status": "MET",
              "arrival_ns": 1.6192,
              "required_ns": 1.4359,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2088,
              "status": "MET",
              "arrival_ns": 1.6367,
              "required_ns": 1.4279,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2097,
              "status": "MET",
              "arrival_ns": 1.6376,
              "required_ns": 1.4279,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2111,
              "status": "MET",
              "arrival_ns": 1.6387,
              "required_ns": 1.4276,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[18]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.213,
              "status": "MET",
              "arrival_ns": 1.6397,
              "required_ns": 1.4266,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b0[3]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2245,
              "status": "MET",
              "arrival_ns": 1.6255,
              "required_ns": 1.401,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b0[2]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2256,
              "status": "MET",
              "arrival_ns": 1.6275,
              "required_ns": 1.4018,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[20]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2261,
              "status": "MET",
              "arrival_ns": 1.6407,
              "required_ns": 1.4145,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2271,
              "status": "MET",
              "arrival_ns": 1.6413,
              "required_ns": 1.4142,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2271,
              "status": "MET",
              "arrival_ns": 1.6411,
              "required_ns": 1.4141,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[15]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2271,
              "status": "MET",
              "arrival_ns": 1.6414,
              "required_ns": 1.4143,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b0[1]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.229,
              "status": "MET",
              "arrival_ns": 1.6315,
              "required_ns": 1.4025,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6736,
              "status": "MET",
              "arrival_ns": 1.9449,
              "required_ns": 1.2713,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b3[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6757,
              "status": "MET",
              "arrival_ns": 1.9639,
              "required_ns": 1.2882,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "acc_reg[3]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6766,
              "status": "MET",
              "arrival_ns": 1.9642,
              "required_ns": 1.2876,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "weight_bank[0][48]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6766,
              "status": "MET",
              "arrival_ns": 1.9848,
              "required_ns": 1.3082,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s3_val[2]$_DFFE_PN0P_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6767,
              "status": "MET",
              "arrival_ns": 1.9642,
              "required_ns": 1.2875,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a3[5]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.6769,
              "status": "MET",
              "arrival_ns": 1.9661,
              "required_ns": 1.2891,
              "logic_stages": 12
            }
          ],
          "setup_endpoints": [],
          "hold_endpoints": [],
          "diagnostics": [
            "Timing and detailed routing checks are clean at the evaluated corner (0 DRC violations)."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/1_synth.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/2_1_floorplan.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/2_2_floorplan_macro.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/2_3_floorplan_tapcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/2_4_floorplan_pdn.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/3_1_place_gp_skip_io.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/3_2_place_iop.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/3_3_place_gp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/3_4_place_resized.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/3_5_place_dp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/4_1_cts.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/5_1_grt.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/5_2_route.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/5_3_fillcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/6_1_fill.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/6_report.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter03_doe_seed/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter03_doe_seed/sta_reports/sta_summary.rpt",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter03_doe_seed/sta_reports/power.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter03_doe_seed/6_finish.rpt"
          ]
        },
        "score": 6.2433,
        "gds_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter03_doe_seed/6_final.gds",
        "odb_path": "/__w/pd-project/pd-project/out/stage2_simd_mac/iter03_doe_seed/6_final.odb",
        "strategy": "doe_seed"
      },
      {
        "run_id": "iter04_gaussian",
        "status": "ok",
        "elapsed_s": 316.98,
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
            "clock_skew_setup_ns": 0.289233,
            "clock_skew_hold_ns": 0.138285,
            "setup_violation_count": 0,
            "hold_violation_count": 0,
            "wns_setup_ns": 0.0729660796880362,
            "tns_setup_ns": 0.0,
            "wns_hold_ns": 0.19986851628347502,
            "tns_hold_ns": 0.0,
            "drv_violator_lines": 0,
            "effective_period_ns": 6.427,
            "achieved_fmax_mhz": 155.59
          },
          "power": {
            "internal_power_w": 0.01168394,
            "switching_power_w": 0.01032129,
            "leakage_power_w": 5.504655e-08,
            "total_power_w": 0.02200529,
            "power_source": "OpenSTA estimated (default activity, pre-silicon)"
          },
          "area": {
            "design_area_um2": 98309.29,
            "utilization_pct": 38.51,
            "die_area_um2": 270254.42,
            "core_area_um2": 255313.62
          },
          "congestion": {
            "total_overflow": 0,
            "global_wirelength_um": 498890.0,
            "max_layer_usage_pct": 33.97,
            "layers": [
              {
                "layer": "li1",
                "dir": "V",
                "resource": 0,
                "demand": 0,
                "usage_pct": 0.0,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met1",
                "dir": "H",
                "resource": 72204,
                "demand": 23460,
                "usage_pct": 32.49,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met2",
                "dir": "V",
                "resource": 70998,
                "demand": 24117,
                "usage_pct": 33.97,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met3",
                "dir": "H",
                "resource": 47907,
                "demand": 3554,
                "usage_pct": 7.42,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met4",
                "dir": "V",
                "resource": 30910,
                "demand": 2220,
                "usage_pct": 7.18,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              },
              {
                "layer": "met5",
                "dir": "H",
                "resource": 5535,
                "demand": 70,
                "usage_pct": 1.26,
                "overflow_h": 0,
                "overflow_v": 0,
                "overflow_total": 0
              }
            ]
          },
          "routing": {
            "drt_violations": 0,
            "detailed_wirelength_um": 333474.0,
            "total_vias": 73675
          },
          "synthesis": {
            "cell_count": 11675,
            "flip_flop_count": 727,
            "total_inst_count": 40946
          },
          "critical_paths_setup": [
            {
              "startpoint": "s2_p0[31]$_DFF_PN0_",
              "endpoint": "s3_val[0]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.073,
              "status": "MET",
              "arrival_ns": 6.8498,
              "required_ns": 6.9227,
              "logic_stages": 74
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[38]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1251,
              "status": "MET",
              "arrival_ns": 6.759,
              "required_ns": 6.8841,
              "logic_stages": 70
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[30]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1367,
              "status": "MET",
              "arrival_ns": 6.7641,
              "required_ns": 6.9007,
              "logic_stages": 74
            },
            {
              "startpoint": "s2_p1[1]$_DFF_PN0_",
              "endpoint": "s3_val[33]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1437,
              "status": "MET",
              "arrival_ns": 6.7482,
              "required_ns": 6.8919,
              "logic_stages": 84
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_",
              "endpoint": "s2_pos_mask[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1537,
              "status": "MET",
              "arrival_ns": 6.7509,
              "required_ns": 6.9047,
              "logic_stages": 66
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[31]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1564,
              "status": "MET",
              "arrival_ns": 6.7645,
              "required_ns": 6.9209,
              "logic_stages": 76
            },
            {
              "startpoint": "s2_p1[0]$_DFF_PN0_",
              "endpoint": "s3_val[34]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1577,
              "status": "MET",
              "arrival_ns": 6.7506,
              "required_ns": 6.9082,
              "logic_stages": 68
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[36]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1608,
              "status": "MET",
              "arrival_ns": 6.7169,
              "required_ns": 6.8777,
              "logic_stages": 70
            },
            {
              "startpoint": "s1_a1[8]$_DFF_PN0_",
              "endpoint": "s2_pos_mask[1]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1613,
              "status": "MET",
              "arrival_ns": 6.7578,
              "required_ns": 6.9191,
              "logic_stages": 68
            },
            {
              "startpoint": "s1_a2[8]$_DFF_PN0_",
              "endpoint": "s2_pos_mask[2]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1713,
              "status": "MET",
              "arrival_ns": 6.7417,
              "required_ns": 6.913,
              "logic_stages": 64
            },
            {
              "startpoint": "s2_p0[25]$_DFF_PN0_",
              "endpoint": "s3_val[37]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1852,
              "status": "MET",
              "arrival_ns": 6.7522,
              "required_ns": 6.9374,
              "logic_stages": 62
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[22]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1871,
              "status": "MET",
              "arrival_ns": 6.7342,
              "required_ns": 6.9212,
              "logic_stages": 74
            },
            {
              "startpoint": "s2_p1[1]$_DFF_PN0_",
              "endpoint": "s3_val[35]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1893,
              "status": "MET",
              "arrival_ns": 6.6916,
              "required_ns": 6.8809,
              "logic_stages": 88
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[11]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1916,
              "status": "MET",
              "arrival_ns": 6.7054,
              "required_ns": 6.8969,
              "logic_stages": 74
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[9]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1939,
              "status": "MET",
              "arrival_ns": 6.7165,
              "required_ns": 6.9104,
              "logic_stages": 74
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "acc_reg[38]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1943,
              "status": "MET",
              "arrival_ns": 6.7533,
              "required_ns": 6.9476,
              "logic_stages": 68
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[18]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.1945,
              "status": "MET",
              "arrival_ns": 6.7256,
              "required_ns": 6.9201,
              "logic_stages": 76
            },
            {
              "startpoint": "s2_p0[31]$_DFF_PN0_",
              "endpoint": "s3_val[10]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.2047,
              "status": "MET",
              "arrival_ns": 6.7641,
              "required_ns": 6.9687,
              "logic_stages": 70
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_",
              "endpoint": "s3_val[7]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.2048,
              "status": "MET",
              "arrival_ns": 6.7064,
              "required_ns": 6.9111,
              "logic_stages": 74
            },
            {
              "startpoint": "s2_p0[31]$_DFF_PN0_",
              "endpoint": "s3_val[14]$_DFFE_PN0P_",
              "path_group": "clk",
              "path_type": "max",
              "slack_ns": 0.2097,
              "status": "MET",
              "arrival_ns": 6.7497,
              "required_ns": 6.9594,
              "logic_stages": 70
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2373,
              "status": "MET",
              "arrival_ns": 2.753,
              "required_ns": 6.9903,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2373,
              "status": "MET",
              "arrival_ns": 2.7529,
              "required_ns": 6.9902,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2373,
              "status": "MET",
              "arrival_ns": 2.7531,
              "required_ns": 6.9904,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[4]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2598,
              "status": "MET",
              "arrival_ns": 2.7638,
              "required_ns": 7.0236,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[8]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2645,
              "status": "MET",
              "arrival_ns": 2.762,
              "required_ns": 7.0265,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[13]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2811,
              "status": "MET",
              "arrival_ns": 2.7609,
              "required_ns": 7.0421,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2814,
              "status": "MET",
              "arrival_ns": 2.7606,
              "required_ns": 7.042,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[12]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2821,
              "status": "MET",
              "arrival_ns": 2.76,
              "required_ns": 7.0421,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2843,
              "status": "MET",
              "arrival_ns": 2.7574,
              "required_ns": 7.0416,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a1[5]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.2847,
              "status": "MET",
              "arrival_ns": 2.7638,
              "required_ns": 7.0485,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p2[29]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3031,
              "status": "MET",
              "arrival_ns": 2.7491,
              "required_ns": 7.0523,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p2[30]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3037,
              "status": "MET",
              "arrival_ns": 2.7486,
              "required_ns": 7.0523,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a3[6]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3073,
              "status": "MET",
              "arrival_ns": 2.7707,
              "required_ns": 7.078,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[2]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.315,
              "status": "MET",
              "arrival_ns": 2.7527,
              "required_ns": 7.0677,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[1]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3168,
              "status": "MET",
              "arrival_ns": 2.7525,
              "required_ns": 7.0693,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b1[3]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3171,
              "status": "MET",
              "arrival_ns": 2.7522,
              "required_ns": 7.0693,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[7]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3172,
              "status": "MET",
              "arrival_ns": 2.7488,
              "required_ns": 7.0661,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3173,
              "status": "MET",
              "arrival_ns": 2.7487,
              "required_ns": 7.066,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3173,
              "status": "MET",
              "arrival_ns": 2.7486,
              "required_ns": 7.0659,
              "logic_stages": 14
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[11]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "max",
              "slack_ns": 4.3174,
              "status": "MET",
              "arrival_ns": 2.7482,
              "required_ns": 7.0655,
              "logic_stages": 14
            }
          ],
          "critical_paths_hold": [
            {
              "startpoint": "vec_a_in[27]",
              "endpoint": "s1_a1[11]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.1999,
              "status": "MET",
              "arrival_ns": 1.0513,
              "required_ns": 0.8515,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[28]",
              "endpoint": "s1_a1[12]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2002,
              "status": "MET",
              "arrival_ns": 1.0517,
              "required_ns": 0.8514,
              "logic_stages": 10
            },
            {
              "startpoint": "bias_in[31]",
              "endpoint": "s1_bias[31]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2025,
              "status": "MET",
              "arrival_ns": 1.0513,
              "required_ns": 0.8488,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[29]",
              "endpoint": "s1_a1[13]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2036,
              "status": "MET",
              "arrival_ns": 1.0542,
              "required_ns": 0.8506,
              "logic_stages": 10
            },
            {
              "startpoint": "mode_in[0]",
              "endpoint": "s1_mode[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2039,
              "status": "MET",
              "arrival_ns": 1.0522,
              "required_ns": 0.8484,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[30]",
              "endpoint": "s1_a1[14]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2046,
              "status": "MET",
              "arrival_ns": 1.0547,
              "required_ns": 0.8501,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[26]",
              "endpoint": "s1_a1[10]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2063,
              "status": "MET",
              "arrival_ns": 1.0537,
              "required_ns": 0.8474,
              "logic_stages": 10
            },
            {
              "startpoint": "post_shift[2]",
              "endpoint": "s1_shift[2]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2064,
              "status": "MET",
              "arrival_ns": 1.0529,
              "required_ns": 0.8465,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[32]",
              "endpoint": "s1_a2[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2083,
              "status": "MET",
              "arrival_ns": 1.0524,
              "required_ns": 0.8441,
              "logic_stages": 10
            },
            {
              "startpoint": "post_shift[3]",
              "endpoint": "s1_shift[3]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2084,
              "status": "MET",
              "arrival_ns": 1.0534,
              "required_ns": 0.845,
              "logic_stages": 10
            },
            {
              "startpoint": "mode_in[1]",
              "endpoint": "s1_mode[1]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2086,
              "status": "MET",
              "arrival_ns": 1.0576,
              "required_ns": 0.8491,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[38]",
              "endpoint": "s1_a2[6]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2093,
              "status": "MET",
              "arrival_ns": 1.0493,
              "required_ns": 0.8399,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[33]",
              "endpoint": "s1_a2[1]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2097,
              "status": "MET",
              "arrival_ns": 1.0543,
              "required_ns": 0.8446,
              "logic_stages": 10
            },
            {
              "startpoint": "bias_in[21]",
              "endpoint": "s1_bias[21]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2099,
              "status": "MET",
              "arrival_ns": 1.0514,
              "required_ns": 0.8416,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[35]",
              "endpoint": "s1_a2[3]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2104,
              "status": "MET",
              "arrival_ns": 1.054,
              "required_ns": 0.8436,
              "logic_stages": 10
            },
            {
              "startpoint": "bias_in[26]",
              "endpoint": "s1_bias[26]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2104,
              "status": "MET",
              "arrival_ns": 1.0516,
              "required_ns": 0.8412,
              "logic_stages": 10
            },
            {
              "startpoint": "bias_in[23]",
              "endpoint": "s1_bias[23]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2104,
              "status": "MET",
              "arrival_ns": 1.0523,
              "required_ns": 0.8418,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[14]",
              "endpoint": "s1_a0[14]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2105,
              "status": "MET",
              "arrival_ns": 1.0516,
              "required_ns": 0.8411,
              "logic_stages": 10
            },
            {
              "startpoint": "vec_a_in[36]",
              "endpoint": "s1_a2[4]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2105,
              "status": "MET",
              "arrival_ns": 1.0499,
              "required_ns": 0.8394,
              "logic_stages": 10
            },
            {
              "startpoint": "post_shift[0]",
              "endpoint": "s1_shift[0]$_DFF_PN0_",
              "path_group": "clk",
              "path_type": "min",
              "slack_ns": 0.2105,
              "status": "MET",
              "arrival_ns": 1.0563,
              "required_ns": 0.8458,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[3]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2564,
              "status": "MET",
              "arrival_ns": 1.6929,
              "required_ns": 1.4364,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[6]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2694,
              "status": "MET",
              "arrival_ns": 1.6917,
              "required_ns": 1.4223,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[2]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2696,
              "status": "MET",
              "arrival_ns": 1.6924,
              "required_ns": 1.4228,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[0]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2696,
              "status": "MET",
              "arrival_ns": 1.6923,
              "required_ns": 1.4227,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[4]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.2706,
              "status": "MET",
              "arrival_ns": 1.6935,
              "required_ns": 1.4229,
              "logic_stages": 10
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[10]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7693,
              "status": "MET",
              "arrival_ns": 1.9895,
              "required_ns": 1.2203,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[8]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7698,
              "status": "MET",
              "arrival_ns": 1.9897,
              "required_ns": 1.2198,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[9]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7705,
              "status": "MET",
              "arrival_ns": 1.9894,
              "required_ns": 1.2189,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[7]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7706,
              "status": "MET",
              "arrival_ns": 1.992,
              "required_ns": 1.2214,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[5]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7712,
              "status": "MET",
              "arrival_ns": 1.9926,
              "required_ns": 1.2214,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_a0[6]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7712,
              "status": "MET",
              "arrival_ns": 1.9926,
              "required_ns": 1.2214,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b3[9]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7725,
              "status": "MET",
              "arrival_ns": 2.0462,
              "required_ns": 1.2737,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s1_b3[14]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7753,
              "status": "MET",
              "arrival_ns": 2.0486,
              "required_ns": 1.2733,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p0[1]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7757,
              "status": "MET",
              "arrival_ns": 2.0384,
              "required_ns": 1.2627,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "lane_pos_mask[3]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7758,
              "status": "MET",
              "arrival_ns": 2.0391,
              "required_ns": 1.2633,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[4]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7759,
              "status": "MET",
              "arrival_ns": 2.0403,
              "required_ns": 1.2645,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[5]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.776,
              "status": "MET",
              "arrival_ns": 2.0407,
              "required_ns": 1.2647,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[6]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.776,
              "status": "MET",
              "arrival_ns": 2.0406,
              "required_ns": 1.2646,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[0]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7766,
              "status": "MET",
              "arrival_ns": 2.0396,
              "required_ns": 1.263,
              "logic_stages": 12
            },
            {
              "startpoint": "rst_n",
              "endpoint": "s2_p1[1]$_DFF_PN0_",
              "path_group": "asynchronous",
              "path_type": "min",
              "slack_ns": 0.7767,
              "status": "MET",
              "arrival_ns": 2.0397,
              "required_ns": 1.263,
              "logic_stages": 12
            }
          ],
          "setup_endpoints": [
            {
              "startpoint": "s2_p0[31]$_DFF_PN0_/Q",
              "endpoint": "s3_val[0]$_DFFE_PN0P_/D",
              "slack_ns": 0.07,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[38]$_DFFE_PN0P_/D",
              "slack_ns": 0.13,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[30]$_DFFE_PN0P_/D",
              "slack_ns": 0.14,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[33]$_DFFE_PN0P_/D",
              "slack_ns": 0.14,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_/Q",
              "endpoint": "s2_pos_mask[0]$_DFF_PN0_/D",
              "slack_ns": 0.15,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[31]$_DFFE_PN0P_/D",
              "slack_ns": 0.16,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[0]$_DFF_PN0_/Q",
              "endpoint": "s3_val[34]$_DFFE_PN0P_/D",
              "slack_ns": 0.16,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[36]$_DFFE_PN0P_/D",
              "slack_ns": 0.16,
              "status": "MET"
            },
            {
              "startpoint": "s1_a1[8]$_DFF_PN0_/Q",
              "endpoint": "s2_pos_mask[1]$_DFF_PN0_/D",
              "slack_ns": 0.16,
              "status": "MET"
            },
            {
              "startpoint": "s1_a2[8]$_DFF_PN0_/Q",
              "endpoint": "s2_pos_mask[2]$_DFF_PN0_/D",
              "slack_ns": 0.17,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[25]$_DFF_PN0_/Q",
              "endpoint": "s3_val[37]$_DFFE_PN0P_/D",
              "slack_ns": 0.19,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[22]$_DFFE_PN0P_/D",
              "slack_ns": 0.19,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[35]$_DFFE_PN0P_/D",
              "slack_ns": 0.19,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[11]$_DFFE_PN0P_/D",
              "slack_ns": 0.19,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[9]$_DFFE_PN0P_/D",
              "slack_ns": 0.19,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[38]$_DFFE_PN0P_/D",
              "slack_ns": 0.19,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[18]$_DFFE_PN0P_/D",
              "slack_ns": 0.19,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[31]$_DFF_PN0_/Q",
              "endpoint": "s3_val[10]$_DFFE_PN0P_/D",
              "slack_ns": 0.2,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[7]$_DFFE_PN0P_/D",
              "slack_ns": 0.2,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[31]$_DFF_PN0_/Q",
              "endpoint": "s3_val[14]$_DFFE_PN0P_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "s3_val[39]$_DFFE_PN0P_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[23]$_DFFE_PN0P_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[15]$_DFFE_PN0P_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "s1_b3[5]$_DFF_PN0_/Q",
              "endpoint": "s2_pos_mask[3]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[17]$_DFFE_PN0P_/D",
              "slack_ns": 0.24,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[25]$_DFFE_PN0P_/D",
              "slack_ns": 0.24,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[3]$_DFFE_PN0P_/D",
              "slack_ns": 0.24,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[20]$_DFFE_PN0P_/D",
              "slack_ns": 0.24,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[36]$_DFFE_PN0P_/D",
              "slack_ns": 0.25,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "s3_val[32]$_DFFE_PN0P_/D",
              "slack_ns": 0.25,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[29]$_DFFE_PN0P_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[12]$_DFFE_PN0P_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[25]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[37]$_DFFE_PN0P_/D",
              "slack_ns": 0.26,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "s3_val[28]$_DFFE_PN0P_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[1]$_DFFE_PN0P_/D",
              "slack_ns": 0.27,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[27]$_DFFE_PN0P_/D",
              "slack_ns": 0.28,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[13]$_DFFE_PN0P_/D",
              "slack_ns": 0.29,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[5]$_DFFE_PN0P_/D",
              "slack_ns": 0.3,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[6]$_DFFE_PN0P_/D",
              "slack_ns": 0.3,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[4]$_DFFE_PN0P_/D",
              "slack_ns": 0.3,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[8]$_DFFE_PN0P_/D",
              "slack_ns": 0.32,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[16]$_DFFE_PN0P_/D",
              "slack_ns": 0.32,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[39]$_DFFE_PN0P_/D",
              "slack_ns": 0.32,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[2]$_DFFE_PN0P_/D",
              "slack_ns": 0.33,
              "status": "MET"
            },
            {
              "startpoint": "s1_a3[15]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[27]$_DFF_PN0_/D",
              "slack_ns": 0.33,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[30]$_DFFE_PN0P_/D",
              "slack_ns": 0.34,
              "status": "MET"
            },
            {
              "startpoint": "s1_b3[5]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[30]$_DFF_PN0_/D",
              "slack_ns": 0.35,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[35]$_DFFE_PN0P_/D",
              "slack_ns": 0.36,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[22]$_DFFE_PN0P_/D",
              "slack_ns": 0.36,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[34]$_DFFE_PN0P_/D",
              "slack_ns": 0.36,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[31]$_DFF_PN0_/Q",
              "endpoint": "s3_val[26]$_DFFE_PN0P_/D",
              "slack_ns": 0.38,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[18]$_DFFE_PN0P_/D",
              "slack_ns": 0.38,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[31]$_DFF_PN0_/Q",
              "endpoint": "s3_val[21]$_DFFE_PN0P_/D",
              "slack_ns": 0.38,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[25]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[31]$_DFFE_PN0P_/D",
              "slack_ns": 0.39,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[32]$_DFFE_PN0P_/D",
              "slack_ns": 0.4,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[27]$_DFF_PN0_/D",
              "slack_ns": 0.4,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[23]$_DFFE_PN0P_/D",
              "slack_ns": 0.4,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[29]$_DFF_PN0_/D",
              "slack_ns": 0.4,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[28]$_DFF_PN0_/D",
              "slack_ns": 0.4,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[29]$_DFFE_PN0P_/D",
              "slack_ns": 0.4,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[24]$_DFFE_PN0P_/D",
              "slack_ns": 0.41,
              "status": "MET"
            },
            {
              "startpoint": "s1_a3[15]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[31]$_DFF_PN0_/D",
              "slack_ns": 0.41,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[25]$_DFF_PN0_/D",
              "slack_ns": 0.42,
              "status": "MET"
            },
            {
              "startpoint": "s1_a2[11]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[31]$_DFF_PN0_/D",
              "slack_ns": 0.43,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[30]$_DFF_PN0_/D",
              "slack_ns": 0.44,
              "status": "MET"
            },
            {
              "startpoint": "s1_b3[5]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[24]$_DFF_PN0_/D",
              "slack_ns": 0.44,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[1]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[20]$_DFF_PN0_/D",
              "slack_ns": 0.45,
              "status": "MET"
            },
            {
              "startpoint": "s1_a2[7]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[21]$_DFF_PN0_/D",
              "slack_ns": 0.45,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "s3_val[19]$_DFFE_PN0P_/D",
              "slack_ns": 0.47,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[1]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[24]$_DFF_PN0_/D",
              "slack_ns": 0.48,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[23]$_DFF_PN0_/D",
              "slack_ns": 0.49,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[1]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[21]$_DFF_PN0_/D",
              "slack_ns": 0.5,
              "status": "MET"
            },
            {
              "startpoint": "s1_a2[3]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[17]$_DFF_PN0_/D",
              "slack_ns": 0.5,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[1]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[26]$_DFF_PN0_/D",
              "slack_ns": 0.5,
              "status": "MET"
            },
            {
              "startpoint": "s2_p1[8]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[28]$_DFFE_PN0P_/D",
              "slack_ns": 0.51,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[31]$_DFF_PN0_/D",
              "slack_ns": 0.51,
              "status": "MET"
            },
            {
              "startpoint": "s2_p0[1]$_DFF_PN0_/Q",
              "endpoint": "acc_reg[33]$_DFFE_PN0P_/D",
              "slack_ns": 0.51,
              "status": "MET"
            },
            {
              "startpoint": "s1_b0[1]$_DFF_PN0_/Q",
              "endpoint": "s2_p0[22]$_DFF_PN0_/D",
              "slack_ns": 0.52,
              "status": "MET"
            },
            {
              "startpoint": "s1_a3[15]$_DFF_PN0_/Q",
              "endpoint": "s2_p3[29]$_DFF_PN0_/D",
              "slack_ns": 0.52,
              "status": "MET"
            },
            {
              "startpoint": "s1_b2[4]$_DFF_PN0_/Q",
              "endpoint": "s2_p2[30]$_DFF_PN0_/D",
              "slack_ns": 0.53,
              "status": "MET"
            }
          ],
          "hold_endpoints": [
            {
              "startpoint": "vec_a_in[27]",
              "endpoint": "s1_a1[11]$_DFF_PN0_/D",
              "slack_ns": 0.2,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[28]",
              "endpoint": "s1_a1[12]$_DFF_PN0_/D",
              "slack_ns": 0.2,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[31]",
              "endpoint": "s1_bias[31]$_DFF_PN0_/D",
              "slack_ns": 0.2,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[29]",
              "endpoint": "s1_a1[13]$_DFF_PN0_/D",
              "slack_ns": 0.2,
              "status": "MET"
            },
            {
              "startpoint": "mode_in[0]",
              "endpoint": "s1_mode[0]$_DFF_PN0_/D",
              "slack_ns": 0.2,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[30]",
              "endpoint": "s1_a1[14]$_DFF_PN0_/D",
              "slack_ns": 0.2,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[26]",
              "endpoint": "s1_a1[10]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "post_shift[2]",
              "endpoint": "s1_shift[2]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[32]",
              "endpoint": "s1_a2[0]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "post_shift[3]",
              "endpoint": "s1_shift[3]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "mode_in[1]",
              "endpoint": "s1_mode[1]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[38]",
              "endpoint": "s1_a2[6]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[33]",
              "endpoint": "s1_a2[1]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[21]",
              "endpoint": "s1_bias[21]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[35]",
              "endpoint": "s1_a2[3]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[26]",
              "endpoint": "s1_bias[26]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[23]",
              "endpoint": "s1_bias[23]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[14]",
              "endpoint": "s1_a0[14]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[36]",
              "endpoint": "s1_a2[4]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "post_shift[0]",
              "endpoint": "s1_shift[0]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[17]",
              "endpoint": "s1_a1[1]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "post_shift[1]",
              "endpoint": "s1_shift[1]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[28]",
              "endpoint": "s1_bias[28]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[34]",
              "endpoint": "s1_a2[2]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[25]",
              "endpoint": "s1_a1[9]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[24]",
              "endpoint": "s1_bias[24]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[24]",
              "endpoint": "s1_a1[8]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[25]",
              "endpoint": "s1_bias[25]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[37]",
              "endpoint": "s1_a2[5]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[39]",
              "endpoint": "s1_a2[7]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[30]",
              "endpoint": "s1_bias[30]$_DFF_PN0_/D",
              "slack_ns": 0.21,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[16]",
              "endpoint": "s1_a1[0]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[21]",
              "endpoint": "s1_a1[5]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[41]",
              "endpoint": "s1_a2[9]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[40]",
              "endpoint": "s1_a2[8]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[3]",
              "endpoint": "s1_bias[3]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[10]",
              "endpoint": "s1_bias[10]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[9]",
              "endpoint": "s1_bias[9]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[58]",
              "endpoint": "s1_a3[10]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "mode_in[2]",
              "endpoint": "s1_mode[2]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[7]",
              "endpoint": "s1_a0[7]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[27]",
              "endpoint": "s1_bias[27]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[57]",
              "endpoint": "s1_a3[9]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[20]",
              "endpoint": "s1_a1[4]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[42]",
              "endpoint": "s1_a2[10]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[29]",
              "endpoint": "s1_bias[29]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[22]",
              "endpoint": "s1_a1[6]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[47]",
              "endpoint": "s1_a2[15]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "valid_in",
              "endpoint": "s1_valid$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[46]",
              "endpoint": "s1_a2[14]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[12]",
              "endpoint": "s1_bias[12]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[19]",
              "endpoint": "s1_a1[3]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[60]",
              "endpoint": "s1_a3[12]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[56]",
              "endpoint": "s1_a3[8]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[11]",
              "endpoint": "s1_bias[11]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[61]",
              "endpoint": "s1_a3[13]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[18]",
              "endpoint": "s1_a1[2]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[23]",
              "endpoint": "s1_a1[7]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[15]",
              "endpoint": "s1_a0[15]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[44]",
              "endpoint": "s1_a2[12]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[1]",
              "endpoint": "s1_bias[1]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[63]",
              "endpoint": "s1_a3[15]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[59]",
              "endpoint": "s1_a3[11]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[5]",
              "endpoint": "s1_a0[5]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[62]",
              "endpoint": "s1_a3[14]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[8]",
              "endpoint": "s1_a0[8]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[10]",
              "endpoint": "s1_a0[10]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[43]",
              "endpoint": "s1_a2[11]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[4]",
              "endpoint": "s1_a0[4]$_DFF_PN0_/D",
              "slack_ns": 0.22,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[5]",
              "endpoint": "s1_bias[5]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[45]",
              "endpoint": "s1_a2[13]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[20]",
              "endpoint": "s1_bias[20]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[2]",
              "endpoint": "s1_a0[2]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[0]",
              "endpoint": "s1_bias[0]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[7]",
              "endpoint": "s1_bias[7]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[6]",
              "endpoint": "s1_a0[6]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[13]",
              "endpoint": "s1_a0[13]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[3]",
              "endpoint": "s1_a0[3]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "vec_a_in[11]",
              "endpoint": "s1_a0[11]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            },
            {
              "startpoint": "bias_in[14]",
              "endpoint": "s1_bias[14]$_DFF_PN0_/D",
              "slack_ns": 0.23,
              "status": "MET"
            }
          ],
          "diagnostics": [
            "Timing and detailed routing checks are clean at the evaluated corner (0 DRC violations)."
          ],
          "raw_sources": [
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/1_synth.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/2_1_floorplan.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/2_2_floorplan_macro.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/2_3_floorplan_tapcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/2_4_floorplan_pdn.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/3_1_place_gp_skip_io.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/3_2_place_iop.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/3_3_place_gp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/3_4_place_resized.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/3_5_place_dp.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/4_1_cts.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/5_1_grt.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/5_2_route.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/5_3_fillcell.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/6_1_fill.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/6_report.json",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/5_1_grt.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/5_2_route.log",
            "/OpenROAD-flow-scripts/flow/logs/sky130hd/simd_mac_engine/iter04_gaussian/6_report.log",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter04_gaussian/sta_reports/sta_summary.rpt",
            "/__w/pd-project/pd-project/out/stage2_simd_mac/iter04_gaussian/sta_reports/power.rpt",
            "/OpenROAD-flow-scripts/flow/reports/sky130hd/simd_mac_engine/iter04_gaussian/6_finish.rpt"
          ],
          "antenna": {
            "initial_antenna_violations": 9,
            "final_antenna_violations": 0,
            "antenna_jumpers_inserted": 5,
            "antenna_diodes_inserted": 11
          }
        },
        "score": 7.8729,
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
    "assets/chart_04_congestion_layers.png",
    "assets/chart_05_slack_histogram.png",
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
