# SPDX-License-Identifier: MIT
"""
SiliconClosure/desktop/theme.py — Professional Dark & Light EDA themes.
"""

DARK_QSS = """
QMainWindow, QDialog, QWidget {
    background-color: #0e1116;
    color: #e6edf3;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 9.5pt;
}
QMenuBar {
    background-color: #161b22;
    color: #e6edf3;
    border-bottom: 1px solid #30363d;
}
QMenuBar::item:selected { background-color: #1f6feb; color: #ffffff; }
QMenu {
    background-color: #161b22;
    color: #e6edf3;
    border: 1px solid #30363d;
}
QMenu::item:selected { background-color: #1f6feb; }
QToolBar {
    background-color: #161b22;
    border-bottom: 1px solid #30363d;
    spacing: 4px;
    padding: 3px;
}
QToolButton {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 4px;
    padding: 4px 8px;
}
QToolButton:hover { background-color: #30363d; border-color: #58a6ff; }
QToolButton:pressed { background-color: #1f6feb; }
QDockWidget::title {
    background-color: #161b22;
    color: #79c0ff;
    padding: 5px 8px;
    font-weight: bold;
    border-bottom: 1px solid #30363d;
}
QTabWidget::pane {
    border: 1px solid #30363d;
    background-color: #0e1116;
}
QTabBar::tab {
    background-color: #161b22;
    color: #8b949e;
    padding: 6px 14px;
    border: 1px solid #30363d;
    border-bottom: none;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background-color: #0e1116;
    color: #58a6ff;
    font-weight: bold;
    border-top: 2px solid #58a6ff;
}
QTreeWidget, QTableWidget, QListWidget, QTextEdit, QPlainTextEdit {
    background-color: #0d1117;
    color: #e6edf3;
    border: 1px solid #30363d;
    gridline-color: #21262d;
    selection-background-color: #1f6feb;
}
QHeaderView::section {
    background-color: #161b22;
    color: #8b949e;
    padding: 5px;
    border: 1px solid #30363d;
    font-weight: bold;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #0d1117;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 4px;
    padding: 4px 6px;
}
QPushButton {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 4px;
    padding: 5px 12px;
}
QPushButton:hover { background-color: #30363d; border-color: #58a6ff; }
QPushButton#primaryBtn {
    background-color: #238636;
    border-color: #2ea043;
    color: #ffffff;
    font-weight: bold;
}
QPushButton#dangerBtn {
    background-color: #b62324;
    border-color: #da3633;
    color: #ffffff;
    font-weight: bold;
}
QStatusBar {
    background-color: #161b22;
    color: #8b949e;
    border-top: 1px solid #30363d;
}
QProgressBar {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 3px;
    text-align: center;
    color: #e6edf3;
}
QProgressBar::chunk { background-color: #238636; }
"""

LIGHT_QSS = """
QMainWindow, QDialog, QWidget {
    background-color: #f6f8fa;
    color: #1f2328;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 9.5pt;
}
QMenuBar, QToolBar, QStatusBar {
    background-color: #ffffff;
    color: #1f2328;
    border-color: #d0d7de;
}
QToolButton, QPushButton {
    background-color: #ffffff;
    color: #1f2328;
    border: 1px solid #d0d7de;
    border-radius: 4px;
    padding: 4px 10px;
}
QToolButton:hover, QPushButton:hover { background-color: #eef2f6; border-color: #0969da; }
QPushButton#primaryBtn {
    background-color: #1a7f37;
    color: #ffffff;
    font-weight: bold;
}
QPushButton#dangerBtn {
    background-color: #cf222e;
    color: #ffffff;
    font-weight: bold;
}
QDockWidget::title {
    background-color: #eaeef2;
    color: #0969da;
    padding: 5px 8px;
    font-weight: bold;
}
QTabBar::tab {
    background-color: #eaeef2;
    color: #57606a;
    padding: 6px 14px;
    border: 1px solid #d0d7de;
}
QTabBar::tab:selected {
    background-color: #ffffff;
    color: #0969da;
    font-weight: bold;
    border-top: 2px solid #0969da;
}
QTreeWidget, QTableWidget, QListWidget, QTextEdit, QPlainTextEdit,
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #ffffff;
    color: #1f2328;
    border: 1px solid #d0d7de;
    gridline-color: #eaeef2;
}
QHeaderView::section {
    background-color: #eaeef2;
    color: #1f2328;
    padding: 5px;
    border: 1px solid #d0d7de;
    font-weight: bold;
}
"""
