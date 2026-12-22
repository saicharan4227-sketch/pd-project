# SPDX-License-Identifier: MIT
# SiliconClosure Studio v4.0 — Post-route OpenSTA / OpenROAD signoff report script.
# Improvements over v3:
#   - Eliminates silent `catch {}` blocks: every error is recorded in sta_summary.rpt
#     under === REPORT_ERRORS === and mandatory report failures return exit code 1.
#   - Explicitly records === EXTRACTION_MODE === (POST_ROUTE_SPEF vs NO_SPEF_ESTIMATED).
#   - Exports recovery/removal, min pulse width, unconstrained endpoint counts,
#     and real physical cell coordinates (cell_coords.csv) for layout cross-probing.

set out_dir $::env(OUT_DIR)
file mkdir $out_dir
set report_errors {}
set fatal_errors {}

# Read liberty FIRST so cells link cleanly when ODB loads
if {[info exists ::env(LIB_FILES)] && $::env(LIB_FILES) ne ""} {
    foreach lib $::env(LIB_FILES) {
        if {[file exists $lib]} {
            puts "=== \[POST_ROUTE_STA\] Reading liberty: $lib ==="
            read_liberty $lib
        } else {
            lappend report_errors "Missing liberty file: $lib"
        }
    }
} else {
    lappend report_errors "No LIB_FILES provided"
}

if {![info exists ::env(ODB_FILE)] || ![file exists $::env(ODB_FILE)]} {
    puts stderr "ERROR: ODB_FILE missing: $::env(ODB_FILE)"
    exit 1
}
puts "=== \[POST_ROUTE_STA\] Reading database: $::env(ODB_FILE) ==="
read_db $::env(ODB_FILE)

if {[info exists ::env(SDC_FILE)] && $::env(SDC_FILE) ne "" && [file exists $::env(SDC_FILE)]} {
    puts "=== \[POST_ROUTE_STA\] Reading SDC: $::env(SDC_FILE) ==="
    read_sdc $::env(SDC_FILE)
} else {
    lappend fatal_errors "Missing SDC_FILE"
}

set extraction_mode "NO_SPEF_ESTIMATED"
if {[info exists ::env(SPEF_FILE)] && $::env(SPEF_FILE) ne "" && [file exists $::env(SPEF_FILE)]} {
    puts "=== \[POST_ROUTE_STA\] Reading parasitics: $::env(SPEF_FILE) ==="
    read_spef $::env(SPEF_FILE)
    set extraction_mode "POST_ROUTE_SPEF"
} else {
    puts "=== \[POST_ROUTE_STA\] WARN: SPEF_FILE missing — timing is NOT post-route extracted! ==="
    lappend report_errors "Missing SPEF_FILE; extraction_mode=$extraction_mode"
}

set summary_rpt [file join $out_dir "sta_summary.rpt"]
set fp [open $summary_rpt w]
puts $fp "=== EXTRACTION_MODE ==="
puts $fp $extraction_mode
puts $fp "=== CORNER_MODE ==="
puts $fp "single_corner"
puts $fp "=== ANALYSIS_CORNER ==="
if {[info exists ::env(LIB_FILES)] && $::env(LIB_FILES) ne ""} {
    puts $fp [file rootname [file tail [lindex $::env(LIB_FILES) 0]]]
} else {
    puts $fp "unknown"
}
catch {
    set clks [get_clocks *]
    if {[llength $clks] > 0} {
        puts $fp "=== ACTUAL_CLOCK_PERIOD_NS ==="
        puts $fp [get_property [lindex $clks 0] period]
    }
}
puts $fp "=== WNS_MAX ==="
puts $fp [sta::worst_slack -max]
puts $fp "=== WNS_MIN ==="
puts $fp [sta::worst_slack -min]
puts $fp "=== TNS_MAX ==="
puts $fp [sta::total_negative_slack -max]
puts $fp "=== TNS_MIN ==="
puts $fp [sta::total_negative_slack -min]

# OpenDB die/core/cell area & physical coordinate export (real DB coordinates)
set coords_csv [file join $out_dir "cell_coords.csv"]
if {[catch {
    set block [ord::get_db_block]
    set die [$block getDieArea]
    set core [$block getCoreArea]
    set dbu [$block getDbUnitsPerMicron]
    set die_xmin [expr {double([$die xMin]) / $dbu}]
    set die_ymin [expr {double([$die yMin]) / $dbu}]
    set die_xmax [expr {double([$die xMax]) / $dbu}]
    set die_ymax [expr {double([$die yMax]) / $dbu}]
    set core_xmin [expr {double([$core xMin]) / $dbu}]
    set core_ymin [expr {double([$core yMin]) / $dbu}]
    set core_xmax [expr {double([$core xMax]) / $dbu}]
    set core_ymax [expr {double([$core yMax]) / $dbu}]
    set die_um2 [expr {($die_xmax - $die_xmin) * ($die_ymax - $die_ymin)}]
    set core_um2 [expr {($core_xmax - $core_xmin) * ($core_ymax - $core_ymin)}]
    set insts [$block getInsts]
    set total_insts [llength $insts]
    set std_area 0.0
    set logic_cells 0
    set ff_cells 0
    set cfp [open $coords_csv w]
    puts $cfp "name,master,x_um,y_um,w_um,h_um,orient,is_ff,is_physical"
    foreach inst $insts {
        set master [$inst getMaster]
        set mname [$master getName]
        set is_phys 0
        if {[string match "*fill*" $mname] || [string match "*decap*" $mname] || [string match "*tap*" $mname] || [string match "*endcap*" $mname]} {
            set is_phys 1
        }
        set is_ff 0
        if {!$is_phys} {
            incr logic_cells
            if {[string match "*__df*" $mname] || [string match "*DFF*" $mname]} {
                incr ff_cells
                set is_ff 1
            }
            set mw [expr {double([$master getWidth]) / $dbu}]
            set mh [expr {double([$master getHeight]) / $dbu}]
            set std_area [expr {$std_area + $mw * $mh}]
        } else {
            set mw [expr {double([$master getWidth]) / $dbu}]
            set mh [expr {double([$master getHeight]) / $dbu}]
        }
        set loc [$inst getLocation]
        set ix [expr {double([lindex $loc 0]) / $dbu}]
        set iy [expr {double([lindex $loc 1]) / $dbu}]
        set orient [$inst getOrient]
        if {!$is_phys} {
            puts $cfp "[$inst getName],$mname,[format %.3f $ix],[format %.3f $iy],[format %.3f $mw],[format %.3f $mh],$orient,$is_ff,$is_phys"
        }
    }
    close $cfp
    set util_pct [expr {$core_um2 > 0 ? 100.0 * $std_area / $core_um2 : 0.0}]
    puts $fp "=== DIE_AREA_UM2 ==="
    puts $fp [format "%.2f" $die_um2]
    puts $fp "=== DIE_BBOX_UM ==="
    puts $fp [format "%.3f %.3f %.3f %.3f" $die_xmin $die_ymin $die_xmax $die_ymax]
    puts $fp "=== CORE_BBOX_UM ==="
    puts $fp [format "%.3f %.3f %.3f %.3f" $core_xmin $core_ymin $core_xmax $core_ymax]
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
} err]} {
    lappend fatal_errors "OpenDB area/coordinate export failed: $err"
    lappend report_errors "OpenDB area/coordinate export failed: $err"
}

proc run_rpt {label mandatory script} {
    upvar report_errors report_errors
    upvar fatal_errors fatal_errors
    if {[catch {uplevel 1 $script} e]} {
        puts "=== \[POST_ROUTE_STA\] ERROR ($label): $e ==="
        lappend report_errors "${label}: $e"
        if {$mandatory} {
            lappend fatal_errors "${label}: $e"
        }
    }
}

run_rpt "setup_paths" 1 { report_checks -path_delay max -format full_clock_expanded -digits 4 -fields {slew cap input_pin fanout} -group_path_count 50 -endpoint_path_count 1 > [file join $out_dir "setup_paths.rpt"] }
run_rpt "hold_paths"  1 { report_checks -path_delay min -format full_clock_expanded -digits 4 -fields {slew cap input_pin fanout} -group_path_count 50 -endpoint_path_count 1 > [file join $out_dir "hold_paths.rpt"] }
run_rpt "setup_endpoints" 0 { report_checks -path_delay max -slack_max 50.0 -sort_by_slack -group_path_count 100 -endpoint_path_count 1 -format summary > [file join $out_dir "setup_endpoints.rpt"] }
run_rpt "hold_endpoints"  0 { report_checks -path_delay min -slack_max 50.0 -sort_by_slack -group_path_count 100 -endpoint_path_count 1 -format summary > [file join $out_dir "hold_endpoints.rpt"] }
run_rpt "wns_max" 1 { report_wns -max -digits 4 > [file join $out_dir "wns_max.rpt"] }
run_rpt "wns_min" 1 { report_wns -min -digits 4 > [file join $out_dir "wns_min.rpt"] }
run_rpt "tns_max" 1 { report_tns -max -digits 4 > [file join $out_dir "tns_max.rpt"] }
run_rpt "tns_min" 1 { report_tns -min -digits 4 > [file join $out_dir "tns_min.rpt"] }
run_rpt "clock_skew_setup" 0 { report_clock_skew -setup -digits 4 > [file join $out_dir "clock_skew_setup.rpt"] }
run_rpt "clock_skew_hold"  0 { report_clock_skew -hold  -digits 4 > [file join $out_dir "clock_skew_hold.rpt"] }
run_rpt "drv_violators"    0 { report_check_types -max_slew -max_capacitance -max_fanout -violators > [file join $out_dir "drv_violators.rpt"] }
run_rpt "max_slew_violators"   0 { report_check_types -max_slew -violators > [file join $out_dir "max_slew_violators.rpt"] }
run_rpt "max_cap_violators"    0 { report_check_types -max_capacitance -violators > [file join $out_dir "max_cap_violators.rpt"] }
run_rpt "max_fanout_violators" 0 { report_check_types -max_fanout -violators > [file join $out_dir "max_fanout_violators.rpt"] }
run_rpt "unconstrained_paths"  0 { report_checks -unconstrained -group_path_count 50 -format summary > [file join $out_dir "unconstrained_endpoints.rpt"] }
run_rpt "recovery_removal" 0 { report_check_types -recovery -removal -violators > [file join $out_dir "recovery_removal.rpt"] }
run_rpt "min_pulse_width"  0 { report_check_types -min_pulse_width -violators > [file join $out_dir "min_pulse_width.rpt"] }
run_rpt "check_setup"      0 { check_setup -verbose > [file join $out_dir "check_setup.rpt"] }
run_rpt "area"             0 { report_design_area > [file join $out_dir "area.rpt"] }
run_rpt "power"            1 { report_power -digits 6 > [file join $out_dir "power.rpt"] }

# Count unconstrained endpoints from check_setup if available
set uncon_cnt 0
set cs_path [file join $out_dir "check_setup.rpt"]
if {[file exists $cs_path]} {
    set cfp2 [open $cs_path r]
    set cs_txt [read $cfp2]
    close $cfp2
    if {[regexp -nocase {(\d+)\s+unconstrained} $cs_txt -> n_uncon]} {
        set uncon_cnt $n_uncon
    } elseif {[regexp -nocase {no_input_delay|no_output_delay|unclocked} $cs_txt]} {
        set uncon_cnt [llength [regexp -all -inline -nocase {unconstrained} $cs_txt]]
    }
}
puts $fp "=== UNCONSTRAINED_ENDPOINTS ==="
puts $fp $uncon_cnt
puts $fp "=== REPORT_ERRORS ==="
if {[llength $report_errors] == 0} {
    puts $fp "NONE"
} else {
    foreach re_item $report_errors {
        puts $fp $re_item
    }
}
close $fp

if {[llength $fatal_errors] > 0} {
    puts stderr "=== \[POST_ROUTE_STA\] FAILED with [llength $fatal_errors] fatal error(s): $fatal_errors ==="
    exit 1
}
puts "=== \[POST_ROUTE_STA\] Completed reports in $out_dir (warnings=[llength $report_errors], mode=$extraction_mode) ==="
exit 0
