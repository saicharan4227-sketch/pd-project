# SPDX-License-Identifier: MIT
# SiliconClosure Studio v4.0 — Lightweight OpenDB geometry & stage summary exporter
# Used for intermediate stages (floorplan, place, cts, grt, route) to export REAL
# die/core bounding boxes and placed cell coordinates without claiming post-route
# SPEF signoff timing.

set out_dir $::env(OUT_DIR)
set stage   $::env(STAGE)
file mkdir $out_dir

if {[info exists ::env(LIB_FILES)] && $::env(LIB_FILES) ne ""} {
    foreach lib $::env(LIB_FILES) {
        if {[file exists $lib]} {
            read_liberty $lib
        }
    }
}

if {![info exists ::env(ODB_FILE)] || ![file exists $::env(ODB_FILE)]} {
    puts stderr "ERROR: ODB_FILE missing: $::env(ODB_FILE)"
    exit 1
}
read_db $::env(ODB_FILE)

if {[info exists ::env(SDC_FILE)] && $::env(SDC_FILE) ne "" && [file exists $::env(SDC_FILE)]} {
    read_sdc $::env(SDC_FILE)
}

set summary_rpt [file join $out_dir "stage_summary.rpt"]
set fp [open $summary_rpt w]
puts $fp "=== STAGE ==="
puts $fp $stage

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

puts $fp "=== DIE_AREA_UM2 ==="
puts $fp [format "%.2f" $die_um2]
puts $fp "=== DIE_BBOX_UM ==="
puts $fp [format "%.3f %.3f %.3f %.3f" $die_xmin $die_ymin $die_xmax $die_ymax]
puts $fp "=== CORE_BBOX_UM ==="
puts $fp [format "%.3f %.3f %.3f %.3f" $core_xmin $core_ymin $core_xmax $core_ymax]
puts $fp "=== CORE_AREA_UM2 ==="
puts $fp [format "%.2f" $core_um2]

set coords_csv [file join $out_dir "cell_coords.csv"]
set cfp [open $coords_csv w]
puts $cfp "name,master,x_um,y_um,w_um,h_um,orient,is_ff,is_physical"
set placed_count 0
set logic_cells 0
set ff_cells 0
set std_area 0.0
foreach inst [$block getInsts] {
    set master [$inst getMaster]
    set mname [$master getName]
    set is_phys 0
    if {[string match "*fill*" $mname] || [string match "*decap*" $mname] || [string match "*tap*" $mname] || [string match "*endcap*" $mname]} {
        set is_phys 1
    }
    set mw [expr {double([$master getWidth]) / $dbu}]
    set mh [expr {double([$master getHeight]) / $dbu}]
    set is_ff 0
    if {!$is_phys} {
        incr logic_cells
        set std_area [expr {$std_area + $mw * $mh}]
        if {[string match "*__df*" $mname] || [string match "*DFF*" $mname]} {
            incr ff_cells
            set is_ff 1
        }
        set pst [$inst getPlacementStatus]
        if {$pst eq "PLACED" || $pst eq "FIRM" || $pst eq "LOCKED" || $pst eq "COVER"} {
            set loc [$inst getLocation]
            set ix [expr {double([lindex $loc 0]) / $dbu}]
            set iy [expr {double([lindex $loc 1]) / $dbu}]
            set orient [$inst getOrient]
            puts $cfp "[$inst getName],$mname,[format %.3f $ix],[format %.3f $iy],[format %.3f $mw],[format %.3f $mh],$orient,$is_ff,$is_phys"
            incr placed_count
        }
    }
}
close $cfp
set util_pct [expr {$core_um2 > 0 ? 100.0 * $std_area / $core_um2 : 0.0}]
puts $fp "=== STD_CELL_AREA_UM2 ==="
puts $fp [format "%.2f" $std_area]
puts $fp "=== UTILIZATION_PCT ==="
puts $fp [format "%.2f" $util_pct]
puts $fp "=== LOGIC_CELL_COUNT ==="
puts $fp $logic_cells
puts $fp "=== FLIP_FLOP_COUNT ==="
puts $fp $ff_cells
puts $fp "=== PLACED_CELL_COUNT ==="
puts $fp $placed_count
close $fp
puts "=== \[STAGE_EXPORT\] stage=$stage die_um2=$die_um2 core_um2=$core_um2 cells=$logic_cells placed=$placed_count ==="
exit 0
