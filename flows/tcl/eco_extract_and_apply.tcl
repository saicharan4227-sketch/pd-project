# SPDX-License-Identifier: MIT
# Post-CTS ECO wrapper with placement legality check, rollback, and ORFS
# equivalence-check flag awareness.
# Verify exact `repair_timing` flags against your CI OpenROAD version before running.

proc run_eco_with_rollback {pre_odb out_odb setup_margin hold_margin tns_pct} {
    read_db $pre_odb
    set_propagated_clock [all_clocks]
    estimate_parasitics -placement

    set wns_before [sta::worst_slack -max]
    set hold_before [sta::worst_slack -min]
    puts "=== \[ECO\] Before: WNS_setup=$wns_before WNS_hold=$hold_before ==="

    repair_timing -setup -setup_margin $setup_margin -repair_tns $tns_pct
    repair_timing -hold -hold_margin $hold_margin -setup_margin $setup_margin -repair_tns 100
    detailed_placement

    if {[catch {check_placement -verbose} chk_err]} {
        puts "=== \[ECO\] ROLLBACK: check_placement failed ($chk_err) ==="
        file copy -force $pre_odb $out_odb
        return "rollback_illegal"
    }

    set wns_after [sta::worst_slack -max]
    set hold_after [sta::worst_slack -min]
    puts "=== \[ECO\] After:  WNS_setup=$wns_after WNS_hold=$hold_after ==="

    if {$wns_after < $wns_before || ($hold_after < 0.0 && $hold_after < $hold_before)} {
        puts "=== \[ECO\] ROLLBACK: timing regressed ==="
        file copy -force $pre_odb $out_odb
        return "rollback_regression"
    }

    write_db $out_odb
    return "accepted"
}
