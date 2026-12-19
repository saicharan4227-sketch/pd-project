export DESIGN_NAME            = simd_mac_engine
export PLATFORM               = sky130hd

export VERILOG_FILES          = $(DESIGN_HOME)/src/$(DESIGN_NAME)/simd_mac_engine.v
export SDC_FILE               = $(DESIGN_HOME)/src/$(DESIGN_NAME)/constraint.sdc

# Baseline intentionally uses conservative optimization knobs so the AI-assisted
# optimizer can measurably improve WNS, TNS, power, area, and congestion.
export CORE_UTILIZATION       ?= 50
export CORE_ASPECT_RATIO      ?= 1.0
export CORE_MARGIN            ?= 6
export PLACE_DENSITY          ?= 0.72
export TNS_END_PERCENT        ?= 50
export SETUP_SLACK_MARGIN     ?= 0.0
export HOLD_SLACK_MARGIN      ?= 0.0
export CELL_PAD_IN_SITES_GLOBAL_PLACEMENT ?= 0
export CELL_PAD_IN_SITES_DETAIL_PLACEMENT ?= 0
export CTS_CLUSTER_SIZE       ?= 30
export CTS_CLUSTER_DIAMETER   ?= 100
export ROUTING_LAYER_ADJUSTMENT ?= 0.3
export ABC_AREA               ?= 0
export SYNTH_HIERARCHICAL     ?= 0
export CLOCK_PERIOD           ?= 6.5
export SKIP_REPORT_METRICS    ?= 0
