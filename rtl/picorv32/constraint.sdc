# SPDX-License-Identifier: ISC
# Timing constraints for YosysHQ PicoRV32 (RV32I) on SkyWater sky130hd.
# Target clock defaults to 12.0 ns (~83.3 MHz) and can be overridden via CLOCK_PERIOD env var.

set clk_name  clk
set clk_port_name clk
set clk_period [expr {[info exists ::env(CLOCK_PERIOD)] ? $::env(CLOCK_PERIOD) : 12.0}]
set clk_io_pct 0.20

create_clock -name $clk_name -period $clk_period [get_ports $clk_port_name]
set_clock_uncertainty -setup 0.25 [get_clocks $clk_name]
set_clock_uncertainty -hold  0.10 [get_clocks $clk_name]

set non_clock_inputs [lsearch -inline -all -not -exact [all_inputs] [get_ports $clk_port_name]]
set_input_delay  [expr {$clk_period * $clk_io_pct}] -clock $clk_name $non_clock_inputs
set_output_delay [expr {$clk_period * $clk_io_pct}] -clock $clk_name [all_outputs]

# Treat synchronous/external active-low reset as false path only for async recovery?
# PicoRV32 uses synchronous resetn internally, so keep resetn constrained on clk!
set_max_fanout 16 [current_design]
