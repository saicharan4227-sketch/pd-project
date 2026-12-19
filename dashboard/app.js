/* SPDX-License-Identifier: MIT */
(function () {
  "use strict";

  const fmt = (v, digits = 3, unit = "") => {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "N/A";
    return `${Number(v).toFixed(digits)}${unit}`;
  };

  const pctDelta = (base, opt, higherIsBetter) => {
    if (base === null || base === undefined || opt === null || opt === undefined || base === 0) {
      return { text: "—", cls: "neutral" };
    }
    const diff = ((opt - base) / Math.abs(base)) * 100;
    const sign = diff > 0 ? "+" : "";
    const isGood = higherIsBetter ? diff >= 0 : diff <= 0;
    return { text: `${sign}${diff.toFixed(1)}% vs base`, cls: isGood ? "good" : "bad" };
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

  function renderPathsTable(el, paths) {
    if (!paths || !paths.length) {
      el.innerHTML = "<tr><td>No path data available.</td></tr>";
      return;
    }
    el.innerHTML = `
      <thead><tr><th>Startpoint</th><th>Endpoint</th><th>Slack (ns)</th><th>Stages</th><th>Status</th></tr></thead>
      <tbody>
        ${paths
          .map(
            (p) => `
          <tr>
            <td title="${p.startpoint}">${String(p.startpoint).slice(0, 26)}</td>
            <td title="${p.endpoint}">${String(p.endpoint).slice(0, 26)}</td>
            <td class="${p.slack_ns < 0 ? "bad" : "good"}">${fmt(p.slack_ns, 4)}</td>
            <td>${p.logic_stages ?? "N/A"}</td>
            <td>${p.status}</td>
          </tr>`
          )
          .join("")}
      </tbody>`;
  }

  function renderDashboard(data) {
    if (!data || !data.stage2_simd_mac || !data.stage2_simd_mac.history) {
      return;
    }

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

    // KPI Cards
    const bpwrMw = bm.power.total_power_w != null ? bm.power.total_power_w * 1e3 : null;
    const opwrMw = om.power.total_power_w != null ? om.power.total_power_w * 1e3 : null;
    const kpis = [
      { label: "Setup WNS (Best)", value: fmt(om.timing.wns_setup_ns, 3, " ns"), d: pctDelta(bm.timing.wns_setup_ns, om.timing.wns_setup_ns, true) },
      { label: "Setup TNS (Best)", value: fmt(om.timing.tns_setup_ns, 3, " ns"), d: pctDelta(bm.timing.tns_setup_ns, om.timing.tns_setup_ns, true) },
      { label: "Hold WNS (Best)", value: fmt(om.timing.wns_hold_ns, 3, " ns"), d: pctDelta(bm.timing.wns_hold_ns, om.timing.wns_hold_ns, true) },
      { label: "Achieved Fmax", value: fmt(om.timing.achieved_fmax_mhz, 1, " MHz"), d: pctDelta(bm.timing.achieved_fmax_mhz, om.timing.achieved_fmax_mhz, true) },
      { label: "Est. Total Power", value: fmt(opwrMw, 2, " mW"), d: pctDelta(bpwrMw, opwrMw, false) },
      { label: "Design Area", value: fmt(om.area.design_area_um2, 0, " µm²"), d: pctDelta(bm.area.design_area_um2, om.area.design_area_um2, false) },
      { label: "GRT Overflow", value: om.congestion.total_overflow ?? "N/A", d: pctDelta(bm.congestion.total_overflow, om.congestion.total_overflow, false) },
      { label: "DRT DRC Violations", value: om.routing.drt_violations ?? "N/A", d: pctDelta(bm.routing.drt_violations, om.routing.drt_violations, false) },
    ];
    document.getElementById("kpi-grid").innerHTML = kpis
      .map(
        (k) => `
      <div class="kpi">
        <div class="label">${k.label}</div>
        <div class="value">${k.value}</div>
        <div class="delta ${k.d.cls}">${k.d.text}</div>
      </div>`
      )
      .join("");

    // Comparison table
    const rows = [
      ["Setup WNS (ns)", fmt(bm.timing.wns_setup_ns, 4), fmt(om.timing.wns_setup_ns, 4)],
      ["Setup TNS (ns)", fmt(bm.timing.tns_setup_ns, 4), fmt(om.timing.tns_setup_ns, 4)],
      ["Hold WNS (ns)", fmt(bm.timing.wns_hold_ns, 4), fmt(om.timing.wns_hold_ns, 4)],
      ["Hold TNS (ns)", fmt(bm.timing.tns_hold_ns, 4), fmt(om.timing.tns_hold_ns, 4)],
      ["Clock Skew Setup (ns)", fmt(bm.timing.clock_skew_setup_ns, 4), fmt(om.timing.clock_skew_setup_ns, 4)],
      ["Achieved Fmax (MHz)", fmt(bm.timing.achieved_fmax_mhz, 2), fmt(om.timing.achieved_fmax_mhz, 2)],
      ["Est. Internal Power (mW)", fmt(bm.power.internal_power_w != null ? bm.power.internal_power_w * 1e3 : null, 3), fmt(om.power.internal_power_w != null ? om.power.internal_power_w * 1e3 : null, 3)],
      ["Est. Switching Power (mW)", fmt(bm.power.switching_power_w != null ? bm.power.switching_power_w * 1e3 : null, 3), fmt(om.power.switching_power_w != null ? om.power.switching_power_w * 1e3 : null, 3)],
      ["Est. Leakage Power (µW)", fmt(bm.power.leakage_power_w != null ? bm.power.leakage_power_w * 1e6 : null, 3), fmt(om.power.leakage_power_w != null ? om.power.leakage_power_w * 1e6 : null, 3)],
      ["Est. Total Power (mW)", fmt(bpwrMw, 3), fmt(opwrMw, 3)],
      ["Design Area (µm²)", fmt(bm.area.design_area_um2, 1), fmt(om.area.design_area_um2, 1)],
      ["Utilization (%)", fmt(bm.area.utilization_pct, 1), fmt(om.area.utilization_pct, 1)],
      ["Detailed Wirelength (µm)", fmt(bm.routing.detailed_wirelength_um, 1), fmt(om.routing.detailed_wirelength_um, 1)],
      ["Total Vias", bm.routing.total_vias ?? "N/A", om.routing.total_vias ?? "N/A"],
      ["DRT Violations", bm.routing.drt_violations ?? "N/A", om.routing.drt_violations ?? "N/A"],
      ["Peak Layer Usage (%)", fmt(bm.congestion.max_layer_usage_pct, 1), fmt(om.congestion.max_layer_usage_pct, 1)],
    ];
    document.getElementById("compare-table").innerHTML = `
      <thead><tr><th>Metric</th><th>Baseline</th><th>AI-Optimized</th></tr></thead>
      <tbody>${rows.map((r) => `<tr><td>${r[0]}</td><td>${r[1]}</td><td><strong>${r[2]}</strong></td></tr>`).join("")}</tbody>`;

    // Diagnostics & best knobs
    document.getElementById("diagnostics-list").innerHTML = (om.diagnostics || [])
      .map((d) => `<li>${d}</li>`)
      .join("");
    document.getElementById("best-knobs").innerHTML = Object.entries(best.params || {})
      .map(([k, v]) => `<div class="knob-item"><div class="k">${k}</div><div class="v">${v}</div></div>`)
      .join("");

    // Iterations table
    document.getElementById("iter-table").innerHTML = `
      <thead><tr><th>Run ID</th><th>Strategy</th><th>Score</th><th>WNS_s (ns)</th><th>TNS_s (ns)</th><th>WNS_h (ns)</th><th>Est. Power (mW)</th><th>Area (µm²)</th><th>OVF</th><th>DRC</th><th>Runtime (s)</th></tr></thead>
      <tbody>
        ${simd.history
          .map((h) => {
            const m = h.metrics || { timing: {}, power: {}, area: {}, congestion: {}, routing: {} };
            const star = paretoSet.has(h.run_id) ? " ★" : "";
            return `<tr class="${paretoSet.has(h.run_id) ? "pareto-row" : ""}">
              <td>${h.run_id}${star}</td>
              <td>${h.strategy || "—"}</td>
              <td>${fmt(h.score, 2)}</td>
              <td>${fmt(m.timing?.wns_setup_ns, 4)}</td>
              <td>${fmt(m.timing?.tns_setup_ns, 4)}</td>
              <td>${fmt(m.timing?.wns_hold_ns, 4)}</td>
              <td>${fmt(m.power?.total_power_w != null ? m.power.total_power_w * 1e3 : null, 3)}</td>
              <td>${fmt(m.area?.design_area_um2, 0)}</td>
              <td>${m.congestion?.total_overflow ?? "N/A"}</td>
              <td>${m.routing?.drt_violations ?? "N/A"}</td>
              <td>${fmt(h.elapsed_s, 1)}</td>
            </tr>`;
          })
          .join("")}
      </tbody>`;

    // Feature importance
    const fi = simd.feature_importance || [];
    const maxImp = Math.max(...fi.map((f) => f.importance), 0.01);
    document.getElementById("feature-importance-bars").innerHTML = fi.length
      ? fi
          .map(
            (f) => `
          <div class="bar-row">
            <span>${f.knob}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${(f.importance / maxImp) * 100}%"></div></div>
            <span>${(f.importance * 100).toFixed(1)}%</span>
          </div>`
          )
          .join("")
      : "<p class='neutral'>Insufficient trials for feature importance.</p>";

    // Critical paths
    renderPathsTable(document.getElementById("setup-base-table"), bm.critical_paths_setup);
    renderPathsTable(document.getElementById("setup-opt-table"), om.critical_paths_setup);
    renderPathsTable(document.getElementById("hold-opt-table"), om.critical_paths_hold);

    // Congestion layers
    const bMap = new Map((bm.congestion.layers || []).map((l) => [l.layer, l]));
    const oLayers = om.congestion.layers || [];
    document.getElementById("cong-table").innerHTML = `
      <thead><tr><th>Layer</th><th>Base Usage (%)</th><th>Opt Usage (%)</th><th>Base OVF</th><th>Opt OVF (Tot/H/V)</th></tr></thead>
      <tbody>
        ${oLayers
          .map((ol) => {
            const bl = bMap.get(ol.layer) || {};
            return `<tr>
              <td>${ol.layer}</td>
              <td>${fmt(bl.usage_pct, 2)}</td>
              <td class="${ol.usage_pct > 75 ? "bad" : "good"}">${fmt(ol.usage_pct, 2)}</td>
              <td>${bl.overflow_total ?? "N/A"}</td>
              <td>${ol.overflow_total} / ${ol.overflow_h} / ${ol.overflow_v}</td>
            </tr>`;
          })
          .join("")}
      </tbody>`;

    // Charts & Layout galleries
    document.getElementById("charts-gallery").innerHTML = (data.charts || [])
      .map(
        (src) => `
      <figure class="gallery-item">
        <img src="${src}" alt="${src}" loading="lazy" />
        <figcaption>${src.split("/").pop()}</figcaption>
      </figure>`
      )
      .join("");
    document.getElementById("layouts-gallery").innerHTML = (data.layouts || [])
      .map(
        (src) => `
      <figure class="gallery-item">
        <img src="${src}" alt="${src}" loading="lazy" />
        <figcaption>${src.split("/").pop()}</figcaption>
      </figure>`
      )
      .join("");

    // Stage 1 ALU8
    const a = data.stage1_alu8 || {};
    if (a.timing) {
      const aPwr = a.power?.total_power_w != null ? a.power.total_power_w * 1e3 : null;
      document.getElementById("stage1-kpis").innerHTML = [
        ["Cells (Yosys)", a.synthesis?.cell_count ?? "N/A"],
        ["Flip-Flops", a.synthesis?.flip_flop_count ?? "N/A"],
        ["Setup WNS", fmt(a.timing.wns_setup_ns, 4, " ns")],
        ["Hold WNS", fmt(a.timing.wns_hold_ns, 4, " ns")],
        ["Achieved Fmax", fmt(a.timing.achieved_fmax_mhz, 1, " MHz")],
        ["Est. Power", fmt(aPwr, 3, " mW")],
        ["Area", fmt(a.area?.design_area_um2, 1, " µm²")],
        ["DRT Violations", a.routing?.drt_violations ?? "N/A"],
      ]
        .map(([l, v]) => `<div class="kpi"><div class="label">${l}</div><div class="value">${v}</div></div>`)
        .join("");
      document.getElementById("stage1-diags").innerHTML = (a.diagnostics || [])
        .map((d) => `<li>${d}</li>`)
        .join("");
    }
  }

  setupTabs();

  // Auto-load results.js if generated by build_dashboard_data.py
  if (window.VLSI_RESULTS) {
    renderDashboard(window.VLSI_RESULTS);
  }

  // Manual file upload fallback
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
