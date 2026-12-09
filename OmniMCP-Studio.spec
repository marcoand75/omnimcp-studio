# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build specification for OmniMCP-Studio.

Portable: every path is derived from this file's location (SPECPATH), so the
build works on any machine and in CI.

Usage:
    scripts\\build.bat
    .venv\\Scripts\\pyinstaller.exe --noconfirm --clean OmniMCP-Studio.spec

Output: ``dist\\OmniMCP-Studio\\OmniMCP-Studio.exe`` (onedir folder).
"""
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

ROOT = Path(SPECPATH).resolve()
RESOURCES = ROOT / "src" / "omnimcp_studio" / "resources"

hiddenimports = ["PySide6.QtCharts"]
hiddenimports += collect_submodules("omnimcp")
hiddenimports += collect_submodules("omnimcp_studio")


a = Analysis(
    [str(ROOT / "src" / "omnimcp_studio" / "__main__.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=[(str(RESOURCES / "icon.ico"), "omnimcp_studio/resources")],
    hiddenimports=hiddenimports,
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
    name="OmniMCP-Studio",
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
    icon=[str(RESOURCES / "icon.ico")],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="OmniMCP-Studio",
)