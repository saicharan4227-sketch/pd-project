# SPDX-License-Identifier: MIT
"""
SiliconClosure/reporting/exporter.py — Multi-format report generator.

Generates genuinely measured, traceable reports in:
  - Standalone offline HTML (opens directly in Chrome/Edge via file://, zero server)
  - PDF (ReportLab)
  - CSV
  - JSON
  - Plain text
  - Excel-compatible .xlsx (OpenPyXL)

Explicitly distinguishes vectorless power estimates from measured silicon power
and marks unavailable metrics as N/A / UNAVAILABLE (never fabricates values).
"""

from __future__ import annotations

import csv
import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from openpyxl import Workbook  # type: ignore
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

try:
    from reportlab.lib.pagesizes import letter  # type: ignore
    from reportlab.pdfgen import canvas  # type: ignore
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


def _g(d: Dict[str, Any], *keys: str) -> Any:
    cur: Any = d
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def _fmt(v: Any, digits: int = 4, scale: float = 1.0, unit: str = "") -> str:
    if v is None or isinstance(v, bool) or not isinstance(v, (int, float)):
        return "N/A"
    return f"{v * scale:.{digits}f}{unit}"


def build_summary_rows(metrics: Dict[str, Any]) -> List[tuple[str, str]]:
    f = metrics.get("feasibility") or {}
    return [
        ("Design", str(metrics.get("design", "unknown"))),
        ("Run ID", str(metrics.get("run_id", "unknown"))),
        ("Stage", str(metrics.get("stage", "finish"))),
        ("Target Clock Period", _fmt(metrics.get("clock_period_ns"), 4, 1.0, " ns")),
        ("Setup WNS", _fmt(_g(metrics, "timing", "wns_setup_ns"), 6, 1.0, " ns")),
        ("Setup TNS", _fmt(_g(metrics, "timing", "tns_setup_ns"), 6, 1.0, " ns")),
        ("Hold WNS", _fmt(_g(metrics, "timing", "wns_hold_ns"), 6, 1.0, " ns")),
        ("Hold TNS", _fmt(_g(metrics, "timing", "tns_hold_ns"), 6, 1.0, " ns")),
        ("Effective Period", _fmt(_g(metrics, "timing", "effective_period_ns"), 4, 1.0, " ns")),
        ("Achieved Fmax (est.*)", _fmt(_g(metrics, "timing", "achieved_fmax_mhz"), 2, 1.0, " MHz")),
        ("Setup Clock Skew", _fmt(_g(metrics, "timing", "clock_skew_setup_ns"), 4, 1.0, " ns")),
        ("Extraction Mode", str(_g(metrics, "timing", "extraction_mode") or "UNAVAILABLE")),
        ("Die Area", _fmt(_g(metrics, "area", "die_area_um2"), 2, 1.0, " um^2")),
        ("Core Area", _fmt(_g(metrics, "area", "core_area_um2"), 2, 1.0, " um^2")),
        ("Std-Cell Area", _fmt(_g(metrics, "area", "design_area_um2"), 2, 1.0, " um^2")),
        ("Utilization", _fmt(_g(metrics, "area", "utilization_pct"), 2, 1.0, " %")),
        ("Logic Cells", str(_g(metrics, "synthesis", "cell_count") if _g(metrics, "synthesis", "cell_count") is not None else "N/A")),
        ("Flip-Flops", str(_g(metrics, "synthesis", "flip_flop_count") if _g(metrics, "synthesis", "flip_flop_count") is not None else "N/A")),
        ("Est. Internal Power*", _fmt(_g(metrics, "power", "internal_power_w"), 4, 1e3, " mW")),
        ("Est. Switching Power*", _fmt(_g(metrics, "power", "switching_power_w"), 4, 1e3, " mW")),
        ("Est. Leakage Power*", _fmt(_g(metrics, "power", "leakage_power_w"), 6, 1e3, " mW")),
        ("Est. Total Power*", _fmt(_g(metrics, "power", "total_power_w"), 4, 1e3, " mW")),
        ("Power Source", str(_g(metrics, "power", "power_source") or "N/A")),
        ("Global WL (CUGR)", _fmt(_g(metrics, "congestion", "global_wirelength_um"), 0, 1.0, " um")),
        ("Detailed WL (DRT)", _fmt(_g(metrics, "routing", "detailed_wirelength_um"), 0, 1.0, " um")),
        ("Total Vias", str(_g(metrics, "routing", "total_vias") if _g(metrics, "routing", "total_vias") is not None else "N/A")),
        ("CUGR Overflow", str(_g(metrics, "congestion", "total_overflow") if _g(metrics, "congestion", "total_overflow") is not None else "N/A")),
        ("Max Avg Layer Usage", _fmt(_g(metrics, "congestion", "max_layer_usage_pct"), 2, 1.0, " %")),
        ("DRT DRC Violations", str(_g(metrics, "routing", "drt_violations") if _g(metrics, "routing", "drt_violations") is not None else "N/A")),
        ("Antenna (Final)", str(_g(metrics, "antenna", "final_antenna_violations") if _g(metrics, "antenna", "final_antenna_violations") is not None else "N/A")),
        ("Stage Completed", str(f.get("stage_completed", f.get("execution_completed", "N/A")))),
        ("Execution Completed", str(f.get("execution_completed", "N/A"))),
        ("Physically Feasible", str(f.get("physically_feasible", f.get("feasible", "N/A")))),
        ("Timing Closed", str(f.get("timing_closed", f.get("closed", "N/A")))),
        ("Verification Completed", str(f.get("verification_completed", "N/A"))),
        ("Signoff Qualification", "UNAVAILABLE (open-source pre-silicon flow)"),
    ]


def export_json(metrics: Dict[str, Any], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return out_path


def export_csv(metrics: Dict[str, Any], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = build_summary_rows(metrics)
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Metric", "Value"])
        w.writerows(rows)
    return out_path


def export_txt(metrics: Dict[str, Any], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = build_summary_rows(metrics)
    lines = [
        "SiliconClosure Studio v6.0 — Engineering Summary Report",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "=" * 68,
    ]
    for k, v in rows:
        lines.append(f"{k:28s} : {v}")
    lines.extend([
        "=" * 68,
        "*Power values are pre-silicon estimates (NOT measured silicon power).",
        "Not foundry-qualified commercial signoff.",
    ])
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def export_xlsx(metrics: Dict[str, Any], out_path: Path) -> Path:
    if not HAS_OPENPYXL:
        raise RuntimeError("openpyxl is required for .xlsx export")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append(["Metric", "Value"])
    for k, v in build_summary_rows(metrics):
        ws.append([k, v])
    layers = _g(metrics, "congestion", "layers") or []
    if layers:
        ws2 = wb.create_sheet("Congestion")
        ws2.append(["Layer", "Dir", "Resource", "Demand", "Usage %", "Overflow"])
        for l in layers:
            ws2.append([
                l.get("layer"), l.get("dir", ""), l.get("resource"),
                l.get("demand"), l.get("usage_pct"), l.get("overflow_total"),
            ])
    wb.save(str(out_path))
    return out_path


def export_pdf(metrics: Dict[str, Any], out_path: Path) -> Path:
    if not HAS_REPORTLAB:
        raise RuntimeError("reportlab is required for PDF export")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(out_path), pagesize=letter)
    width, height = letter
    y = height - 48
    c.setFont("Helvetica-Bold", 14)
    c.drawString(42, y, "SiliconClosure Studio v6.0 — Physical Design Report")
    y -= 18
    c.setFont("Helvetica", 9)
    c.drawString(42, y, f"Generated UTC: {datetime.now(timezone.utc).isoformat()}  |  Pre-silicon open-source flow")
    y -= 22
    c.setFont("Helvetica-Bold", 10)
    c.drawString(42, y, "Metric")
    c.drawString(240, y, "Measured / Parsed Value")
    y -= 6
    c.line(42, y, width - 42, y)
    y -= 14
    c.setFont("Helvetica", 9)
    for k, v in build_summary_rows(metrics):
        if y < 56:
            c.showPage()
            y = height - 48
            c.setFont("Helvetica", 9)
        c.drawString(42, y, k)
        c.drawString(240, y, v[:62])
        y -= 14
    y -= 10
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(42, max(y, 32), "*Power values are OpenSTA pre-silicon estimates, NOT measured silicon power.")
    c.save()
    return out_path


def export_offline_html(
    metrics: Dict[str, Any],
    out_path: Path,
    *,
    baseline_metrics: Optional[Dict[str, Any]] = None,
    title: str = "SiliconClosure Studio v6.0 — Offline Report",
) -> Path:
    """Standalone zero-dependency HTML report that opens via file://."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = build_summary_rows(metrics)
    layers = _g(metrics, "congestion", "layers") or []
    paths = metrics.get("critical_paths_setup") or []

    rows_html = "\n".join(
        f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>"
        for k, v in rows
    )
    layers_html = (
        "\n".join(
            f"<tr><td>{html.escape(str(l.get('layer')))}</td><td>{html.escape(str(l.get('dir','')))}</td>"
            f"<td>{l.get('resource','N/A')}</td><td>{l.get('demand','N/A')}</td>"
            f"<td>{l.get('usage_pct','N/A')}%</td><td>{l.get('overflow_total','N/A')}</td></tr>"
            for l in layers
        )
        if layers else "<tr><td colspan='6'>UNAVAILABLE — no congestion layer table in metrics.</td></tr>"
    )
    paths_html = (
        "\n".join(
            f"<tr><td>{html.escape(str(p.get('startpoint')))}</td>"
            f"<td>{html.escape(str(p.get('endpoint')))}</td>"
            f"<td>{html.escape(str(p.get('path_group')))}</td>"
            f"<td class='{'bad' if (p.get('slack_ns') or 0) < 0 else 'good'}'>{p.get('slack_ns')}</td>"
            f"<td>{p.get('logic_stages')}</td></tr>"
            for p in paths[:20]
        )
        if paths else "<tr><td colspan='5'>UNAVAILABLE — no setup critical paths parsed.</td></tr>"
    )
    diags = metrics.get("diagnostics") or []
    diags_html = "\n".join(f"<li>{html.escape(str(d))}</li>" for d in diags) or "<li>None recorded.</li>"

    compare_block = ""
    if baseline_metrics:
        bw = _g(baseline_metrics, "timing", "wns_setup_ns")
        cw = _g(metrics, "timing", "wns_setup_ns")
        bd = _g(baseline_metrics, "area", "die_area_um2")
        cd = _g(metrics, "area", "die_area_um2")
        area_delta = f"{((cd - bd) / bd) * 100:+.2f}%" if (bd and cd and bd > 0) else "N/A"
        wns_delta = f"{(cw - bw):+.4f} ns" if (bw is not None and cw is not None) else "N/A"
        compare_block = f"""
        <section class="card">
          <h2>Baseline vs Candidate Comparison</h2>
          <table>
            <tr><th>Metric</th><th>Baseline ({html.escape(str(baseline_metrics.get('run_id')))})</th><th>Candidate ({html.escape(str(metrics.get('run_id')))})</th><th>Delta</th></tr>
            <tr><td>Setup WNS</td><td>{bw}</td><td>{cw}</td><td>{wns_delta}</td></tr>
            <tr><td>Die Area (um&sup2;)</td><td>{bd}</td><td>{cd}</td><td>{area_delta}</td></tr>
          </table>
        </section>"""

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
  body {{ font-family: Segoe UI, Arial, sans-serif; background:#0d1117; color:#e6edf3; margin:0; padding:24px; }}
  h1 {{ color:#58a6ff; margin:0 0 4px; }}
  h2 {{ color:#79c0ff; margin:0 0 12px; font-size:1.1rem; }}
  .sub {{ color:#8b949e; font-size:0.9rem; margin-bottom:20px; }}
  .card {{ background:#161b22; border:1px solid #30363d; border-radius:8px; padding:16px; margin-bottom:16px; }}
  table {{ width:100%; border-collapse:collapse; font-size:0.9rem; }}
  th, td {{ text-align:left; padding:7px 10px; border-bottom:1px solid #21262d; }}
  th {{ color:#8b949e; width:36%; }}
  .good {{ color:#3fb950; font-weight:600; }}
  .bad {{ color:#f85149; font-weight:600; }}
  .warn {{ background:#2b1f0e; border:1px solid #d29922; padding:10px 14px; border-radius:6px; margin-bottom:16px; font-size:0.86rem; }}
</style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <div class="sub">Generated: {datetime.now(timezone.utc).isoformat()} | Standalone offline report (no server or internet required)</div>
  <div class="warn"><strong>Engineering Disclaimer:</strong> All power metrics are pre-silicon OpenSTA estimates (vectorless unless VCD/SAIF supplied), NOT measured silicon power. Open-source PDK flow is NOT foundry-qualified commercial signoff.</div>
  {compare_block}
  <section class="card"><h2>Measured / Parsed Run Metrics</h2><table>{rows_html}</table></section>
  <section class="card"><h2>Routing Congestion Layers</h2><table><thead><tr><th>Layer</th><th>Dir</th><th>Resource</th><th>Demand</th><th>Usage</th><th>Overflow</th></tr></thead><tbody>{layers_html}</tbody></table></section>
  <section class="card"><h2>Setup Critical Paths</h2><table><thead><tr><th>Startpoint</th><th>Endpoint</th><th>Group</th><th>Slack (ns)</th><th>Stages</th></tr></thead><tbody>{paths_html}</tbody></table></section>
  <section class="card"><h2>Diagnostics</h2><ul>{diags_html}</ul></section>
</body>
</html>
"""
    out_path.write_text(page, encoding="utf-8")
    return out_path


def export_all_formats(
    metrics: Dict[str, Any],
    out_dir: Path,
    *,
    prefix: str = "report",
    baseline_metrics: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    results: Dict[str, str] = {}
    results["json"] = str(export_json(metrics, out_dir / f"{prefix}.json"))
    results["csv"] = str(export_csv(metrics, out_dir / f"{prefix}.csv"))
    results["txt"] = str(export_txt(metrics, out_dir / f"{prefix}.txt"))
    results["html"] = str(export_offline_html(metrics, out_dir / f"{prefix}.html", baseline_metrics=baseline_metrics))
    if HAS_OPENPYXL:
        results["xlsx"] = str(export_xlsx(metrics, out_dir / f"{prefix}.xlsx"))
    if HAS_REPORTLAB:
        results["pdf"] = str(export_pdf(metrics, out_dir / f"{prefix}.pdf"))
    return results
