# SPDX-License-Identifier: MIT
# SiliconClosure Studio v4.0 — Post-CTS / Post-Route ECO wrapper with immutable
# checkpointing, explicit Liberty/SDC/SPEF loading, 2% default area policy,
# placement legality check, and strict non-regression rollback.

proc run_eco_with_rollback {pre_odb out_odb lib_files sdc_file spef_file setup_margin hold_margin tns_pct {max_area_growth_pct 2.0}} {
    if {![file exists $pre_odb]} {
        error "ECO checkpoint missing: $pre_odb"
    }
    foreach lib $lib_files {
        if {[file exists $lib]} {
            read_liberty $lib
        } else {
            error "ECO liberty file missing: $lib"
        }
    }
    read_db $pre_odb
    if {$sdc_file ne "" && [file exists $sdc_file]} {
        read_sdc $sdc_file
    } else {
        error "ECO SDC file missing: $sdc_file"
    }

    set_propagated_clock [all_clocks]
    if {$spef_file ne "" && [file exists $spef_file]} {
        read_spef $spef_file
        puts "=== \[ECO\] Timing mode: POST_ROUTE_SPEF ==="
    } else {
        estimate_parasitics -placement
        puts "=== \[ECO\] WARN: Timing mode: PRE_ROUTE_ESTIMATED (no SPEF) ==="
    }

    set block [ord::get_db_block]
    set area_before 0.0
    foreach inst [$block getInsts] {
        set m [$inst getMaster]
        set mn [$m getName]
        if {[string match "*fill*" $mn] || [string match "*decap*" $mn] || [string match "*tap*" $mn] || [string match "*endcap*" $mn]} {
            continue
        }
        set area_before [expr {$area_before + double([$m getWidth]) * double([$m getHeight])}]
    }

    set wns_before [sta::worst_slack -max]
    set hold_before [sta::worst_slack -min]
    puts "=== \[ECO\] Before: WNS_setup=$wns_before WNS_hold=$hold_before area_dbu2=$area_before ==="

    if {[catch {
        repair_timing -setup -setup_margin $setup_margin -repair_tns $tns_pct
        repair_timing -hold -hold_margin $hold_margin -setup_margin $setup_margin -repair_tns 100
        detailed_placement
    } eco_err]} {
        puts "=== \[ECO\] ROLLBACK: ECO execution failed ($eco_err) ==="
        file copy -force $pre_odb $out_odb
        return "rollback_error"
    }

    if {[catch {check_placement -verbose} chk_err]} {
        puts "=== \[ECO\] ROLLBACK: check_placement failed ($chk_err) ==="
        file copy -force $pre_odb $out_odb
        return "rollback_illegal"
    }

    set area_after 0.0
    foreach inst [$block getInsts] {
        set m [$inst getMaster]
        set mn [$m getName]
        if {[string match "*fill*" $mn] || [string match "*decap*" $mn] || [string match "*tap*" $mn] || [string match "*endcap*" $mn]} {
            continue
        }
        set area_after [expr {$area_after + double([$m getWidth]) * double([$m getHeight])}]
    }
    set area_limit [expr {$area_before * (1.0 + $max_area_growth_pct / 100.0)}]
    if {$area_before > 0.0 && $area_after > $area_limit} {
        puts "=== \[ECO\] ROLLBACK: area exceeded +${max_area_growth_pct}% budget ==="
        file copy -force $pre_odb $out_odb
        return "rollback_area"
    }

    set wns_after [sta::worst_slack -max]
    set hold_after [sta::worst_slack -min]
    puts "=== \[ECO\] After:  WNS_setup=$wns_after WNS_hold=$hold_after area_dbu2=$area_after ==="

    if {$wns_after < $wns_before || ($hold_before >= 0.0 && $hold_after < 0.0) || ($hold_after < 0.0 && $hold_after < $hold_before)} {
        puts "=== \[ECO\] ROLLBACK: timing regressed or introduced hold violation ==="
        file copy -force $pre_odb $out_odb
        return "rollback_regression"
    }

    write_db $out_odb
    return "accepted"
}
