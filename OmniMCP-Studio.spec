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

# Bundle vendor/omnimcp sources (excluding caches and personal configs) so the
# packaged executable's first-run setup wizard can create a fresh deployment.
_VENDOR_SRC = ROOT / "vendor" / "omnimcp"
_SKIP_DIRS = {".venv", "__pycache__", ".git", ".pytest_cache", ".github", "dist", "qdrant_data", "tool_offloaded_data"}
_SKIP_FILES = {"mcp-servers.json", "mcp_config.json", ".env", "mcp-servers.env"}
vendor_datas = []
if _VENDOR_SRC.is_dir():
    for _file in _VENDOR_SRC.rglob("*"):
        if not _file.is_file():
            continue
        _rel = _file.relative_to(_VENDOR_SRC)
        if any(part in _SKIP_DIRS for part in _rel.parts):
            continue
        if _file.name in _SKIP_FILES or _file.suffix in (".pyc", ".pyo", ".bak"):
            continue
        _dest = str((Path("vendor") / "omnimcp" / _rel.parent).as_posix())
        vendor_datas.append((str(_file), _dest))


# Bundle root license and documentation notices alongside the executable so
# distributed binaries always satisfy MIT attribution requirements.
notice_datas = []
for _doc in ("LICENSE", "NOTICE.md", "THIRD-PARTY-NOTICES.txt", "README.md", "README.it.md"):
    _path = ROOT / _doc
    if _path.is_file():
        notice_datas.append((str(_path), "."))

_VERSION_FILE = ROOT / "packaging" / "version_info.txt"

a = Analysis(
    [str(ROOT / "src" / "omnimcp_studio" / "__main__.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=[(str(RESOURCES / "icon.ico"), "omnimcp_studio/resources"), *notice_datas, *vendor_datas],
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
    version=str(_VERSION_FILE) if _VERSION_FILE.is_file() else None,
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