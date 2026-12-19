# SPDX-License-Identifier: MIT
# Targeted post-CTS/post-route Engineering Change Order (ECO) timing repair script
# Demonstrates direct OpenROAD Tcl resizer automation (buffer insertion, gate sizing,
# pin swapping, and setup/hold slack recovery).

proc run_targeted_eco {setup_margin hold_margin tns_pct} {
    puts "=== \[ECO\] Starting targeted timing repair (setup_margin=$setup_margin, hold_margin=$hold_margin, tns_pct=$tns_pct) ==="

    set_propagated_clock [all_clocks]
    estimate_parasitics -placement

    puts "--- Before ECO ---"
    report_wns -max -digits 4
    report_tns -max -digits 4
    report_wns -min -digits 4
    report_tns -min -digits 4

    # Fix max slew / max cap / max fanout violations first
    repair_design

    # Recover setup violations on top worst endpoints
    repair_timing -setup -setup_margin $setup_margin -repair_tns $tns_pct

    # Recover hold violations without degrading setup margin
    repair_timing -hold -hold_margin $hold_margin -setup_margin $setup_margin -repair_tns 100

    # Legalize cells after buffer insertion & sizing
    detailed_placement
    check_placement -verbose

    puts "--- After ECO ---"
    report_wns -max -digits 4
    report_tns -max -digits 4
    report_wns -min -digits 4
    report_tns -min -digits 4
    puts "=== \[ECO\] Completed targeted timing repair ==="
}
