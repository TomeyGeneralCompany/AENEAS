# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller --onedir build spec for WALT Mail (Windows, macOS .app, Linux)."""

from pathlib import Path
import sys

ROOT = Path(SPECPATH).parent

a = Analysis(
    [str(ROOT / "packaging" / "walt_mail_desktop.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / "walt_mail" / "brand"), "walt_mail/brand"),
    ],
    hiddenimports=[
        "walt_mail",
        "walt_mail.presets",
        "walt_mail.rules",
        "walt_mail.store",
        "walt_mail.imap_sync",
        "walt_mail.ui",
        "walt_mail.server",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "unittest", "test"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="WALT-Mail",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="WALT-Mail",
)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="WALT Mail.app",
        bundle_identifier="com.tomeygeneral.waltmail",
    )
