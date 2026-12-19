/* SPDX-License-Identifier: MIT */
/* Real GitHub Actions backend integration for "New Design & Run Optimization".
 * Security: NEVER embeds tokens. User supplies a fine-grained PAT at runtime,
 * held only in sessionStorage (cleared automatically when tab closes). */
(function () {
  "use strict";

  const REPO_OWNER = "saicharan4227-sketch";
  const REPO_NAME = "pd-project";
  const WORKFLOW_FILE = "custom_design_opt.yml";
  const BRANCH = "main";
  const API = "https://api.github.com";
  const RAW = `https://raw.githubusercontent.com/${REPO_OWNER}/${REPO_NAME}/${BRANCH}`;
  const TOKEN_KEY = "vlsi_pd_gh_session_token";

  let pollTimer = null;

  const $ = (id) => document.getElementById(id);
  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  const isNum = (v) => v !== null && v !== undefined && v !== "" && !Number.isNaN(Number(v));
  const fmt = (v, d = 3, u = "") => (isNum(v) ? `${Number(v).toFixed(d)}${u}` : "N/A");

  function getToken() {
    const inp = $("cr-token");
    const v = inp ? inp.value.trim() : "";
    if (v) return v;
    try {
      return sessionStorage.getItem(TOKEN_KEY) || "";
    } catch (_) {
      return "";
    }
  }

  function setToken(val) {
    try {
      if (val) sessionStorage.setItem(TOKEN_KEY, val);
      else sessionStorage.removeItem(TOKEN_KEY);
    } catch (_) {}
  }

  function ghHeaders(withAuth) {
    const h = {
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
    };
    const tok = withAuth ? getToken() : "";
    if (tok) h.Authorization = `Bearer ${tok}`;
    return h;
  }

  function logLine(msg, level = "info") {
    const box = $("cr-log");
    if (!box) return;
    const ts = new Date().toLocaleTimeString();
    const div = document.createElement("div");
    div.className = `log-line log-${level}`;
    div.textContent = `[${ts}] ${msg}`;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
  }

  function clearLog() {
    const box = $("cr-log");
    if (box) box.innerHTML = "";
  }

  function toBase64(text) {
    const bytes = new TextEncoder().encode(text);
    let bin = "";
    for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin);
  }

  async function uploadFileToGitHub(repoPath, textContent, message, token) {
    const url = `${API}/repos/${REPO_OWNER}/${REPO_NAME}/contents/${repoPath}`;
    let sha = undefined;
    const check = await fetch(`${url}?ref=${BRANCH}`, { headers: ghHeaders(true) });
    if (check.ok) {
      const existing = await check.json();
      sha = existing.sha;
    }
    const body = { message, content: toBase64(textContent), branch: BRANCH };
    if (sha) body.sha = sha;
    const r = await fetch(url, {
      method: "PUT",
      headers: { ...ghHeaders(true), Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!r.ok) {
      const errTxt = await r.text();
      throw new Error(`Upload failed (${repoPath}): HTTP ${r.status} ${errTxt.slice(0, 220)}`);
    }
    return r.json();
  }

  function setStatusBadge(text, cls) {
    const b = $("cr-run-status");
    if (!b) return;
    b.textContent = text;
    b.className = `badge ${cls}`;
  }

  async function refreshCustomRunsList() {
    const sel = $("cr-saved-runs");
    if (!sel) return;
    try {
      const r = await fetch(`${API}/repos/${REPO_OWNER}/${REPO_NAME}/contents/custom_runs?ref=${BRANCH}`, {
        headers: ghHeaders(true),
      });
      if (!r.ok) {
        sel.innerHTML = `<option value="">No custom runs yet</option>`;
        return;
      }
      const items = await r.json();
      const dirs = Array.isArray(items) ? items.filter((x) => x.type === "dir") : [];
      if (!dirs.length) {
        sel.innerHTML = `<option value="">No custom runs yet</option>`;
        return;
      }
      sel.innerHTML =
        `<option value="">Select a completed custom run...</option>` +
        dirs.map((d) => `<option value="${esc(d.name)}">${esc(d.name)}</option>`).join("");
    } catch (_) {
      sel.innerHTML = `<option value="">Unable to reach GitHub API (offline?)</option>`;
    }
  }

  function renderCustomRunResults(jobId, summary, runUrl) {
    const container = $("cr-results-panel");
    if (!container) return;
    container.classList.remove("hidden");

    const history = (summary.history || []).filter((h) => h.status === "ok");
    if (!history.length) {
      container.innerHTML = `<p class="bad">Run completed without successful EDA iterations.</p>`;
      return;
    }
    const base = history.find((h) => h.run_id === summary.baseline_run_id) || history[0];
    const best = history.find((h) => h.run_id === summary.best_run_id) || history[history.length - 1];
    const bm = base.metrics || { timing: {}, power: {}, area: {}, congestion: {}, routing: {}, synthesis: {} };
    const om = best.metrics || { timing: {}, power: {}, area: {}, congestion: {}, routing: {}, synthesis: {} };

    const bpwr = isNum(bm.power?.total_power_w) ? bm.power.total_power_w * 1e3 : null;
    const opwr = isNum(om.power?.total_power_w) ? om.power.total_power_w * 1e3 : null;
    const outBase = `${RAW}/custom_runs/${encodeURIComponent(jobId)}/outputs`;

    const bMap = new Map((bm.congestion?.layers || []).map((l) => [l.layer, l]));
    const oMap = new Map((om.congestion?.layers || []).map((l) => [l.layer, l]));
    const allLayers = [...new Set([...bMap.keys(), ...oMap.keys()])];

    container.innerHTML = `
      <div class="card">
        <h3>Custom Run Results: <code>${esc(summary.design || jobId)}</code> (${esc(summary.platform || "sky130hd")}, ${fmt(summary.clock_period_ns, 2, " ns")} target)</h3>
        <div class="kpi-grid">
          <div class="kpi"><div class="label">Setup WNS (Opt)</div><div class="value">${fmt(om.timing?.wns_setup_ns, 4, " ns")}</div><div class="delta neutral">Base: ${fmt(bm.timing?.wns_setup_ns, 4, " ns")}</div></div>
          <div class="kpi"><div class="label">Setup TNS (Opt)</div><div class="value">${fmt(om.timing?.tns_setup_ns, 4, " ns")}</div><div class="delta neutral">Base: ${fmt(bm.timing?.tns_setup_ns, 4, " ns")}</div></div>
          <div class="kpi"><div class="label">Hold WNS (Opt)</div><div class="value">${fmt(om.timing?.wns_hold_ns, 4, " ns")}</div><div class="delta neutral">Base: ${fmt(bm.timing?.wns_hold_ns, 4, " ns")}</div></div>
          <div class="kpi"><div class="label">Achieved Fmax</div><div class="value">${fmt(om.timing?.achieved_fmax_mhz, 2, " MHz")}</div><div class="delta neutral">Base: ${fmt(bm.timing?.achieved_fmax_mhz, 2, " MHz")}</div></div>
          <div class="kpi"><div class="label">Est. Total Power*</div><div class="value">${fmt(opwr, 3, " mW")}</div><div class="delta neutral">Base: ${fmt(bpwr, 3, " mW")}</div></div>
          <div class="kpi"><div class="label">Std-Cell Area</div><div class="value">${fmt(om.area?.design_area_um2, 1, " µm²")}</div><div class="delta neutral">Base: ${fmt(bm.area?.design_area_um2, 1, " µm²")}</div></div>
          <div class="kpi"><div class="label">CUGR Overflow (Opt)</div><div class="value">${isNum(om.congestion?.total_overflow) ? om.congestion.total_overflow : "N/A"}</div><div class="delta neutral">Peak: ${fmt(om.congestion?.max_layer_usage_pct, 1, "%")}</div></div>
          <div class="kpi"><div class="label">DRT DRC Violations</div><div class="value">${isNum(om.routing?.drt_violations) ? om.routing.drt_violations : "N/A"}</div><div class="delta neutral">Cells: ${om.synthesis?.cell_count ?? "N/A"}</div></div>
        </div>

        <div class="download-row">
          <a class="dl-btn" href="${outBase}/best_6_final.gds" target="_blank" rel="noopener">Download GDSII (best_6_final.gds)</a>
          <a class="dl-btn" href="${outBase}/best_6_final.v" target="_blank" rel="noopener">Download Netlist (best_6_final.v)</a>
          <a class="dl-btn" href="${outBase}/summary.json" target="_blank" rel="noopener">Download Summary JSON</a>
          <a class="dl-btn" href="${outBase}/sta_reports/setup_paths.rpt" target="_blank" rel="noopener">Setup Timing Report</a>
          <a class="dl-btn" href="${outBase}/sta_reports/power.rpt" target="_blank" rel="noopener">Power Report (Est.)</a>
          <a class="dl-btn" href="${outBase}/best_5_1_grt.log" target="_blank" rel="noopener">CUGR Congestion Log</a>
          ${runUrl ? `<a class="dl-btn secondary" href="${esc(runUrl)}" target="_blank" rel="noopener">Open GitHub Actions Run</a>` : ""}
        </div>
      </div>

      <div class="two-col">
        <div class="card">
          <h3>Iterations (${history.length} successful / ${summary.total_runs} total)</h3>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Run ID</th><th>Strategy</th><th>WNS_s (ns)</th><th>TNS_s (ns)</th><th>Est. Pwr (mW)</th><th>Area (µm²)</th><th>OVF</th><th>DRC</th></tr></thead>
              <tbody>
                ${history
                  .map((h) => {
                    const m = h.metrics || {};
                    const p = isNum(m.power?.total_power_w) ? m.power.total_power_w * 1e3 : null;
                    return `<tr>
                      <td>${esc(h.run_id)}</td><td>${esc(h.strategy || "—")}</td>
                      <td class="${m.timing?.wns_setup_ns < 0 ? "bad" : "good"}">${fmt(m.timing?.wns_setup_ns, 4)}</td>
                      <td>${fmt(m.timing?.tns_setup_ns, 4)}</td>
                      <td>${fmt(p, 3)}</td>
                      <td>${fmt(m.area?.design_area_um2, 1)}</td>
                      <td>${isNum(m.congestion?.total_overflow) ? m.congestion.total_overflow : "N/A"}</td>
                      <td>${isNum(m.routing?.drt_violations) ? m.routing.drt_violations : "N/A"}</td>
                    </tr>`;
                  })
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>
        <div class="card">
          <h3>CUGR Metal Layer Usage (Base vs. Opt)</h3>
          <div class="table-wrap">
            ${
              allLayers.length
                ? `<table class="data-table"><thead><tr><th>Layer</th><th>Base %</th><th>Opt %</th><th>Opt OVF</th></tr></thead><tbody>
                    ${allLayers
                      .map((ln) => {
                        const bl = bMap.get(ln);
                        const ol = oMap.get(ln);
                        return `<tr><td><strong>${esc(ln)}</strong></td><td>${bl ? fmt(bl.usage_pct, 2, "%") : "N/A"}</td><td>${ol ? fmt(ol.usage_pct, 2, "%") : "N/A"}</td><td>${ol ? ol.overflow_total : "N/A"}</td></tr>`;
                      })
                      .join("")}
                  </tbody></table>`
                : `<p class="na-cell">No CUGR layer table present in summary.json.</p>`
            }
          </div>
        </div>
      </div>

      <div class="card">
        <h3>Generated Layout &amp; Comparison Graphs</h3>
        <div class="gallery-grid">
          <figure class="gallery-item"><img src="${outBase}/layouts/best_layout_full.png" alt="OpenROAD Layout" onerror="this.parentElement.style.display='none'" /><figcaption>OpenROAD Final Layout (${esc(best.run_id)})</figcaption></figure>
          <figure class="gallery-item"><img src="${outBase}/layouts/best_gds_klayout.png" alt="KLayout GDSII" onerror="this.parentElement.style.display='none'" /><figcaption>KLayout GDSII Render (${esc(best.run_id)})</figcaption></figure>
          <figure class="gallery-item"><img src="${outBase}/charts/02_before_after_ppa.png" alt="PPA Comparison" onerror="this.parentElement.style.display='none'" /><figcaption>Baseline vs. AI-Optimized PPA</figcaption></figure>
        </div>
      </div>
    `;
  }

  async function loadExistingCustomRun(jobId) {
    if (!jobId) return;
    logLine(`Loading custom run outputs for '${jobId}' from GitHub...`);
    setStatusBadge("Loading...", "pending");
    try {
      const r = await fetch(`${RAW}/custom_runs/${encodeURIComponent(jobId)}/outputs/summary.json?t=${Date.now()}`);
      if (!r.ok) throw new Error(`HTTP ${r.status} — outputs/summary.json not found for '${jobId}' (run may still be executing or failed).`);
      const summary = await r.json();
      setStatusBadge(`Loaded: ${jobId}`, "verified");
      logLine(`Loaded real outputs for '${jobId}' (${summary.successful_runs}/${summary.total_runs} runs succeeded).`, "ok");
      renderCustomRunResults(jobId, summary, `https://github.com/${REPO_OWNER}/${REPO_NAME}/tree/${BRANCH}/custom_runs/${encodeURIComponent(jobId)}`);
    } catch (err) {
      setStatusBadge("Load Failed", "pending");
      logLine(err.message, "err");
    }
  }

  async function pollWorkflowRun(jobId, startedAfterIso) {
    const token = getToken();
    const startMs = Date.parse(startedAfterIso) - 5000;
    let foundRun = null;

    const tick = async () => {
      try {
        const rr = await fetch(`${API}/repos/${REPO_OWNER}/${REPO_NAME}/actions/workflows/${WORKFLOW_FILE}/runs?per_page=8`, {
          headers: ghHeaders(true),
        });
        if (!rr.ok) throw new Error(`Polling runs failed: HTTP ${rr.status}`);
        const runs = (await rr.json()).workflow_runs || [];
        if (!foundRun) {
          foundRun = runs.find((run) => Date.parse(run.created_at) >= startMs) || null;
          if (!foundRun) {
            logLine("Waiting for GitHub Actions runner to register workflow dispatch...");
            return;
          }
          logLine(`Detected real workflow run #${foundRun.run_number} (id=${foundRun.id}): ${foundRun.html_url}`, "ok");
          $("cr-run-link").innerHTML = `<a href="${esc(foundRun.html_url)}" target="_blank" rel="noopener">View Live Run #${foundRun.run_number} on GitHub Actions ↗</a>`;
        } else {
          const single = await fetch(`${API}/repos/${REPO_OWNER}/${REPO_NAME}/actions/runs/${foundRun.id}`, {
            headers: ghHeaders(true),
          });
          if (single.ok) foundRun = await single.json();
        }

        // Fetch live per-step job status
        const jr = await fetch(`${API}/repos/${REPO_OWNER}/${REPO_NAME}/actions/runs/${foundRun.id}/jobs`, {
          headers: ghHeaders(true),
        });
        if (jr.ok) {
          const jobs = (await jr.json()).jobs || [];
          const stepsBox = $("cr-steps-list");
          if (stepsBox && jobs.length) {
            stepsBox.innerHTML = jobs[0].steps
              .map((s) => {
                const icon = s.conclusion === "success" ? "✅" : s.conclusion === "failure" ? "❌" : s.status === "in_progress" ? "🔄" : "⏳";
                return `<li>${icon} <strong>${esc(s.name)}</strong> — <span class="neutral">${esc(s.conclusion || s.status)}</span></li>`;
              })
              .join("");
          }
        }

        setStatusBadge(`${foundRun.status}${foundRun.conclusion ? ` / ${foundRun.conclusion}` : ""}`, foundRun.conclusion === "success" ? "verified" : "pending");

        if (foundRun.status === "completed") {
          clearInterval(pollTimer);
          pollTimer = null;
          $("cr-run-btn").disabled = false;
          if (foundRun.conclusion === "success") {
            logLine(`Workflow run #${foundRun.run_number} SUCCEEDED! Fetching real PPA results...`, "ok");
            await loadExistingCustomRun(jobId);
            await refreshCustomRunsList();
          } else {
            logLine(`Workflow run #${foundRun.run_number} finished with '${foundRun.conclusion}'. Check exact logs at: ${foundRun.html_url}`, "err");
            // Attempt direct log tail fetch (best effort; GitHub redirects logs across origins)
            try {
              const jr2 = await fetch(`${API}/repos/${REPO_OWNER}/${REPO_NAME}/actions/runs/${foundRun.id}/jobs`, { headers: ghHeaders(true) });
              const jobs = ((await jr2.json()).jobs || []).filter((j) => j.conclusion === "failure");
              if (jobs.length && token) {
                logLine(`Failed job: ${jobs[0].name} -> ${jobs[0].html_url}`, "err");
              }
            } catch (_) {}
          }
        }
      } catch (err) {
        logLine(`Poll warning: ${err.message}`, "err");
      }
    };

    await tick();
    pollTimer = setInterval(tick, 10000);
  }

  async function handleRunOptimization(ev) {
    ev.preventDefault();
    if (pollTimer) {
      clearInterval(pollTimer);
      pollTimer = null;
    }
    clearLog();

    const token = getToken();
    if (!token) {
      logLine("ERROR: Enter a GitHub Fine-Grained PAT (Contents R/W + Actions R/W) to trigger real cloud execution. Tokens are never saved to code or disk.", "err");
      setStatusBadge("Auth Required", "pending");
      return;
    }
    setToken(token);

    const rtlFiles = Array.from($("cr-rtl-files").files || []);
    const sdcFiles = Array.from($("cr-sdc-file").files || []);
    const top = $("cr-top-module").value.trim();
    const platform = $("cr-platform").value;
    const freqMhz = Number($("cr-freq-mhz").value);
    const util = Number($("cr-util").value);
    const density = Number($("cr-density").value);
    const iterations = Number($("cr-iterations").value);

    if (!rtlFiles.length) return logLine("ERROR: Please upload at least one .v or .sv RTL file.", "err");
    if (!/^[A-Za-z_][A-Za-z0-9_]{0,63}$/.test(top)) return logLine("ERROR: Invalid top module name (use letters, digits, underscores).", "err");
    if (!(freqMhz > 0 && freqMhz <= 5000)) return logLine("ERROR: Target clock frequency must be between 1 and 5000 MHz.", "err");
    if (!(util >= 20 && util <= 75)) return logLine("ERROR: Core utilization must be between 20% and 75%.", "err");
    if (!(density >= 0.40 && density <= 0.85)) return logLine("ERROR: Placement density must be between 0.40 and 0.85.", "err");
    if (!(iterations >= 1 && iterations <= 10)) return logLine("ERROR: Iterations must be between 1 and 10.", "err");

    const clockPeriodNs = Number((1000.0 / freqMhz).toFixed(3));
    const stamp = new Date().toISOString().replace(/[-:TZ.]/g, "").slice(0, 14);
    const jobId = `custom_${top.toLowerCase()}_${stamp}`;

    $("cr-run-btn").disabled = true;
    setStatusBadge("Uploading RTL...", "pending");
    $("cr-steps-list").innerHTML = "";
    $("cr-results-panel").classList.add("hidden");

    try {
      logLine(`Starting REAL cloud execution job: ${jobId}`);
      logLine(`Config: top=${top}, platform=${platform}, freq=${freqMhz} MHz (T=${clockPeriodNs} ns), util=${util}%, density=${density}, iterations=${iterations}`);

      // Upload RTL file(s)
      for (const file of rtlFiles) {
        if (!/\.(v|sv)$/i.test(file.name)) throw new Error(`Unsupported RTL file type: ${file.name}`);
        const content = await file.text();
        const repoPath = `custom_runs/${jobId}/input/${file.name}`;
        await uploadFileToGitHub(repoPath, content, `Upload custom RTL ${file.name} for ${jobId}`, token);
        logLine(`Uploaded RTL -> ${repoPath} (${file.size} bytes)`, "ok");
      }

      // Upload optional SDC
      if (sdcFiles.length) {
        const sdcFile = sdcFiles[0];
        const content = await sdcFile.text();
        const repoPath = `custom_runs/${jobId}/input/${sdcFile.name}`;
        await uploadFileToGitHub(repoPath, content, `Upload custom SDC ${sdcFile.name} for ${jobId}`, token);
        logLine(`Uploaded SDC -> ${repoPath} (${sdcFile.size} bytes)`, "ok");
      } else {
        logLine(`No SDC uploaded — workflow will auto-generate constraints targeting ${clockPeriodNs} ns on clk.`);
      }

      // Dispatch real GitHub Actions workflow
      const dispatchedAt = new Date().toISOString();
      setStatusBadge("Dispatching Workflow...", "pending");
      const dr = await fetch(`${API}/repos/${REPO_OWNER}/${REPO_NAME}/actions/workflows/${WORKFLOW_FILE}/dispatches`, {
        method: "POST",
        headers: { ...ghHeaders(true), Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
        body: JSON.stringify({
          ref: BRANCH,
          inputs: {
            job_id: jobId,
            top_module: top,
            platform,
            clock_period_ns: String(clockPeriodNs),
            core_utilization: String(Math.round(util)),
            place_density: String(density),
            iterations: String(Math.round(iterations)),
          },
        }),
      });
      if (!dr.ok) {
        const et = await dr.text();
        throw new Error(`Workflow dispatch failed: HTTP ${dr.status} ${et.slice(0, 260)}`);
      }
      logLine(`Dispatched GitHub Actions workflow '${WORKFLOW_FILE}' successfully!`, "ok");
      await pollWorkflowRun(jobId, dispatchedAt);
    } catch (err) {
      $("cr-run-btn").disabled = false;
      setStatusBadge("Failed", "pending");
      logLine(err.message, "err");
    }
  }

  function init() {
    const form = $("custom-run-form");
    if (!form) return;

    // Restore session token only (never localStorage/disk)
    try {
      const saved = sessionStorage.getItem(TOKEN_KEY);
      if (saved) $("cr-token").value = saved;
    } catch (_) {}

    // Live period preview
    const updatePeriod = () => {
      const f = Number($("cr-freq-mhz").value);
      $("cr-period-preview").textContent = f > 0 ? `= ${(1000 / f).toFixed(3)} ns period` : "";
    };
    $("cr-freq-mhz").addEventListener("input", updatePeriod);
    updatePeriod();

    // Auto-fill top module name from uploaded RTL filename
    $("cr-rtl-files").addEventListener("change", () => {
      const files = Array.from($("cr-rtl-files").files || []);
      $("cr-rtl-list").textContent = files.length ? files.map((f) => `${f.name} (${f.size} B)`).join(", ") : "No RTL selected";
      if (files.length && !$("cr-top-module").value.trim()) {
        $("cr-top-module").value = files[0].name.replace(/\.(v|sv)$/i, "");
      }
    });
    $("cr-sdc-file").addEventListener("change", () => {
      const files = Array.from($("cr-sdc-file").files || []);
      $("cr-sdc-list").textContent = files.length ? `${files[0].name} (${files[0].size} B)` : "Optional — auto-generated if omitted";
    });

    $("cr-test-conn").addEventListener("click", async () => {
      const tok = getToken();
      if (!tok) return logLine("Enter a GitHub PAT first to verify write/actions access.", "err");
      try {
        const r = await fetch(`${API}/repos/${REPO_OWNER}/${REPO_NAME}`, { headers: ghHeaders(true) });
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        const info = await r.json();
        setToken(tok);
        logLine(`Connected to ${info.full_name} (push=${info.permissions?.push}, public=${!info.private})`, "ok");
      } catch (err) {
        logLine(`Connection check failed: ${err.message}`, "err");
      }
    });

    $("cr-clear-token").addEventListener("click", () => {
      setToken("");
      $("cr-token").value = "";
      logLine("Cleared session token from memory & sessionStorage.");
    });

    $("cr-load-saved-btn").addEventListener("click", () => loadExistingCustomRun($("cr-saved-runs").value));
    $("cr-refresh-runs-btn").addEventListener("click", refreshCustomRunsList);

    form.addEventListener("submit", handleRunOptimization);
    refreshCustomRunsList();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
