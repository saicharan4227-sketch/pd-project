#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
render_gds_klayout.py
Headless KLayout GDSII -> PNG renderer.
Run inside the ORFS container with:
    python3 render_gds_klayout.py --gds path/to/6_final.gds --out path/to/out.png
or via klayout batch mode:
    klayout -zz -r render_gds_klayout.py -rd gds=... -rd out=...
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def render_with_klayout_py(gds_path: Path, out_path: Path, lyp_path: Path | None, width: int, height: int) -> None:
    import klayout.db as db
    import klayout.lay as lay

    out_path.parent.mkdir(parents=True, exist_ok=True)
    lv = lay.LayoutView()
    lv.load_layout(str(gds_path), 0)
    if lyp_path and lyp_path.is_file():
        lv.load_layer_props(str(lyp_path))
    lv.set_config("background-color", "#0d1117")
    lv.set_config("grid-visible", "false")
    lv.max_hier()
    lv.zoom_fit()
    lv.save_image(str(out_path), width, height)
    print(f"[render_gds_klayout] Saved {out_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gds", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--lyp", type=Path, default=None)
    ap.add_argument("--width", type=int, default=1400)
    ap.add_argument("--height", type=int, default=1400)
    args = ap.parse_args()

    if not args.gds.is_file():
        print(f"[render_gds_klayout] ERROR: GDS not found: {args.gds}", file=sys.stderr)
        sys.exit(1)

    render_with_klayout_py(args.gds, args.out, args.lyp, args.width, args.height)


if __name__ == "__main__":
    main()
