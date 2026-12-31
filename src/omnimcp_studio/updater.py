"""Lightweight GitHub Releases update checker (stdlib only, no extra deps)."""

from __future__ import annotations

import json
import re
import threading
import urllib.error
import urllib.request
from dataclasses import dataclass

from PySide6.QtCore import QObject, Signal

from . import __repo_url__, __version__

RELEASES_API_URL = "https://api.github.com/repos/marcoand75/omnimcp-studio/releases/latest"
RELEASES_PAGE_URL = f"{__repo_url__}/releases"
_SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$")


@dataclass(frozen=True)
class UpdateInfo:
    current: str
    latest: str
    url: str
    update_available: bool
    notes_summary: str = ""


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


def fetch_latest_release(current: str = __version__, timeout: float = 6.0) -> UpdateInfo:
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
    return UpdateInfo(
        current=current,
        latest=latest,
        url=html_url,
        update_available=is_newer_version(latest, current),
        notes_summary=summary,
    )


class UpdateChecker(QObject):
    """Run GitHub release checks off the UI thread and emit Qt signals."""

    checked = Signal(object)  # UpdateInfo
    failed = Signal(str)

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
