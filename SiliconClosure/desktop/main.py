# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/main.py — Desktop application entry point.
"""

from __future__ import annotations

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
    app = QApplication(sys.argv)
    app.setApplicationName(__app_name__)
    app.setApplicationVersion(__version_label__)
    try:
        win = SiliconClosureMainWindow()
        win.show()
        return app.exec()
    except Exception:
        tb = traceback.format_exc()
        QMessageBox.critical(None, f"{__app_name__} — Fatal Startup Error", tb)
        return 1


if __name__ == "__main__":
    sys.exit(main())
