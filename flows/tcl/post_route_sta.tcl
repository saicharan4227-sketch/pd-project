# SPDX-License-Identifier: MIT
# Post-route OpenSTA / OpenROAD comprehensive signoff report script.
# Produces machine-readable & human-readable setup/hold WNS, TNS, top critical
# paths, power breakdown, area/utilization, and cell statistics.
#
# Expected env vars:
#   ODB_FILE       : path to 6_final.odb (or 5_route.odb)
#   SDC_FILE       : path to 6_final.sdc (or constraint.sdc)
#   SPEF_FILE      : optional path to 6_final.spef (for routed parasitics)
#   OUT_DIR        : output directory for reports

set out_dir $::env(OUT_DIR)
file mkdir $out_dir

puts "=== \[POST_ROUTE_STA\] Reading database: $::env(ODB_FILE) ==="
read_db $::env(ODB_FILE)

# Read liberty files if provided
if {[info exists ::env(LIB_FILES)] && $::env(LIB_FILES) ne ""} {
    foreach lib $::env(LIB_FILES) {
        if {[file exists $lib]} {
            read_liberty $lib
        }
    }
}

# Read SDC
if {[info exists ::env(SDC_FILE)] && [file exists $::env(SDC_FILE)]} {
    read_sdc $::env(SDC_FILE)
}

# Read parasitics (SPEF) for accurate routed RC delays
if {[info exists ::env(SPEF_FILE)] && $::env(SPEF_FILE) ne "" && [file exists $::env(SPEF_FILE)]} {
    puts "=== \[POST_ROUTE_STA\] Reading parasitics: $::env(SPEF_FILE) ==="
    read_spef $::env(SPEF_FILE)
}

# Summary timing metrics (Setup & Hold)
set summary_rpt [file join $out_dir "sta_summary.rpt"]
set fp [open $summary_rpt w]
puts $fp "=== WNS_MAX ==="
puts $fp [sta::worst_slack -max]
puts $fp "=== WNS_MIN ==="
puts $fp [sta::worst_slack -min]
puts $fp "=== TNS_MAX ==="
puts $fp [sta::total_negative_slack -max]
puts $fp "=== TNS_MIN ==="
puts $fp [sta::total_negative_slack -min]
close $fp

# Setup critical paths (top 20)
report_checks -path_delay max -format full_clock_expanded -digits 4 -fields {slew cap input_pins nets fanout} -group_count 20 -endpoint_count 1 > [file join $out_dir "setup_paths.rpt"]

# Hold critical paths (top 20)
report_checks -path_delay min -format full_clock_expanded -digits 4 -fields {slew cap input_pins nets fanout} -group_count 20 -endpoint_count 1 > [file join $out_dir "hold_paths.rpt"]

# Violation summary
report_wns -max -digits 4 > [file join $out_dir "wns_max.rpt"]
report_wns -min -digits 4 > [file join $out_dir "wns_min.rpt"]
report_tns -max -digits 4 > [file join $out_dir "tns_max.rpt"]
report_tns -min -digits 4 > [file join $out_dir "tns_min.rpt"]

# Clock skew & checks
report_clock_skew -setup -digits 4 > [file join $out_dir "clock_skew_setup.rpt"]
report_clock_skew -hold  -digits 4 > [file join $out_dir "clock_skew_hold.rpt"]
report_check_types -max_slew -max_capacitance -max_fanout -violators > [file join $out_dir "drv_violators.rpt"]

# Area & Power (NOTE: OpenSTA estimates switching/internal/leakage power from default activity)
report_design_area > [file join $out_dir "area.rpt"]
report_power -digits 6 > [file join $out_dir "power.rpt"]

# Worst slack summary (per-endpoint)
report_checks -path_delay max -slack_max 50.0 -sort_by_slack -group_count 50 -format summary > [file join $out_dir "setup_endpoints.rpt"]
report_checks -path_delay min -slack_max 50.0 -sort_by_slack -group_count 50 -format summary > [file join $out_dir "hold_endpoints.rpt"]

puts "=== \[POST_ROUTE_STA\] Completed reports in $out_dir ==="
exit
