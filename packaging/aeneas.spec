# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller --onedir build spec for AENEAS (Windows, macOS .app, Linux)."""
from pathlib import Path
import sys

ROOT = Path(SPECPATH).parent
ICON_ICO = str(ROOT / "aeneas" / "brand" / "aeneas.ico")
ICON_PNG = str(ROOT / "aeneas" / "brand" / "aeneas.png")
ICON_ICNS = ROOT / "packaging" / "macos" / "AENEAS.icns"
WIN_VERSION = ROOT / "packaging" / "windows" / "version_info.txt"

a = Analysis(
    [str(ROOT / "packaging" / "aeneas_desktop.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / "aeneas" / "brand"), "aeneas/brand"),
    ],
    hiddenimports=[
        "aeneas",
        "aeneas.presets",
        "aeneas.rules",
        "aeneas.store",
        "aeneas.imap_sync",
        "aeneas.ui",
        "aeneas.license_guard",
        "aeneas.server",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "unittest", "test"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe_kwargs = dict(
    exclude_binaries=True,
    name="AENEAS",
    icon=ICON_ICO if sys.platform.startswith("win") else None,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)
if sys.platform.startswith("win") and WIN_VERSION.is_file():
    exe_kwargs["version"] = str(WIN_VERSION)

exe = EXE(pyz, a.scripts, [], **exe_kwargs)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="AENEAS",
)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="AENEAS.app",
        icon=str(ICON_ICNS) if ICON_ICNS.is_file() else ICON_PNG,
        bundle_identifier="com.tomeygeneral.aeneas",
        info_plist={
            "CFBundleDisplayName": "AENEAS",
            "CFBundleShortVersionString": "1.0.0",
            "LSApplicationCategoryType": "public.app-category.productivity",
            "NSHighResolutionCapable": True,
            "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True},
        },
    )
