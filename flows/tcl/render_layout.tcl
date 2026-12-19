# SPDX-License-Identifier: MIT
# Headless OpenROAD GUI image capture script (invoke with: xvfb-run -a openroad -gui -exit render_layout.tcl)
# Captures high-resolution PNG snapshots of the real implemented chip layout and heatmaps.
#
# Expected env vars:
#   ODB_FILE : path to 6_final.odb (or stage odb)
#   OUT_DIR  : directory to save PNG images
#   TAG      : filename prefix (e.g., baseline, optimized, alu8)

set out_dir $::env(OUT_DIR)
set tag     $::env(TAG)
file mkdir $out_dir

puts "=== \[RENDER\] Loading $::env(ODB_FILE) ==="
read_db $::env(ODB_FILE)

# Full layout (all layers)
catch {
    save_image -width 1200 [file join $out_dir "${tag}_layout_full.png"]
}

# Placement density heatmap (if supported in this OpenROAD build)
catch {
    gui::set_heatmap Placement 1
    save_image -width 1200 [file join $out_dir "${tag}_placement_density.png"]
    gui::set_heatmap Placement 0
}

# Routing congestion heatmap (if supported in this OpenROAD build)
catch {
    gui::set_heatmap Routing 1
    save_image -width 1200 [file join $out_dir "${tag}_routing_congestion.png"]
    gui::set_heatmap Routing 0
}

# Power density heatmap (if supported)
catch {
    gui::set_heatmap Power 1
    save_image -width 1200 [file join $out_dir "${tag}_power_density.png"]
    gui::set_heatmap Power 0
}

puts "=== \[RENDER\] Saved layout snapshots to $out_dir ==="
exit
