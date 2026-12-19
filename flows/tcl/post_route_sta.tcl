# SPDX-License-Identifier: MIT
# Post-route OpenSTA / OpenROAD comprehensive signoff report script.
# Updated for modern OpenSTA flags (-group_path_count, -endpoint_path_count,
# -fields {slew cap input_pin fanout}) and guaranteed area/cell/skew export.

set out_dir $::env(OUT_DIR)
file mkdir $out_dir

# Read liberty FIRST so cells link cleanly when ODB loads
if {[info exists ::env(LIB_FILES)] && $::env(LIB_FILES) ne ""} {
    foreach lib $::env(LIB_FILES) {
        if {[file exists $lib]} {
            puts "=== \[POST_ROUTE_STA\] Reading liberty: $lib ==="
            read_liberty $lib
        }
    }
}

puts "=== \[POST_ROUTE_STA\] Reading database: $::env(ODB_FILE) ==="
read_db $::env(ODB_FILE)

if {[info exists ::env(SDC_FILE)] && [file exists $::env(SDC_FILE)]} {
    puts "=== \[POST_ROUTE_STA\] Reading SDC: $::env(SDC_FILE) ==="
    read_sdc $::env(SDC_FILE)
}

if {[info exists ::env(SPEF_FILE)] && $::env(SPEF_FILE) ne "" && [file exists $::env(SPEF_FILE)]} {
    puts "=== \[POST_ROUTE_STA\] Reading parasitics: $::env(SPEF_FILE) ==="
    read_spef $::env(SPEF_FILE)
}

# Compute exact summary metrics via OpenSTA + OpenDB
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

catch {
    set block [ord::get_db_block]
    set die [$block getDieArea]
    set core [$block getCoreArea]
    set dbu [$block getDbUnitsPerMicron]
    set die_um2 [expr {([expr {double([$die xMax] - [$die xMin])}] / $dbu) * ([expr {double([$die yMax] - [$die yMin])}] / $dbu)}]
    set core_um2 [expr {([expr {double([$core xMax] - [$core xMin])}] / $dbu) * ([expr {double([$core yMax] - [$core yMin])}] / $dbu)}]
    set insts [$block getInsts]
    set total_insts [llength $insts]
    set std_area 0.0
    set logic_cells 0
    set ff_cells 0
    foreach inst $insts {
        set master [$inst getMaster]
        set mname [$master getName]
        if {[string match "*fill*" $mname] || [string match "*decap*" $mname] || [string match "*tap*" $mname] || [string match "*endcap*" $mname]} {
            continue
        }
        incr logic_cells
        if {[string match "*__df*" $mname]} {
            incr ff_cells
        }
        set mw [expr {double([$master getWidth]) / $dbu}]
        set mh [expr {double([$master getHeight]) / $dbu}]
        set std_area [expr {$std_area + $mw * $mh}]
    }
    set util_pct [expr {$core_um2 > 0 ? 100.0 * $std_area / $core_um2 : 0.0}]
    puts $fp "=== DIE_AREA_UM2 ==="
    puts $fp [format "%.2f" $die_um2]
    puts $fp "=== CORE_AREA_UM2 ==="
    puts $fp [format "%.2f" $core_um2]
    puts $fp "=== STD_CELL_AREA_UM2 ==="
    puts $fp [format "%.2f" $std_area]
    puts $fp "=== UTILIZATION_PCT ==="
    puts $fp [format "%.2f" $util_pct]
    puts $fp "=== LOGIC_CELL_COUNT ==="
    puts $fp $logic_cells
    puts $fp "=== FLIP_FLOP_COUNT ==="
    puts $fp $ff_cells
    puts $fp "=== TOTAL_INST_COUNT ==="
    puts $fp $total_insts
} err
if {$err ne ""} {
    puts "=== \[POST_ROUTE_STA\] OpenDB area/cell warn: $err ==="
}
close $fp

# Top 20 Setup critical paths (modern OpenSTA flags)
if {[catch {
    report_checks -path_delay max -format full_clock_expanded -digits 4 -fields {slew cap input_pin fanout} -group_path_count 20 -endpoint_path_count 1 > [file join $out_dir "setup_paths.rpt"]
} e]} {
    puts "=== \[POST_ROUTE_STA\] setup_paths warn: $e ==="
}

# Top 20 Hold critical paths
if {[catch {
    report_checks -path_delay min -format full_clock_expanded -digits 4 -fields {slew cap input_pin fanout} -group_path_count 20 -endpoint_path_count 1 > [file join $out_dir "hold_paths.rpt"]
} e]} {
    puts "=== \[POST_ROUTE_STA\] hold_paths warn: $e ==="
}

# Per-endpoint slack summaries for histogram
if {[catch {
    report_checks -path_delay max -slack_max 50.0 -sort_by_slack -group_path_count 80 -endpoint_path_count 1 -format summary > [file join $out_dir "setup_endpoints.rpt"]
} e]} {
    puts "=== \[POST_ROUTE_STA\] setup_endpoints warn: $e ==="
}
if {[catch {
    report_checks -path_delay min -slack_max 50.0 -sort_by_slack -group_path_count 80 -endpoint_path_count 1 -format summary > [file join $out_dir "hold_endpoints.rpt"]
} e]} {
    puts "=== \[POST_ROUTE_STA\] hold_endpoints warn: $e ==="
}

# Violation summaries, clock skew, DRVs, area & power
catch { report_wns -max -digits 4 > [file join $out_dir "wns_max.rpt"] }
catch { report_wns -min -digits 4 > [file join $out_dir "wns_min.rpt"] }
catch { report_tns -max -digits 4 > [file join $out_dir "tns_max.rpt"] }
catch { report_tns -min -digits 4 > [file join $out_dir "tns_min.rpt"] }
catch { report_clock_skew -setup -digits 4 > [file join $out_dir "clock_skew_setup.rpt"] }
catch { report_clock_skew -hold  -digits 4 > [file join $out_dir "clock_skew_hold.rpt"] }
catch { report_check_types -max_slew -max_capacitance -max_fanout -violators > [file join $out_dir "drv_violators.rpt"] }
catch { report_design_area > [file join $out_dir "area.rpt"] }
catch { report_power -digits 6 > [file join $out_dir "power.rpt"] }

puts "=== \[POST_ROUTE_STA\] Completed reports in $out_dir ==="
exit
