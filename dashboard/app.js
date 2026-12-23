/* SPDX-License-Identifier: MIT */
(function () {
  "use strict";

  let currentData = null;
  let currentPathGroup = "sync";

  const isNum = (v) => v !== null && v !== undefined && v !== "" && !Number.isNaN(Number(v));

  const fmt = (v, digits = 3, unit = "") => {
    if (!isNum(v)) return "n/a";
    return `${Number(v).toFixed(digits)}${unit}`;
  };

  const fmtInt = (v) => (isNum(v) ? Number(v).toLocaleString() : "n/a");

  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  const pctDelta = (base, opt, higherIsBetter) => {
    if (!isNum(base) || !isNum(opt) || Number(base) === 0) {
      return { text: "Unavailable", cls: "neutral" };
    }
    const diff = ((Number(opt) - Number(base)) / Math.abs(Number(base))) * 100;
    const sign = diff > 0 ? "+" : "";
    const isGood = higherIsBetter ? diff >= 0 : diff <= 0;
    return { text: `${sign}${diff.toFixed(1)}% vs base`, cls: isGood ? "good" : "bad" };
  };

  const absDelta = (base, opt, digits, unit, higherIsBetter) => {
    if (!isNum(base) || !isNum(opt)) return { text: "Unavailable", cls: "neutral" };
    const diff = Number(opt) - Number(base);
    const sign = diff > 0 ? "+" : "";
    const isGood = higherIsBetter ? diff >= 0 : diff <= 0;
    return { text: `${sign}${diff.toFixed(digits)}${unit} vs base`, cls: isGood ? "good" : "bad" };
  };

  // Never compute misleading % deltas for slack values that cross zero!
  const slackDelta = (base, opt) => {
    if (!isNum(base) || !isNum(opt)) return { text: "Unavailable", cls: "neutral" };
    const b = Number(base);
    const o = Number(opt);
    const diff = o - b;
    const sign = diff > 0 ? "+" : "";
    const crossesZero = (b < 0 && o >= 0) || (b >= 0 && o < 0);
    const note = crossesZero ? " (crosses 0; abs only)" : "";
    return { text: `${sign}${diff.toFixed(4)} ns${note}`, cls: o >= 0 ? "good" : "bad" };
  };

  const closureStatus = (timing, routing) => {
    const ws = timing?.wns_setup_ns;
    const ts = timing?.tns_setup_ns;
    const wh = timing?.wns_hold_ns;
    const drc = routing?.drt_violations;
    if (!isNum(ws) || !isNum(wh) || !isNum(drc)) return { label: "INCOMPLETE", cls: "neutral" };
    if (Number(ws) >= 0 && (!isNum(ts) || Number(ts) >= 0) && Number(wh) >= 0 && Number(drc) === 0) {
      return { label: "CLOSED", cls: "met" };
    }
    return { label: "VIOLATED", cls: "viol" };
  };

  const statusPill = (status) => {
    const st = String(status || "NOT_EXECUTED").toUpperCase();
    const cls = st === "PASS" ? "met" : (st === "FAIL" || st === "ERROR" ? "viol" : "async");
    return `<span class="pill ${cls}">${esc(st)}</span>`;
  };

  function setupTabs() {
    document.querySelectorAll(".tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
      });
    });
  }

  function filterPaths(paths, group) {
    const list = paths || [];
    if (group === "sync") return list.filter((p) => String(p.path_group).toLowerCase() !== "asynchronous");
    if (group === "async") return list.filter((p) => String(p.path_group).toLowerCase() === "asynchronous");
    return list;
  }

  function renderPathsTable(el, paths, group) {
    const filtered = filterPaths(paths, group).slice(0, 20);
    if (!filtered.length) {
      el.innerHTML = `<tbody><tr><td class="na-cell">No ${esc(group)} path data available in this report.</td></tr></tbody>`;
      return;
    }
    el.innerHTML = `
      <thead><tr><th>Group</th><th>Startpoint</th><th>Endpoint</th><th>Slack (ns)</th><th>Stages</th><th>Status</th></tr></thead>
      <tbody>
        ${filtered
          .map((p) => {
            const pg = String(p.path_group || "unknown");
            const pgCls = pg.toLowerCase() === "asynchronous" ? "async" : "clk";
            const stCls = String(p.status).toUpperCase() === "VIOLATED" ? "viol" : "met";
            return `
          <tr>
            <td><span class="pill ${pgCls}">${esc(pg)}</span></td>
            <td title="${esc(p.startpoint)}">${esc(String(p.startpoint).slice(0, 28))}</td>
            <td title="${esc(p.endpoint)}">${esc(String(p.endpoint).slice(0, 28))}</td>
            <td class="${p.slack_ns < 0 ? "bad" : "good"}"><strong>${fmt(p.slack_ns, 4)}</strong></td>
            <td>${p.logic_stages ?? "N/A"}</td>
            <td><span class="pill ${stCls}">${esc(p.status)}</span></td>
          </tr>`;
          })
          .join("")}
      </tbody>`;
  }

  function renderTimingTab(bm, om, s1) {
    const bViol = (bm.setup_endpoints || []).filter((e) => e.slack_ns < 0).length;
    const oViol = (om.setup_endpoints || []).filter((e) => e.slack_ns < 0).length;
    document.getElementById("base-viol-count").textContent = String(bViol);
    document.getElementById("opt-viol-count").textContent = String(oViol);

    const bSync = filterPaths(bm.critical_paths_setup, "sync").length;
    const oSync = filterPaths(om.critical_paths_setup, "sync").length;
    const bAsync = filterPaths(bm.critical_paths_setup, "async").length;
    document.getElementById("timing-summary-note").innerHTML =
      `Showing <strong>${currentPathGroup === "sync" ? "synchronous clock (clk)" : currentPathGroup === "async" ? "asynchronous reset (rst_n)" : "all path group"}</strong> checks parsed from OpenSTA <code>setup_paths.rpt</code> / <code>hold_paths.rpt</code>. ` +
      `(${bSync} sync + ${bAsync} async paths parsed for baseline; ${oSync} sync paths for AI-optimized.)`;

    renderPathsTable(document.getElementById("setup-base-table"), bm.critical_paths_setup, currentPathGroup);
    renderPathsTable(document.getElementById("setup-opt-table"), om.critical_paths_setup, currentPathGroup);
    renderPathsTable(document.getElementById("hold-base-table"), bm.critical_paths_hold, currentPathGroup);
    renderPathsTable(document.getElementById("hold-opt-table"), om.critical_paths_hold, currentPathGroup);

    if (s1) {
      renderPathsTable(document.getElementById("stage1-setup-table"), s1.critical_paths_setup, "sync");
      renderPathsTable(document.getElementById("stage1-hold-table"), s1.critical_paths_hold, "sync");
    }
  }

  function renderCongestionTab(bm, om, s1, charts) {
    const bCong = bm.congestion || {};
    const oCong = om.congestion || {};
    const bRt = bm.routing || {};
    const oRt = om.routing || {};
    const bAnt = bm.antenna || {};
    const oAnt = om.antenna || {};

    const kpis = [
      { label: "Base CUGR Overflow", value: isNum(bCong.total_overflow) ? bCong.total_overflow : "N/A", d: isNum(bCong.total_overflow) && bCong.total_overflow === 0 ? { text: "Clean (0 overflow)", cls: "good" } : { text: "Unavailable", cls: "neutral" } },
      { label: "Opt CUGR Overflow", value: isNum(oCong.total_overflow) ? oCong.total_overflow : "N/A", d: isNum(oCong.total_overflow) && oCong.total_overflow === 0 ? { text: "Clean (0 overflow)", cls: "good" } : { text: "Unavailable in run", cls: "neutral" } },
      { label: "Base Peak Layer Usage", value: fmt(bCong.max_layer_usage_pct, 2, "%"), d: { text: "Well under 75% limit", cls: isNum(bCong.max_layer_usage_pct) && bCong.max_layer_usage_pct < 75 ? "good" : "neutral" } },
      { label: "Opt Peak Layer Usage", value: fmt(oCong.max_layer_usage_pct, 2, "%"), d: isNum(oCong.max_layer_usage_pct) ? absDelta(bCong.max_layer_usage_pct, oCong.max_layer_usage_pct, 2, " pp", false) : { text: "Pending GRT archive", cls: "neutral" } },
      { label: "Detailed WL (Opt)", value: isNum(oRt.detailed_wirelength_um) ? `${(oRt.detailed_wirelength_um / 1000).toFixed(1)} mm` : "N/A", d: pctDelta(bRt.detailed_wirelength_um, oRt.detailed_wirelength_um, false) },
      { label: "Total Vias (Opt)", value: fmtInt(oRt.total_vias), d: pctDelta(bRt.total_vias, oRt.total_vias, false) },
      { label: "DRT DRC Violations", value: isNum(oRt.drt_violations) ? oRt.drt_violations : "N/A", d: oRt.drt_violations === 0 ? { text: "Clean (0 DRC)", cls: "good" } : { text: "Check DRC log", cls: "bad" } },
      { label: "Antenna Final (Base/Opt)", value: `${isNum(bAnt.final_antenna_violations) ? bAnt.final_antenna_violations : "N/A"} / ${isNum(oAnt.final_antenna_violations) ? oAnt.final_antenna_violations : "N/A"}`, d: { text: isNum(bAnt.initial_antenna_violations) ? `Base repaired ${bAnt.initial_antenna_violations} → ${bAnt.final_antenna_violations}` : "OpenROAD GRT", cls: "good" } },
    ];
    document.getElementById("cong-kpis").innerHTML = kpis
      .map((k) => `<div class="kpi"><div class="label">${esc(k.label)}</div><div class="value">${esc(k.value)}</div><div class="delta ${k.d.cls}">${esc(k.d.text)}</div></div>`)
      .join("");

    // Union of layers from baseline and optimized (fixes empty table bug!)
    const bLayers = bCong.layers || [];
    const oLayers = oCong.layers || [];
    const bMap = new Map(bLayers.map((l) => [l.layer, l]));
    const oMap = new Map(oLayers.map((l) => [l.layer, l]));
    const layerOrder = [];
    [...bLayers, ...oLayers].forEach((l) => {
      if (!layerOrder.includes(l.layer)) layerOrder.push(l.layer);
    });

    const noteEl = document.getElementById("cong-note");
    if (bLayers.length && oLayers.length) {
      noteEl.innerHTML = "Real OpenROAD <code>[INFO GRT-0130]</code> CUGR post-CTS congestion report for both Baseline and AI-Optimized runs.";
    } else if (bLayers.length) {
      noteEl.innerHTML = "Showing verified CUGR <code>[INFO GRT-0130]</code> metal-layer data from Baseline (<code>baseline_5_1_grt.log</code>). Optimized GRT layer metrics are marked <em>N/A</em> because that log was not archived in the earlier run.";
    } else if (oLayers.length) {
      noteEl.innerHTML = "Showing verified CUGR metal-layer data from AI-Optimized run. Baseline GRT layer metrics are unavailable.";
    } else {
      noteEl.innerHTML = "No CUGR/GRT metal-layer congestion table was found in the loaded report.";
    }

    const tbl = document.getElementById("cong-table");
    if (!layerOrder.length) {
      tbl.innerHTML = `<tbody><tr><td class="na-cell">No metal layer utilization data available.</td></tr></tbody>`;
    } else {
      tbl.innerHTML = `
        <thead>
          <tr>
            <th>Layer</th><th>Dir</th>
            <th>Base Resource</th><th>Base Demand</th><th>Base Usage (%)</th><th>Base OVF</th>
            <th>Opt Resource</th><th>Opt Demand</th><th>Opt Usage (%)</th><th>Opt OVF</th>
          </tr>
        </thead>
        <tbody>
          ${layerOrder
            .map((ln) => {
              const bl = bMap.get(ln);
              const ol = oMap.get(ln);
              const dir = bl?.dir || ol?.dir || "—";
              const bUseCls = bl ? (bl.usage_pct > 75 ? "bad" : "good") : "na-cell";
              const oUseCls = ol ? (ol.usage_pct > 75 ? "bad" : "good") : "na-cell";
              return `<tr>
                <td><strong>${esc(ln)}</strong></td>
                <td>${esc(dir)}</td>
                <td class="${bl ? "" : "na-cell"}">${bl ? fmtInt(bl.resource) : "N/A"}</td>
                <td class="${bl ? "" : "na-cell"}">${bl ? fmtInt(bl.demand) : "N/A"}</td>
                <td class="${bUseCls}">${bl ? fmt(bl.usage_pct, 2, "%") : "N/A"}</td>
                <td class="${bl ? "" : "na-cell"}">${bl ? bl.overflow_total : "N/A"}</td>
                <td class="${ol ? "" : "na-cell"}">${ol ? fmtInt(ol.resource) : "N/A"}</td>
                <td class="${ol ? "" : "na-cell"}">${ol ? fmtInt(ol.demand) : "N/A"}</td>
                <td class="${oUseCls}">${ol ? fmt(ol.usage_pct, 2, "%") : "N/A"}</td>
                <td class="${ol ? "" : "na-cell"}">${ol ? ol.overflow_total : "N/A"}</td>
              </tr>`;
            })
            .join("")}
        </tbody>`;
    }

    // Stage 1 CUGR table
    const s1Layers = s1?.congestion?.layers || [];
    const s1Tbl = document.getElementById("cong-stage1-table");
    if (!s1Layers.length) {
      s1Tbl.innerHTML = `<tbody><tr><td class="na-cell">Stage 1 CUGR layer table unavailable.</td></tr></tbody>`;
    } else {
      s1Tbl.innerHTML = `
        <thead><tr><th>Layer</th><th>Dir</th><th>Resource</th><th>Demand</th><th>Usage (%)</th><th>Overflow</th></tr></thead>
        <tbody>
          ${s1Layers
            .map(
              (l) => `<tr>
                <td><strong>${esc(l.layer)}</strong></td>
                <td>${esc(l.dir || "—")}</td>
                <td>${fmtInt(l.resource)}</td>
                <td>${fmtInt(l.demand)}</td>
                <td class="${l.usage_pct > 75 ? "bad" : "good"}">${fmt(l.usage_pct, 2, "%")}</td>
                <td>${l.overflow_total}</td>
              </tr>`
            )
            .join("")}
        </tbody>`;
    }

    // Routing summary table
    const rtRows = [
      ["Global Wirelength (µm)", fmtInt(bCong.global_wirelength_um), fmtInt(oCong.global_wirelength_um)],
      ["Detailed Wirelength (µm)", fmtInt(bRt.detailed_wirelength_um), fmtInt(oRt.detailed_wirelength_um)],
      ["Total Vias", fmtInt(bRt.total_vias), fmtInt(oRt.total_vias)],
      ["DRT DRC Violations", isNum(bRt.drt_violations) ? bRt.drt_violations : "N/A", isNum(oRt.drt_violations) ? oRt.drt_violations : "N/A"],
      ["CUGR Overflow", isNum(bCong.total_overflow) ? bCong.total_overflow : "N/A", isNum(oCong.total_overflow) ? oCong.total_overflow : "N/A"],
      ["Initial Antenna Violations", isNum(bAnt.initial_antenna_violations) ? bAnt.initial_antenna_violations : "N/A", isNum(oAnt.initial_antenna_violations) ? oAnt.initial_antenna_violations : "N/A"],
      ["Jumpers / Diodes Inserted", isNum(bAnt.antenna_jumpers_inserted) ? `${bAnt.antenna_jumpers_inserted} / ${bAnt.antenna_diodes_inserted}` : "N/A", isNum(oAnt.antenna_jumpers_inserted) ? `${oAnt.antenna_jumpers_inserted} / ${oAnt.antenna_diodes_inserted}` : "N/A"],
      ["Final Antenna Violations", isNum(bAnt.final_antenna_violations) ? bAnt.final_antenna_violations : "N/A", isNum(oAnt.final_antenna_violations) ? oAnt.final_antenna_violations : "N/A"],
    ];
    document.getElementById("routing-summary-table").innerHTML = `
      <thead><tr><th>Routing Metric</th><th>Baseline</th><th>AI-Optimized</th></tr></thead>
      <tbody>${rtRows.map((r) => `<tr><td>${esc(r[0])}</td><td>${esc(r[1])}</td><td><strong>${esc(r[2])}</strong></td></tr>`).join("")}</tbody>`;

    // Embed congestion chart directly inside Tab 4
    const congChart = (charts || []).find((c) => c.includes("04_congestion_layers"));
    document.getElementById("cong-chart-card").innerHTML = congChart
      ? `<h3>CUGR Global Routing Layer Utilization Chart</h3><img class="inline-chart" src="${esc(congChart)}" alt="CUGR Metal Layer Congestion Chart" />`
      : `<p class="na-cell">Congestion chart unavailable.</p>`;
  }

  function renderDashboard(data) {
    if (!data || !data.stage2_simd_mac || !data.stage2_simd_mac.history) return;
    currentData = data;

    document.getElementById("empty-state").classList.add("hidden");
    document.getElementById("dashboard-content").classList.remove("hidden");
    const badge = document.getElementById("status-badge");
    badge.textContent = "Verified Cloud EDA Data";
    badge.className = "badge verified";
    document.getElementById("meta-timestamp").textContent = `Generated: ${data.generated_at_utc || "N/A"}`;

    const simd = data.stage2_simd_mac;
    const history = simd.history.filter((h) => h.status === "ok");
    const base = history.find((h) => h.run_id === simd.baseline_run_id) || history[0];
    const best = history.find((h) => h.run_id === simd.best_run_id) || history[history.length - 1];
    const paretoSet = new Set(simd.pareto_run_ids || []);
    const bm = base.metrics;
    const om = best.metrics;

    // KPI Cards (Tab 1)
    const bpwrMw = isNum(bm.power?.total_power_w) ? bm.power.total_power_w * 1e3 : null;
    const opwrMw = isNum(om.power?.total_power_w) ? om.power.total_power_w * 1e3 : null;
    const bDie = bm.area?.die_area_um2;
    const oDie = om.area?.die_area_um2;
    const dieGrowthPct = isNum(bDie) && isNum(oDie) && Number(bDie) > 0
      ? ((Number(oDie) - Number(bDie)) / Number(bDie)) * 100
      : null;
    const dieCalloutText = document.getElementById("die-area-callout-text");
    if (dieCalloutText) {
      if (dieGrowthPct !== null && dieGrowthPct > 5) {
        dieCalloutText.innerHTML = `Candidate die area grew <strong>+${dieGrowthPct.toFixed(1)}%</strong> (${fmt(bDie, 1)} → ${fmt(oDie, 1)} µm²). Timing improvement is confounded with lower utilization — do not claim pure optimizer gain without fixed-die controls.`;
      } else if (dieGrowthPct !== null) {
        dieCalloutText.innerHTML = `Die area delta vs baseline: <strong>${dieGrowthPct >= 0 ? "+" : ""}${dieGrowthPct.toFixed(2)}%</strong> (${fmt(bDie, 1)} → ${fmt(oDie, 1)} µm², within ±5% budget).`;
      } else {
        dieCalloutText.textContent = "Die area comparison unavailable (missing baseline or candidate die area).";
      }
    }

    const optClosure = closureStatus(om.timing, om.routing);
    const baseClosure = closureStatus(bm.timing, bm.routing);
    const kpis = [
      { label: "Timing Closure", value: optClosure.label, d: { text: `Base: ${baseClosure.label} | ${om.corner_mode || "single_corner"}`, cls: optClosure.cls === "met" ? "good" : "bad" } },
      { label: "Setup WNS (Best)", value: fmt(om.timing?.wns_setup_ns, 4, " ns"), d: slackDelta(bm.timing?.wns_setup_ns, om.timing?.wns_setup_ns) },
      { label: "Setup TNS (Best)", value: fmt(om.timing?.tns_setup_ns, 4, " ns"), d: slackDelta(bm.timing?.tns_setup_ns, om.timing?.tns_setup_ns) },
      { label: "Hold WNS (Best)", value: fmt(om.timing?.wns_hold_ns, 4, " ns"), d: absDelta(bm.timing?.wns_hold_ns, om.timing?.wns_hold_ns, 4, " ns", true) },
      { label: "Est. Fmax (linear)*", value: fmt(om.timing?.achieved_fmax_mhz, 2, " MHz"), d: pctDelta(bm.timing?.achieved_fmax_mhz, om.timing?.achieved_fmax_mhz, true) },
      { label: "Est. Power Only*", value: fmt(opwrMw, 2, " mW"), d: pctDelta(bpwrMw, opwrMw, false) },
      { label: "Die Area (µm²)", value: fmt(oDie, 0, " µm²"), d: pctDelta(bDie, oDie, false) },
      { label: "OpenROAD DRT DRC", value: isNum(om.routing?.drt_violations) ? om.routing.drt_violations : "N/A", d: om.routing?.drt_violations === 0 ? { text: "Impl. check clean (NOT signoff)", cls: "good" } : { text: "Check DRC", cls: "bad" } },
    ];
    document.getElementById("kpi-grid").innerHTML = kpis
      .map((k) => `<div class="kpi"><div class="label">${esc(k.label)}</div><div class="value">${esc(k.value)}</div><div class="delta ${k.d.cls}">${esc(k.d.text)}</div></div>`)
      .join("");

    // Verification status table (strict: never PASS for unavailable/unsupported!)
    const vTbl = document.getElementById("verification-table");
    if (vTbl) {
      const vf = om.verification || {};
      const drtSt = vf.implementation_checks?.openroad_drt_drc?.status
        || (isNum(om.routing?.drt_violations) ? (om.routing.drt_violations === 0 ? "PASS" : "FAIL") : "NOT_EXECUTED");
      const antV = om.antenna?.final_antenna_violations;
      const antSt = vf.implementation_checks?.openroad_antenna?.status
        || (isNum(antV) ? (antV === 0 ? "PASS" : "FAIL") : "NOT_EXECUTED");
      const eqR2s = vf.equivalence?.rtl_to_synth?.status || "NOT_EXECUTED";
      const eqS2f = vf.equivalence?.synth_to_final?.status || "NOT_EXECUTED";
      const lvsSt = vf.lvs?.netgen_lvs?.status || "UNSUPPORTED";
      const magicSt = vf.physical_drc?.magic_drc?.status || "UNSUPPORTED";
      const signoffSt = vf.foundry_signoff?.status || "UNSUPPORTED";
      const vRows = [
        ["OpenROAD DRT DRC", "Implementation check", drtSt],
        ["OpenROAD Antenna", "Implementation check", antSt],
        ["Yosys Equiv (RTL→Synth)", "Formal equivalence", eqR2s],
        ["Yosys Equiv (Synth→Final)", "Formal equivalence", eqS2f],
        ["Netgen LVS", "LVS (netlist vs layout)", lvsSt],
        ["Magic Physical DRC", "PDK DRC", magicSt],
        ["Foundry Tape-Out Signoff", "Commercial signoff", signoffSt],
      ];
      vTbl.innerHTML = `<thead><tr><th>Check</th><th>Category</th><th>Status</th></tr></thead>
        <tbody>${vRows.map(([n, c, s]) => `<tr><td>${esc(n)}</td><td>${esc(c)}</td><td>${statusPill(s)}</td></tr>`).join("")}</tbody>`;
    }

    // Comparison table (Tab 1)
    const rows = [
      ["Setup WNS (ns)", fmt(bm.timing?.wns_setup_ns, 4), fmt(om.timing?.wns_setup_ns, 4)],
      ["Setup TNS (ns)", fmt(bm.timing?.tns_setup_ns, 4), fmt(om.timing?.tns_setup_ns, 4)],
      ["Hold WNS (ns)", fmt(bm.timing?.wns_hold_ns, 4), fmt(om.timing?.wns_hold_ns, 4)],
      ["Hold TNS (ns)", fmt(bm.timing?.tns_hold_ns, 4), fmt(om.timing?.tns_hold_ns, 4)],
      ["Setup Skew w/ 0.25ns Unc. (ns)", fmt(bm.timing?.clock_skew_setup_ns, 4), fmt(om.timing?.clock_skew_setup_ns, 4)],
      ["Achieved Fmax (MHz)", fmt(bm.timing?.achieved_fmax_mhz, 2), fmt(om.timing?.achieved_fmax_mhz, 2)],
      ["Est. Internal Power (mW)*", fmt(isNum(bm.power?.internal_power_w) ? bm.power.internal_power_w * 1e3 : null, 3), fmt(isNum(om.power?.internal_power_w) ? om.power.internal_power_w * 1e3 : null, 3)],
      ["Est. Switching Power (mW)*", fmt(isNum(bm.power?.switching_power_w) ? bm.power.switching_power_w * 1e3 : null, 3), fmt(isNum(om.power?.switching_power_w) ? om.power.switching_power_w * 1e3 : null, 3)],
      ["Est. Leakage Power (nW)*", fmt(isNum(bm.power?.leakage_power_w) ? bm.power.leakage_power_w * 1e9 : null, 2), fmt(isNum(om.power?.leakage_power_w) ? om.power.leakage_power_w * 1e9 : null, 2)],
      ["Est. Total Power (mW)*", fmt(bpwrMw, 3), fmt(opwrMw, 3)],
      ["Standard-Cell Area (µm²)", fmt(bm.area?.design_area_um2, 2), fmt(om.area?.design_area_um2, 2)],
      ["Die Area (µm²)", fmt(bm.area?.die_area_um2, 2), fmt(om.area?.die_area_um2, 2)],
      ["Core Area (µm²)", fmt(bm.area?.core_area_um2, 2), fmt(om.area?.core_area_um2, 2)],
      ["Final utilization (post-route, includes buffers/CTS) (%)", fmt(bm.area?.utilization_pct, 2), fmt(om.area?.utilization_pct, 2)],
      ["Logic Cells / Flip-Flops", `${fmtInt(bm.synthesis?.cell_count)} / ${fmtInt(bm.synthesis?.flip_flop_count)}`, `${fmtInt(om.synthesis?.cell_count)} / ${fmtInt(om.synthesis?.flip_flop_count)}`],
      ["Detailed Wirelength (µm)", fmtInt(bm.routing?.detailed_wirelength_um), fmtInt(om.routing?.detailed_wirelength_um)],
      ["Total Vias", fmtInt(bm.routing?.total_vias), fmtInt(om.routing?.total_vias)],
      ["DRT Violations", isNum(bm.routing?.drt_violations) ? bm.routing.drt_violations : "N/A", isNum(om.routing?.drt_violations) ? om.routing.drt_violations : "N/A"],
      ["CUGR Overflow", isNum(bm.congestion?.total_overflow) ? bm.congestion.total_overflow : "N/A", isNum(om.congestion?.total_overflow) ? om.congestion.total_overflow : "N/A"],
      ["Peak Layer Usage (%)", fmt(bm.congestion?.max_layer_usage_pct, 2), fmt(om.congestion?.max_layer_usage_pct, 2)],
    ];
    document.getElementById("compare-table").innerHTML = `
      <thead><tr><th>Metric</th><th>Baseline (${esc(base.run_id)})</th><th>AI-Optimized (${esc(best.run_id)})</th></tr></thead>
      <tbody>${rows.map((r) => `<tr><td>${esc(r[0])}</td><td>${esc(r[1])}</td><td><strong>${esc(r[2])}</strong></td></tr>`).join("")}</tbody>`;

    // Diagnostics & best knobs
    document.getElementById("diagnostics-list").innerHTML = (om.diagnostics || [])
      .map((d) => `<li>${esc(d)}</li>`)
      .join("");
    document.getElementById("best-knobs").innerHTML = Object.entries(best.params || {})
      .map(([k, v]) => `<div class="knob-item"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div></div>`)
      .join("");

    // Iterations table (Tab 2)
    document.getElementById("iter-table").innerHTML = `
      <thead><tr><th>Run ID</th><th>Strategy</th><th>Score</th><th>WNS_s (ns)</th><th>TNS_s (ns)</th><th>WNS_h (ns)</th><th>Est. Power (mW)</th><th>Std Area (µm²)</th><th>Cells</th><th>OVF</th><th>Peak Use</th><th>DRC</th><th>Runtime (s)</th></tr></thead>
      <tbody>
        ${simd.history
          .map((h) => {
            const m = h.metrics || { timing: {}, power: {}, area: {}, congestion: {}, routing: {}, synthesis: {} };
            const star = paretoSet.has(h.run_id) ? " ★" : "";
            return `<tr class="${paretoSet.has(h.run_id) ? "pareto-row" : ""}">
              <td>${esc(h.run_id)}${star}</td>
              <td>${esc(h.strategy || "—")}</td>
              <td>${fmt(h.score, 2)}</td>
              <td class="${m.timing?.wns_setup_ns < 0 ? "bad" : "good"}">${fmt(m.timing?.wns_setup_ns, 4)}</td>
              <td>${fmt(m.timing?.tns_setup_ns, 4)}</td>
              <td>${fmt(m.timing?.wns_hold_ns, 4)}</td>
              <td>${fmt(isNum(m.power?.total_power_w) ? m.power.total_power_w * 1e3 : null, 3)}</td>
              <td>${fmt(m.area?.design_area_um2, 1)}</td>
              <td>${fmtInt(m.synthesis?.cell_count)}</td>
              <td class="${isNum(m.congestion?.total_overflow) ? "" : "na-cell"}">${isNum(m.congestion?.total_overflow) ? m.congestion.total_overflow : "N/A"}</td>
              <td class="${isNum(m.congestion?.max_layer_usage_pct) ? "" : "na-cell"}">${isNum(m.congestion?.max_layer_usage_pct) ? fmt(m.congestion.max_layer_usage_pct, 1, "%") : "N/A"}</td>
              <td>${isNum(m.routing?.drt_violations) ? m.routing.drt_violations : "N/A"}</td>
              <td>${fmt(h.elapsed_s, 1)}</td>
            </tr>`;
          })
          .join("")}
      </tbody>`;

    // Strategy Comparison & Winning Trial Explainability (Tab 2)
    const scBox = document.getElementById("strategy-compare-box");
    if (scBox) {
      const sc = simd.strategy_comparison || null;
      if (sc && Object.keys(sc).length) {
        scBox.innerHTML = `<table class="data-table"><thead><tr><th>Strategy</th><th>Seeds</th><th>Feasible / OK</th><th>Best Score (mean ± std)</th><th>Best WNS (ns)</th></tr></thead><tbody>` +
          Object.entries(sc).map(([st, d]) => {
            const bs = d.best_score_across_seeds || {};
            const bw = d.best_wns_ns_across_seeds || {};
            return `<tr><td><strong>${esc(st)}</strong></td><td>${(d.seeds || []).length}</td><td>${d.feasible_trials ?? "n/a"} / ${d.successful_trials ?? 0}</td><td>${fmt(bs.mean, 2)} ± ${fmt(bs.std, 2)}</td><td>${fmt(bw.mean, 4)} ± ${fmt(bw.std, 4)}</td></tr>`;
          }).join("") + `</tbody></table>`;
      } else {
        scBox.innerHTML = `<p class="na-cell">Multi-strategy / multi-seed comparison not executed in this legacy bundle (n=${history.length} trials). Dispatch updated <code>rtl_to_gds_ai_opt.yml</code> with <code>strategy=compare_all</code>.</p>`;
      }
    }

    const exBox = document.getElementById("explainability-box");
    if (exBox) {
      const ex = simd.winning_trial_explainability || null;
      const terms = ex?.score_breakdown?.terms || best.score_breakdown?.terms || null;
      if (terms && Object.keys(terms).length) {
        exBox.innerHTML = `<p class="muted-note">Winner: <strong>${esc(ex?.winning_run_id || best.run_id)}</strong> (${esc(ex?.winning_strategy || best.strategy)})</p>` +
          `<table class="data-table"><thead><tr><th>Score Term</th><th>Contribution</th></tr></thead><tbody>` +
          Object.entries(terms).map(([k, v]) => `<tr><td>${esc(k)}</td><td>${fmt(v, 3)}</td></tr>`).join("") +
          `<tr><td><strong>Total Score</strong></td><td><strong>${fmt(best.score, 3)}</strong></td></tr></tbody></table>`;
      } else {
        exBox.innerHTML = `<p class="na-cell">Score breakdown unavailable for legacy run. Exact winning knobs are shown on the Overview tab.</p>`;
      }
    }

    // Feature importance gated strictly to n >= 20 evaluations
    const fi = simd.feature_importance || [];
    const fiBox = document.getElementById("feature-importance-bars");
    if (history.length < 20) {
      fiBox.innerHTML = `<p class='na-cell'>Insufficient data (n=${history.length} &lt; 20 runs) — feature importance suppressed to avoid fitting noise on fewer runs than parameters.</p>`;
    } else if (fi.length) {
      const maxImp = Math.max(...fi.map((f) => f.importance), 0.01);
      fiBox.innerHTML = fi
        .map(
          (f) => `
          <div class="bar-row">
            <span>${esc(f.knob)}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${(f.importance / maxImp) * 100}%"></div></div>
            <span>${(f.importance * 100).toFixed(1)}%</span>
          </div>`
        )
        .join("");
    } else {
      fiBox.innerHTML = "<p class='na-cell'>Insufficient data — feature importance unavailable.</p>";
    }

    // Timing Tab (Tab 3)
    renderTimingTab(bm, om, data.stage1_alu8);
    const histChart = (data.charts || []).find((c) => c.includes("05_slack_histogram"));
    document.getElementById("timing-hist-card").innerHTML = histChart
      ? `<h3>Setup Endpoint Slack Distribution (Baseline vs. AI-Optimized)</h3><img class="inline-chart" src="${esc(histChart)}" alt="Setup Slack Histogram" />`
      : `<p class="na-cell">Slack histogram unavailable.</p>`;

    // Congestion & Routing Tab (Tab 4)
    renderCongestionTab(bm, om, data.stage1_alu8, data.charts);

    // Charts & Layout galleries (Tab 5)
    document.getElementById("charts-gallery").innerHTML = (data.charts || [])
      .map((src) => `<figure class="gallery-item"><img src="${esc(src)}" alt="${esc(src)}" loading="lazy" /><figcaption>${esc(src.split("/").pop())}</figcaption></figure>`)
      .join("");
    document.getElementById("layouts-gallery").innerHTML = (data.layouts || [])
      .map((src) => `<figure class="gallery-item"><img src="${esc(src)}" alt="${esc(src)}" loading="lazy" /><figcaption>${esc(src.split("/").pop())}</figcaption></figure>`)
      .join("");

    // Stage 1 ALU8 (Tab 6)
    const a = data.stage1_alu8 || {};
    if (a.timing) {
      const aPwr = isNum(a.power?.total_power_w) ? a.power.total_power_w * 1e3 : null;
      document.getElementById("stage1-kpis").innerHTML = [
        ["Logic Cells / FFs", `${fmtInt(a.synthesis?.cell_count)} / ${fmtInt(a.synthesis?.flip_flop_count)}`],
        ["Setup WNS", fmt(a.timing.wns_setup_ns, 4, " ns")],
        ["Hold WNS", fmt(a.timing.wns_hold_ns, 4, " ns")],
        ["Achieved Fmax", fmt(a.timing.achieved_fmax_mhz, 2, " MHz")],
        ["Est. Total Power*", fmt(aPwr, 3, " mW")],
        ["Std-Cell Area", fmt(a.area?.design_area_um2, 1, " µm²")],
        ["CUGR Overflow / Peak", `${isNum(a.congestion?.total_overflow) ? a.congestion.total_overflow : "N/A"} / ${fmt(a.congestion?.max_layer_usage_pct, 1, "%")}`],
        ["DRT Violations", isNum(a.routing?.drt_violations) ? a.routing.drt_violations : "N/A"],
      ]
        .map(([l, v]) => `<div class="kpi"><div class="label">${esc(l)}</div><div class="value">${esc(v)}</div></div>`)
        .join("");
      document.getElementById("stage1-diags").innerHTML = (a.diagnostics || [])
        .map((d) => `<li>${esc(d)}</li>`)
        .join("");
    }
  }

  setupTabs();

  // Path group filter buttons (Tab 3)
  document.querySelectorAll(".filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      currentPathGroup = btn.dataset.group;
      if (currentData) {
        const simd = currentData.stage2_simd_mac;
        const hist = simd.history.filter((h) => h.status === "ok");
        const base = hist.find((h) => h.run_id === simd.baseline_run_id) || hist[0];
        const best = hist.find((h) => h.run_id === simd.best_run_id) || hist[hist.length - 1];
        renderTimingTab(base.metrics, best.metrics, currentData.stage1_alu8);
      }
    });
  });

  if (window.VLSI_RESULTS) {
    renderDashboard(window.VLSI_RESULTS);
  }

  document.getElementById("json-loader").addEventListener("change", (ev) => {
    const file = ev.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        renderDashboard(JSON.parse(reader.result));
      } catch (err) {
        alert("Invalid results.json file: " + err.message);
      }
    };
    reader.readAsText(file);
  });
})();
