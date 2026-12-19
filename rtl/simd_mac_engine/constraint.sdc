# SDC constraints for simd_mac_engine (sky130hd)
# Aggressive 6.5 ns target intentionally stresses the 16x16 multiplier & 40-bit
# saturating reduction tree paths so baseline runs reveal realistic setup slack
# pressure for the AI-assisted timing closure & PPA optimization loop.
set clk_name  clk
set clk_port_name clk
set clk_period 6.5
if {[info exists ::env(CLOCK_PERIOD)]} {
    set clk_period $::env(CLOCK_PERIOD)
}
set clk_io_pct 0.15

set clk_port [get_ports $clk_port_name]
create_clock -name $clk_name -period $clk_period $clk_port

set non_clock_inputs [lsearch -inline -all -not -exact [all_inputs] $clk_port]
set_input_delay  [expr $clk_period * $clk_io_pct] -clock $clk_name $non_clock_inputs
set_output_delay [expr $clk_period * $clk_io_pct] -clock $clk_name [all_outputs]

set_driving_cell -lib_cell sky130_fd_sc_hd__inv_2 -pin Y $non_clock_inputs
set_load 0.033442 [all_outputs]
set_clock_uncertainty -setup 0.25 [get_clocks $clk_name]
set_clock_uncertainty -hold  0.10 [get_clocks $clk_name]
