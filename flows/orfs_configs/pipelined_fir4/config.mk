export DESIGN_NAME            = pipelined_fir4
export PLATFORM               = sky130hd

export VERILOG_FILES          = $(DESIGN_HOME)/src/$(DESIGN_NAME)/pipelined_fir4.v
export SDC_FILE               = $(DESIGN_HOME)/src/$(DESIGN_NAME)/pipelined_fir4.sdc

# Tiny smoke-test config suitable for quick CI and memory-constrained local runs
export CORE_UTILIZATION       ?= 45
export CORE_ASPECT_RATIO      ?= 1.0
export CORE_MARGIN            ?= 4
export PLACE_DENSITY          ?= 0.60
export TNS_END_PERCENT        ?= 100
export SYNTH_HIERARCHICAL     ?= 0
export CLOCK_PERIOD           ?= 8.0
export SKIP_REPORT_METRICS    ?= 0
