# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for SmartSort (Windows GUI)."""

from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files

# SPECPATH is injected by PyInstaller when this spec runs (directory containing the .spec file).
ROOT = Path(SPECPATH).resolve()

datas = collect_data_files("customtkinter")
datas += collect_data_files("lucide")
datas += collect_data_files("lucide.data")
datas += [(str(ROOT / "packaging" / "default_config.json"), ".")]
datas += [(str(ROOT / "assets"), "assets")]

a = Analysis(
    [str(ROOT / "src" / "main.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "customtkinter",
        "PIL",
        "PIL._tkinter_finder",
        "cairosvg",
        "cairo",
        "lucide",
        "watchdog",
        "yaml",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="SmartSort",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ROOT / "assets" / "icons" / "SmartSortLogo.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="SmartSort",
)
