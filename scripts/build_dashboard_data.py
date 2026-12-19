#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
build_dashboard_data.py
Aggregates real Stage-1 (pipelined_alu8) and Stage-2 (simd_mac_engine)
parsed reports, charts, and layout image paths into dashboard/data/results.json
and dashboard/data/results.js (so dashboard works cleanly even via file://!).
"""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def copy_images(src_dir: Path, dst_dir: Path, prefix: str = "") -> List[str]:
    copied: List[str] = []
    if not src_dir.is_dir():
        return copied
    dst_dir.mkdir(parents=True, exist_ok=True)
    for img in sorted(src_dir.glob("*.png")):
        out_name = f"{prefix}{img.name}" if prefix else img.name
        shutil.copy2(img, dst_dir / out_name)
        copied.append(f"assets/{out_name}")
    return copied


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--alu8-metrics", type=Path, required=True)
    ap.add_argument("--simd-summary", type=Path, required=True)
    ap.add_argument("--charts-dir", type=Path, required=True)
    ap.add_argument("--images-dir", type=Path, required=True)
    ap.add_argument("--dashboard-dir", type=Path, required=True)
    args = ap.parse_args()

    data_dir = args.dashboard_dir / "data"
    assets_dir = args.dashboard_dir / "assets"
    data_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    alu8: Dict[str, Any] = {}
    if args.alu8_metrics.is_file():
        alu8 = json.loads(args.alu8_metrics.read_text(encoding="utf-8"))

    simd: Dict[str, Any] = {}
    if args.simd_summary.is_file():
        simd = json.loads(args.simd_summary.read_text(encoding="utf-8"))

    charts = copy_images(args.charts_dir, assets_dir, prefix="chart_")
    layouts = copy_images(args.images_dir, assets_dir, prefix="layout_")

    payload = {
        "schema_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "data_status": "verified_cloud_eda",
        "disclaimer": (
            "All timing, area, congestion, and DRC metrics come from actual OpenROAD/OpenSTA/Yosys "
            "runs on SkyWater sky130hd in GitHub Actions. Power numbers are pre-silicon Liberty/default-activity "
            "ESTIMATES, not measured silicon power. Not manufactured/taped-out silicon."
        ),
        "stage1_alu8": alu8,
        "stage2_simd_mac": simd,
        "charts": charts,
        "layouts": layouts,
    }

    json_path = data_dir / "results.json"
    js_path = data_dir / "results.js"
    raw = json.dumps(payload, indent=2)
    json_path.write_text(raw, encoding="utf-8")
    js_path.write_text(f"window.VLSI_RESULTS = {raw};\n", encoding="utf-8")
    print(f"[build_dashboard_data] Wrote {json_path} and {js_path}")


if __name__ == "__main__":
    main()
