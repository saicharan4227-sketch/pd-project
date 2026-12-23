# SPDX-License-Identifier: MIT
# SiliconClosure Studio v4.0 — Headless OpenROAD GUI snapshot script.
# Logs every failure explicitly and exits non-zero if the primary full layout fails.

set out_dir $::env(OUT_DIR)
set tag     $::env(TAG)
file mkdir $out_dir

if {![info exists ::env(ODB_FILE)] || ![file exists $::env(ODB_FILE)]} {
    puts stderr "=== \[RENDER\] ERROR: ODB_FILE missing: $::env(ODB_FILE) ==="
    exit 1
}

puts "=== \[RENDER\] Loading $::env(ODB_FILE) ==="
read_db $::env(ODB_FILE)

if {[catch {
    save_image -width 1200 [file join $out_dir "${tag}_layout_full.png"]
} err]} {
    puts stderr "=== \[RENDER\] ERROR: full layout save_image failed: $err ==="
    exit 1
}

foreach {hm suffix} {Placement placement_density Routing routing_congestion Power power_density} {
    if {[catch {
        gui::set_heatmap $hm rebuild
        gui::set_display_controls "Heat Maps/$hm" visible true
        save_image -width 1200 [file join $out_dir "${tag}_${suffix}.png"]
        gui::set_display_controls "Heat Maps/$hm" visible false
    } err]} {
        puts "=== \[RENDER\] WARN: heatmap '$hm' unavailable in this OpenROAD build: $err ==="
    }
}

puts "=== \[RENDER\] Saved layout snapshots to $out_dir ==="
exit 0
