"""GitHub Releases update checker, verified downloader, and safe self-updater."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from . import __repo_url__, __version__

RELEASES_API_URL = "https://api.github.com/repos/marcoand75/omnimcp-studio/releases/latest"
RELEASES_PAGE_URL = f"{__repo_url__}/releases"
_ALLOWED_ASSET_PREFIXES = (
    "https://github.com/marcoand75/omnimcp-studio/releases/download/",
    "https://objects.githubusercontent.com/",
)
_SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$")


@dataclass(frozen=True)
class UpdateInfo:
    current: str
    latest: str
    url: str
    update_available: bool
    notes_summary: str = ""
    zip_url: str = ""
    zip_sha_url: str = ""
    installer_url: str = ""
    installer_sha_url: str = ""

    @property
    def has_package_asset(self) -> bool:
        return bool(self.zip_url or self.installer_url)


def parse_semver(text: str) -> tuple[int, int, int, int] | None:
    """Return comparable tuple (major, minor, patch, is_final) or None."""
    match = _SEMVER_RE.match((text or "").strip())
    if not match:
        return None
    major, minor, patch = int(match.group(1)), int(match.group(2)), int(match.group(3))
    is_final = 0 if match.group(4) else 1
    return (major, minor, patch, is_final)


def is_newer_version(latest: str, current: str) -> bool:
    """Return True when ``latest`` is strictly newer than ``current``."""
    lat = parse_semver(latest)
    cur = parse_semver(current)
    if lat is None or cur is None:
        return False
    return lat > cur


def _safe_release_url(candidate: str) -> str:
    url = (candidate or "").strip()
    if url.startswith("https://github.com/marcoand75/omnimcp-studio/"):
        return url
    return RELEASES_PAGE_URL


def _safe_asset_url(candidate: str) -> str:
    url = (candidate or "").strip()
    if url.startswith(_ALLOWED_ASSET_PREFIXES):
        return url
    return ""


def _pick_release_assets(assets: list[dict]) -> dict[str, str]:
    """Identify portable ZIP, Inno Setup installer, and matching .sha256 URLs."""
    by_name: dict[str, str] = {}
    for item in assets or []:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        url = _safe_asset_url(str(item.get("browser_download_url") or ""))
        if name and url:
            by_name[name.lower()] = url

    found = {
        "zip_url": "",
        "zip_sha_url": "",
        "installer_url": "",
        "installer_sha_url": "",
    }
    for lname, url in by_name.items():
        if lname.endswith("-win64.zip") and "omnimcp-studio" in lname:
            found["zip_url"] = url
            found["zip_sha_url"] = by_name.get(f"{lname}.sha256", "")
        elif (lname.endswith("-setup.exe") or lname.endswith("-win64-setup.exe")) and "omnimcp-studio" in lname:
            found["installer_url"] = url
            found["installer_sha_url"] = by_name.get(f"{lname}.sha256", "")
    return found


def fetch_latest_release(current: str = __version__, timeout: float = 8.0) -> UpdateInfo:
    """Fetch latest public GitHub release metadata synchronously."""
    req = urllib.request.Request(
        RELEASES_API_URL,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"OmniMCP-Studio/{current}",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    tag = str(data.get("tag_name") or "").strip()
    latest = tag.lstrip("vV") or current
    html_url = _safe_release_url(str(data.get("html_url") or ""))
    body = str(data.get("body") or "").strip()
    summary = "\n".join(line for line in body.splitlines()[:8]).strip()
    assets = _pick_release_assets(data.get("assets") or [])
    return UpdateInfo(
        current=current,
        latest=latest,
        url=html_url,
        update_available=is_newer_version(latest, current),
        notes_summary=summary,
        **assets,
    )


def verify_sha256_file(target: Path, expected_sha_text: str) -> bool:
    """Verify ``target`` SHA-256 hex digest against `.sha256` content."""
    tokens = (expected_sha_text or "").strip().split()
    if not tokens:
        return False
    expected = tokens[0].lower()
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        return False
    hasher = hashlib.sha256()
    with target.open("rb") as fh:
        while chunk := fh.read(1024 * 256):
            hasher.update(chunk)
    return hasher.hexdigest().lower() == expected


def _download_file(url: str, dest: Path, timeout: float = 45.0) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": f"OmniMCP-Studio/{__version__}"})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=timeout) as resp, tmp.open("wb") as out:  # noqa: S310
        while chunk := resp.read(1024 * 256):
            out.write(chunk)
    os.replace(tmp, dest)
    return dest


def download_release_asset(
    info: UpdateInfo,
    dest_dir: Path,
    *,
    prefer_installer: bool = False,
) -> Path:
    """Download the verified release archive or installer into ``dest_dir``."""
    if prefer_installer and info.installer_url:
        asset_url, sha_url = info.installer_url, info.installer_sha_url
    elif info.zip_url:
        asset_url, sha_url = info.zip_url, info.zip_sha_url
    elif info.installer_url:
        asset_url, sha_url = info.installer_url, info.installer_sha_url
    else:
        raise ValueError("No official download asset found in release")

    if not asset_url.startswith(_ALLOWED_ASSET_PREFIXES):
        raise ValueError(f"Blocked untrusted download URL: {asset_url}")

    filename = Path(urllib.request.urlparse(asset_url).path).name or f"OmniMCP-Studio-v{info.latest}.zip"
    target = _download_file(asset_url, dest_dir / filename)

    if sha_url:
        sha_path = _download_file(sha_url, dest_dir / f"{filename}.sha256", timeout=15.0)
        if not verify_sha256_file(target, sha_path.read_text(encoding="utf-8", errors="replace")):
            target.unlink(missing_ok=True)
            raise ValueError("SHA-256 verification failed for downloaded package")

    return target


def launch_staged_update(package_path: Path, app_dir: Path, exe_path: Path) -> None:
    """Launch a detached updater for frozen builds and preserve user data."""
    if package_path.suffix.lower() == ".exe":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        subprocess.Popen([str(package_path), "/SP-"], creationflags=flags, close_fds=True)  # noqa: S603
        return

    staging_root = package_path.parent / "stage"
    script_path = package_path.parent / "apply_update.ps1"
    pid = os.getpid()
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$pidWait = {pid}
for ($i = 0; $i -lt 60; $i++) {{
    if (-not (Get-Process -Id $pidWait -ErrorAction SilentlyContinue)) {{ break }}
    Start-Sleep -Milliseconds 250
}}
if (Test-Path '{staging_root}') {{ Remove-Item -Recurse -Force '{staging_root}' }}
Expand-Archive -Path '{package_path}' -DestinationPath '{staging_root}' -Force
$inner = Get-ChildItem -Path '{staging_root}' -Directory | Select-Object -First 1
$src = if ($inner -and (Test-Path (Join-Path $inner.FullName 'OmniMCP-Studio.exe'))) {{ $inner.FullName }} else {{ '{staging_root}' }}
Get-ChildItem -Path $src -Force | ForEach-Object {{
    if ($_.Name -in @('omnimcp', 'qdrant_data', 'tool_offloaded_data')) {{ return }}
    Copy-Item -Path $_.FullName -Destination '{app_dir}' -Recurse -Force
}}
if (Test-Path '{exe_path}') {{ Start-Process -FilePath '{exe_path}' }}
"""
    script_path.write_text(ps_script.strip() + "\n", encoding="utf-8")
    flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
    subprocess.Popen(  # noqa: S603
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script_path)],
        creationflags=flags,
        close_fds=True,
    )


class UpdateChecker(QObject):
    """Run GitHub release checks and downloads off the UI thread."""

    checked = Signal(object)  # UpdateInfo
    failed = Signal(str)
    downloaded = Signal(str)  # local file path
    download_failed = Signal(str)

    def __init__(self, current: str = __version__, parent=None) -> None:
        super().__init__(parent)
        self._current = current
        self._busy = False

    def check_async(self) -> bool:
        if self._busy:
            return False
        self._busy = True

        def _worker() -> None:
            try:
                info = fetch_latest_release(self._current)
                self.checked.emit(info)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
                self.failed.emit(str(exc))
            finally:
                self._busy = False

        threading.Thread(target=_worker, daemon=True, name="omnimcp-updater").start()
        return True

    def download_async(self, info: UpdateInfo, dest_dir: Path, *, prefer_installer: bool = False) -> bool:
        if self._busy:
            return False
        self._busy = True

        def _worker() -> None:
            try:
                path = download_release_asset(info, dest_dir, prefer_installer=prefer_installer)
                self.downloaded.emit(str(path))
            except Exception as exc:  # noqa: BLE001
                self.download_failed.emit(str(exc))
            finally:
                self._busy = False

        threading.Thread(target=_worker, daemon=True, name="omnimcp-downloader").start()
        return True
