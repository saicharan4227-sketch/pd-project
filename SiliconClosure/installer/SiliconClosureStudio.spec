# -*- mode: python ; coding: utf-8 -*-
# PyInstaller specification for SiliconClosure Studio v6.0 Engineering Edition
from pathlib import Path

repo_root = Path(SPECPATH).resolve().parents[1]

datas = [
    (str(repo_root / "flows"), "flows"),
    (str(repo_root / "schemas"), "schemas"),
    (str(repo_root / "rtl"), "rtl"),
    (str(repo_root / "configs"), "configs"),
    (str(repo_root / "scripts"), "scripts"),
    (str(repo_root / "ptc"), "ptc"),
    (str(repo_root / "verified_outputs"), "verified_outputs"),
    (str(repo_root / "desktop" / "app.ico"), "desktop"),
]

hiddenimports = [
    "SiliconClosure",
    "SiliconClosure.application.flow_runner",
    "SiliconClosure.database.store",
    "SiliconClosure.design_import.validator",
    "SiliconClosure.optimization.engine",
    "SiliconClosure.optimization.workspace_runner",
    "SiliconClosure.reporting.exporter",
    "SiliconClosure.runtime.manager",
    "SiliconClosure.settings",
    "SiliconClosure.settings.manager",
    "SiliconClosure.timing.feasibility",
    "SiliconClosure.timing.path_browser",
    "SiliconClosure.timing.stage_validation",
    "SiliconClosure.verification.checker",
    "SiliconClosure.verification.runner",
    "SiliconClosure.visualization.def_parser",
    "SiliconClosure.desktop.dialogs",
    "SiliconClosure.desktop.main_window",
    "SiliconClosure.desktop.layout_viewer",
    "SiliconClosure.desktop.project_wizard",
    "SiliconClosure.desktop.theme",
    "matplotlib.backends.backend_qtagg",
    "openpyxl",
    "reportlab",
    "jsonschema",
    "yaml",
    "psutil",
    "sqlite3",
]

a = Analysis(
    [str(repo_root / "SiliconClosure" / "desktop" / "main.py")],
    pathex=[str(repo_root), str(repo_root / "scripts")],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "PyQt5", "PyQt6", "tensorflow", "keras", "playwright", "cv2"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="SiliconClosure-Studio-6.0",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=str(repo_root / "desktop" / "app.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="SiliconClosure-Studio-6.0",
)
