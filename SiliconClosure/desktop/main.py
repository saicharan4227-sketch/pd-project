# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/main.py — Desktop entry point (v5.0 Engineering Edition).
Supports optional `--open-project <name>` flag for instant project loading.
"""

from __future__ import annotations

import argparse
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from SiliconClosure import __app_name__, __version_label__  # noqa: E402
from SiliconClosure.desktop.main_window import SiliconClosureMainWindow  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--open-project", default=None)
    args, qt_args = ap.parse_known_args()

    app = QApplication([sys.argv[0]] + qt_args)
    app.setApplicationName(__app_name__)
    app.setApplicationVersion(__version_label__)
    try:
        win = SiliconClosureMainWindow(auto_open_project=args.open_project)
        win.show()
        return app.exec()
    except Exception:
        QMessageBox.critical(None, f"{__app_name__} — Fatal Startup Error", traceback.format_exc())
        return 1


if __name__ == "__main__":
    sys.exit(main())
