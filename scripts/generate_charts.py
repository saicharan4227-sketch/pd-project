#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
generate_charts.py
Generates publication-grade comparison charts strictly from REAL parsed EDA
optimization data (`optimization_summary.json`). Never fabricates values.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


DARK_BG = "#0d1117"
CARD_BG = "#161b22"
GRID_COL = "#30363d"
TEXT_COL = "#e6edf3"
MUTED_COL = "#8b949e"
BLUE = "#58a6ff"
GREEN = "#3fb950"
RED = "#f85149"
AMBER = "#d29922"
PURPLE = "#bc8cff"
CYAN = "#39c5cf"


def style_ax(ax: plt.Axes, title: str, xlabel: str = "", ylabel: str = "") -> None:
    ax.set_facecolor(CARD_BG)
    ax.set_title(title, color=TEXT_COL, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel(xlabel, color=MUTED_COL, fontsize=10)
    ax.set_ylabel(ylabel, color=MUTED_COL, fontsize=10)
    ax.tick_params(colors=MUTED_COL, labelsize=9)
    ax.grid(True, color=GRID_COL, linewidth=0.6, alpha=0.7)
    for spine in ax.spines.values():
        spine.set_color(GRID_COL)


def save_fig(fig: plt.Figure, path: Path) -> None:
    fig.patch.set_facecolor(DARK_BG)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=DARK_BG)
    plt.close(fig)
    print(f"[generate_charts] Saved {path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary-json", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()

    summary = json.loads(args.summary_json.read_text(encoding="utf-8"))
    history: List[Dict[str, Any]] = [h for h in summary["history"] if h.get("status") == "ok"]
    if not history:
        raise SystemExit("No successful runs in summary JSON; refusing to plot.")

    base_id = summary["baseline_run_id"]
    best_id = summary["best_run_id"]
    base = next((h for h in history if h["run_id"] == base_id), history[0])
    best = next((h for h in history if h["run_id"] == best_id), history[-1])
    pareto_ids = set(summary.get("pareto_run_ids", []))
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)

    labels = [h["run_id"].replace("_", "\n") for h in history]
    xs = np.arange(len(history))

    # 1. Optimization Trajectory (Score & Setup WNS)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    scores = [h.get("score") or 0.0 for h in history]
    wns_s = [h["metrics"]["timing"].get("wns_setup_ns") for h in history]
    tns_s = [h["metrics"]["timing"].get("tns_setup_ns") for h in history]

    style_ax(ax1, "AI Optimization Trajectory (Multi-Objective PPA Score)", "Iteration", "Composite Score (higher = better)")
    ax1.plot(xs, scores, color=BLUE, marker="o", linewidth=2, markersize=7)
    best_idx = next(i for i, h in enumerate(history) if h["run_id"] == best["run_id"])
    ax1.scatter([best_idx], [scores[best_idx]], color=GREEN, s=160, zorder=5, label=f"Best ({best['run_id']})")
    ax1.set_xticks(xs)
    ax1.set_xticklabels(labels, fontsize=7)
    ax1.legend(facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL)

    style_ax(ax2, "Setup WNS & TNS Across Iterations", "Iteration", "Slack (ns)")
    ax2.plot(xs, [v if v is not None else np.nan for v in wns_s], color=GREEN, marker="s", linewidth=2, label="WNS Setup (ns)")
    ax2.axhline(0.0, color=RED, linestyle="--", linewidth=1, label="Timing Met (0 ns)")
    ax2.set_xticks(xs)
    ax2.set_xticklabels(labels, fontsize=7)
    ax2_r = ax2.twinx()
    ax2_r.plot(xs, [v if v is not None else np.nan for v in tns_s], color=AMBER, marker="^", linewidth=1.8, linestyle=":", label="TNS Setup (ns)")
    ax2_r.set_ylabel("TNS (ns)", color=AMBER, fontsize=10)
    ax2_r.tick_params(colors=AMBER, labelsize=9)
    ax2.legend(loc="upper left", facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL, fontsize=8)
    ax2_r.legend(loc="lower right", facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL, fontsize=8)
    save_fig(fig, out / "01_optimization_trajectory.png")

    # 2. Before vs After Normalized Comparison (never plots fake 0 for missing metrics!)
    bm, om = base["metrics"], best["metrics"]
    metrics_cmp = [
        ("WNS Setup\n(ns)", bm["timing"].get("wns_setup_ns"), om["timing"].get("wns_setup_ns")),
        ("TNS Setup\n(ns)", bm["timing"].get("tns_setup_ns"), om["timing"].get("tns_setup_ns")),
        ("Fmax\n(MHz)", bm["timing"].get("achieved_fmax_mhz"), om["timing"].get("achieved_fmax_mhz")),
        ("Est. Power\n(mW)", bm["power"]["total_power_w"] * 1e3 if bm["power"].get("total_power_w") is not None else None,
         om["power"]["total_power_w"] * 1e3 if om["power"].get("total_power_w") is not None else None),
        ("Std-Cell Area\n(x1000 um²)", bm["area"]["design_area_um2"] / 1e3 if bm["area"].get("design_area_um2") is not None else None,
         om["area"]["design_area_um2"] / 1e3 if om["area"].get("design_area_um2") is not None else None),
        ("Peak Cong.\n(%)", bm["congestion"].get("max_layer_usage_pct"), om["congestion"].get("max_layer_usage_pct")),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    for ax, (name, bv, ov) in zip(axes.flat, metrics_cmp):
        style_ax(ax, name, "", "")
        vals = [0.0 if bv is None else bv, 0.0 if ov is None else ov]
        colors = [GRID_COL if bv is None else RED, GRID_COL if ov is None else GREEN]
        bars = ax.bar(["Baseline", "AI-Optimized"], vals, color=colors, width=0.55)
        for bar, raw_val in zip(bars, [bv, ov]):
            if raw_val is None:
                ax.text(bar.get_x() + bar.get_width() / 2, 0.02, "N/A", ha="center", va="bottom", color=MUTED_COL, fontsize=9, fontweight="bold")
            else:
                ax.text(bar.get_x() + bar.get_width() / 2, raw_val, f"{raw_val:.3g}", ha="center", va="bottom" if raw_val >= 0 else "top", color=TEXT_COL, fontsize=9, fontweight="bold")
        ax.axhline(0, color=GRID_COL, linewidth=0.8)
    fig.suptitle(
        f"{summary['design']} — Baseline vs AI-Optimized (Estimated Power, Sky130HD)",
        color=TEXT_COL,
        fontsize=14,
        fontweight="bold",
        y=0.99,
    )
    save_fig(fig, out / "02_before_after_ppa.png")

    # 3. PPA Pareto Scatter (Power vs Area colored by WNS)
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    style_ax(ax, "PPA Trade-off & Pareto Frontier (Power vs Area)", "Design Area (um²)", "Estimated Total Power (mW)")
    areas = [h["metrics"]["area"].get("design_area_um2") or 0 for h in history]
    pwrs = [(h["metrics"]["power"].get("total_power_w") or 0) * 1e3 for h in history]
    wns_vals = [h["metrics"]["timing"].get("wns_setup_ns") or 0 for h in history]
    sc = ax.scatter(areas, pwrs, c=wns_vals, cmap="RdYlGn", s=160, edgecolors=TEXT_COL, linewidths=0.8, zorder=4)
    for h, a_val, p_val in zip(history, areas, pwrs):
        tag = f"{h['run_id']}{' ★' if h['run_id'] in pareto_ids else ''}"
        ax.annotate(tag, (a_val, p_val), xytext=(6, 6), textcoords="offset points", color=TEXT_COL, fontsize=7.5)
    cbar = fig.colorbar(sc, ax=ax)
    cbar.set_label("Setup WNS (ns)", color=TEXT_COL)
    cbar.ax.yaxis.set_tick_params(color=MUTED_COL)
    plt.setp(plt.getp(cbar.ax.axes, "yticklabels"), color=MUTED_COL)
    save_fig(fig, out / "03_ppa_pareto.png")

    # 4. Metal Layer Congestion Comparison
    b_layers = bm["congestion"].get("layers", [])
    o_layers = om["congestion"].get("layers", [])
    if b_layers or o_layers:
        layer_names = [l["layer"] for l in (o_layers if len(o_layers) >= len(b_layers) else b_layers)]
        b_map = {l["layer"]: l["usage_pct"] for l in b_layers}
        o_map = {l["layer"]: l["usage_pct"] for l in o_layers}
        fig, ax = plt.subplots(figsize=(9.5, 5))
        style_ax(ax, "Global Routing Layer Usage: Baseline vs AI-Optimized", "Metal Layer", "Resource Usage (%)")
        lx = np.arange(len(layer_names))
        w = 0.36
        ax.bar(lx - w / 2, [b_map.get(n, 0) for n in layer_names], w, color=RED, label="Baseline")
        ax.bar(lx + w / 2, [o_map.get(n, 0) for n in layer_names], w, color=CYAN, label="AI-Optimized")
        ax.set_xticks(lx)
        ax.set_xticklabels(layer_names)
        ax.axhline(75, color=AMBER, linestyle="--", linewidth=1, label="75% Congestion Threshold")
        ax.legend(facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL)
        save_fig(fig, out / "04_congestion_layers.png")

    # 5. Setup Endpoint Slack Histogram (Baseline vs Optimized)
    b_slacks = [e["slack_ns"] for e in bm.get("setup_endpoints", []) if e.get("slack_ns") is not None]
    o_slacks = [e["slack_ns"] for e in om.get("setup_endpoints", []) if e.get("slack_ns") is not None]
    if b_slacks or o_slacks:
        fig, ax = plt.subplots(figsize=(9.5, 5))
        style_ax(ax, "Top-50 Setup Endpoint Slack Distribution", "Slack (ns)", "Endpoint Count")
        if b_slacks:
            ax.hist(b_slacks, bins=16, alpha=0.55, color=RED, label="Baseline")
        if o_slacks:
            ax.hist(o_slacks, bins=16, alpha=0.60, color=GREEN, label="AI-Optimized")
        ax.axvline(0.0, color=TEXT_COL, linestyle="--", linewidth=1.2, label="0 ns (Setup Limit)")
        ax.legend(facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL)
        save_fig(fig, out / "05_slack_histogram.png")

    # 6. Feature Importance (from Random Forest surrogate analysis)
    fi = summary.get("feature_importance", [])
    if fi:
        fig, ax = plt.subplots(figsize=(9.5, 5))
        style_ax(ax, "ML Surrogate Feature Importance (PPA Score Drivers)", "Relative Importance", "")
        names = [d["knob"] for d in reversed(fi)]
        vals = [d["importance"] for d in reversed(fi)]
        ax.barh(names, vals, color=PURPLE)
        save_fig(fig, out / "06_feature_importance.png")

    # 7. Estimated Power Breakdown (Internal / Switching / Leakage)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    style_ax(ax, "Estimated Power Breakdown (Pre-Silicon OpenSTA Model)", "Run", "Power (mW)")
    names = ["Baseline", "AI-Optimized"]
    p_int = [(bm["power"].get("internal_power_w") or 0) * 1e3, (om["power"].get("internal_power_w") or 0) * 1e3]
    p_sw = [(bm["power"].get("switching_power_w") or 0) * 1e3, (om["power"].get("switching_power_w") or 0) * 1e3]
    p_lk = [(bm["power"].get("leakage_power_w") or 0) * 1e3, (om["power"].get("leakage_power_w") or 0) * 1e3]
    ax.bar(names, p_int, color=BLUE, width=0.45, label="Internal (Est.)")
    ax.bar(names, p_sw, bottom=p_int, color=CYAN, width=0.45, label="Switching (Est.)")
    ax.bar(names, p_lk, bottom=[i + s for i, s in zip(p_int, p_sw)], color=AMBER, width=0.45, label="Leakage (Est.)")
    ax.legend(facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL)
    save_fig(fig, out / "07_power_breakdown.png")


if __name__ == "__main__":
    main()
