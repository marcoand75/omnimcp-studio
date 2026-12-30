"""Non-blocking network monitor, LAN URL discovery, and client snippets."""

from __future__ import annotations

import json
import socket
import threading
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, QTimer, Signal

from .config import AppPaths


def is_wildcard_host(host: str) -> bool:
    return (host or "").strip() in ("", "0.0.0.0", "::", "[::]")


def local_lan_ips() -> list[str]:
    """Return likely non-loopback IPv4 addresses for LAN sharing."""
    ips: list[str] = []
    # UDP socket connect does not send packets; OS selects the default route IP.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(0.2)
            sock.connect(("8.8.8.8", 80))
            primary = sock.getsockname()[0]
            if primary and not primary.startswith("127."):
                ips.append(primary)
    except OSError:
        pass

    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = str(info[4][0])
            if ip and not ip.startswith("127.") and not ip.startswith("169.254.") and ip not in ips:
                ips.append(ip)
    except OSError:
        pass
    return ips


def display_urls(host: str, port: int, transport: str = "http") -> dict[str, Any]:
    """Build clear local/LAN/health/stats URLs for display and polling."""
    clean_host = (host or "127.0.0.1").strip()
    if transport != "http":
        return {
            "transport": "stdio",
            "is_network": False,
            "base_url": "",
            "local_url": "stdio",
            "lan_url": "",
            "lan_ips": [],
            "health_url": "",
            "stats_url": "",
        }
    wildcard = is_wildcard_host(clean_host)
    probe_host = "127.0.0.1" if wildcard else clean_host
    if ":" in probe_host and not probe_host.startswith("["):
        probe_host = f"[{probe_host}]"
    base_url = f"http://{probe_host}:{port}"
    local_url = f"{base_url}/mcp"
    ips = local_lan_ips() if wildcard else ([clean_host] if clean_host not in ("127.0.0.1", "localhost", "::1") else [])
    lan_url = f"http://{ips[0]}:{port}/mcp" if ips else ""
    return {
        "transport": "http",
        "is_network": wildcard or clean_host not in ("127.0.0.1", "localhost", "::1"),
        "base_url": base_url,
        "local_url": local_url,
        "lan_url": lan_url,
        "lan_ips": ips,
        "health_url": f"{base_url}/health",
        "stats_url": f"{base_url}/stats",
    }


def client_config_snippets(mcp_url: str, auth_token: str = "") -> dict[str, str]:
    """Ready-to-paste MCP client configuration snippets."""
    headers = {"Authorization": f"Bearer {auth_token}"} if auth_token else {}
    opencode_entry: dict[str, Any] = {
        "type": "remote",
        "url": mcp_url,
        "enabled": True,
    }
    if headers:
        opencode_entry["headers"] = {"Authorization": "Bearer {env:OMNIMCP_AUTH_TOKEN}"}

    generic_entry: dict[str, Any] = {"url": mcp_url}
    if headers:
        generic_entry["headers"] = {"Authorization": "Bearer YOUR_OMNIMCP_AUTH_TOKEN"}

    return {
        "opencode": json.dumps({"mcp": {"omnimcp": opencode_entry}}, indent=2),
        "generic": json.dumps({"mcpServers": {"omnimcp": generic_entry}}, indent=2),
        "curl": (
            f'curl -s {mcp_url.replace("/mcp", "/health")}'
            + (' && curl -s -H "Authorization: Bearer YOUR_TOKEN" ' + mcp_url.replace("/mcp", "/stats") if auth_token
               else ' && curl -s ' + mcp_url.replace("/mcp", "/stats"))
        ),
    }


def _http_get_json(url: str, auth_token: str = "", timeout: float = 1.5) -> tuple[int, dict | None, str]:
    headers = {"Accept": "application/json"}
    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw), ""
    except urllib.error.HTTPError as exc:
        return exc.code, None, f"HTTP {exc.code}"
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        return 0, None, str(exc)
    except ValueError as exc:
        return 0, None, f"JSON: {exc}"


def probe_endpoint(host: str, port: int, auth_token: str = "", timeout: float = 1.5) -> dict[str, Any]:
    """Probe OmniMCP HTTP /health and /stats endpoints synchronously (call from worker thread)."""
    urls = display_urls(host, port, "http")
    health_code, health_data, health_err = _http_get_json(urls["health_url"], auth_token="", timeout=timeout)
    if health_code != 200 or not isinstance(health_data, dict):
        return {
            "reachable": False,
            "health": None,
            "stats": None,
            "auth_error": False,
            "error": health_err or f"HTTP {health_code}",
            "urls": urls,
        }

    stats_code, stats_data, stats_err = _http_get_json(urls["stats_url"], auth_token=auth_token, timeout=timeout)
    return {
        "reachable": True,
        "health": health_data,
        "stats": stats_data if (stats_code == 200 and isinstance(stats_data, dict)) else None,
        "auth_error": stats_code == 401,
        "error": "" if stats_code == 200 else (stats_err or f"HTTP {stats_code}"),
        "urls": urls,
    }


def read_local_usage_stats(paths: AppPaths) -> dict[str, Any] | None:
    """Read persisted usage_stats.json from disk when the HTTP server is stopped."""
    env = paths.read_env_file(paths.env_file)
    custom = env.get("USAGE_STATS_PATH", "").strip()
    if custom:
        candidate = Path(custom)
        if not candidate.is_absolute():
            candidate = Path(paths.omnimcp_dir) / candidate
    else:
        candidate = paths.offloaded_path().resolve().parent / "usage_stats.json"
    if not candidate.exists():
        return None
    try:
        data = json.loads(candidate.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(data, dict):
        return None

    # Normalize raw persisted file into the same snapshot shape returned by /stats.
    servers_out: dict[str, dict[str, Any]] = {}
    total_ms_all = 0.0
    total_indexed_tools = 0
    for name, raw in (data.get("servers") or {}).items():
        if not isinstance(raw, dict):
            continue
        calls = int(raw.get("calls", 0) or 0)
        total_ms = float(raw.get("total_ms", 0.0) or 0.0)
        indexed_tools = int(raw.get("indexed_tools", 0) or 0)
        total_ms_all += total_ms
        total_indexed_tools += indexed_tools
        servers_out[name] = {
            "server": name,
            "state": "stopped",
            "indexed": indexed_tools > 0,
            "indexed_tools": indexed_tools,
            "calls": calls,
            "ok": int(raw.get("ok", 0) or 0),
            "errors": int(raw.get("errors", 0) or 0),
            "avg_ms": round(total_ms / calls, 1) if calls else 0.0,
            "last_used": raw.get("last_used", ""),
            "last_tool": raw.get("last_tool", ""),
            "last_error": raw.get("last_error", ""),
        }

    top_tools = []
    for tl in (data.get("tools") or {}).values():
        if not isinstance(tl, dict):
            continue
        calls = int(tl.get("calls", 0) or 0)
        total_ms = float(tl.get("total_ms", 0.0) or 0.0)
        top_tools.append({
            "server": tl.get("server", ""),
            "tool": tl.get("tool", ""),
            "calls": calls,
            "ok": int(tl.get("ok", 0) or 0),
            "errors": int(tl.get("errors", 0) or 0),
            "avg_ms": round(total_ms / calls, 1) if calls else 0.0,
            "last_used": tl.get("last_used", ""),
            "last_error": tl.get("last_error", ""),
        })
    top_tools.sort(key=lambda item: (-item["calls"], item["server"], item["tool"]))

    total_calls = int(data.get("total_tool_calls", 0) or 0)
    total_errors = int(data.get("total_tool_errors", 0) or 0)
    from datetime import datetime, timedelta, timezone
    now_utc = datetime.now(timezone.utc)
    hourly_raw = data.get("hourly") or {}
    hourly_series = []
    for offset in range(23, -1, -1):
        key = (now_utc - timedelta(hours=offset)).strftime("%Y-%m-%dT%H")
        bucket = hourly_raw.get(key) or {}
        hourly_series.append({
            "hour": key,
            "label": key[-2:] + ":00",
            "requests": int(bucket.get("requests", 0) or 0),
            "searches": int(bucket.get("searches", 0) or 0),
            "tool_calls": int(bucket.get("tool_calls", 0) or 0),
            "errors": int(bucket.get("errors", 0) or 0),
        })

    return {
        "status": "offline",
        "source": "disk",
        "updated_at": data.get("updated_at", ""),
        "uptime_s": 0,
        "indexed_tools_count": total_indexed_tools,
        "totals": {
            "requests": int(data.get("total_requests", 0) or 0),
            "searches": int(data.get("total_searches", 0) or 0),
            "tool_calls": total_calls,
            "tool_errors": total_errors,
            "avg_ms": round(total_ms_all / total_calls, 1) if total_calls else 0.0,
            "error_rate": round(total_errors * 100.0 / total_calls, 1) if total_calls else 0.0,
        },
        "session": {"requests": 0, "searches": 0, "tool_calls": 0, "tool_errors": 0},
        "servers": servers_out,
        "top_tools": top_tools[:50],
        "hourly": hourly_series,
        "recent_errors": list(reversed((data.get("recent_errors") or [])[-20:])),
    }


class StatusPoller(QObject):
    """Background HTTP poller that never blocks the Qt UI thread."""

    snapshot_ready = Signal(dict)

    def __init__(self, paths: AppPaths, interval_seconds: int = 5, parent=None) -> None:
        super().__init__(parent)
        self.paths = paths
        self._in_flight = False
        self._lock = threading.Lock()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.check_now)
        self.set_interval(interval_seconds)

    def set_interval(self, seconds: int) -> None:
        self._timer.stop()
        if seconds > 0:
            self._timer.start(max(seconds, 2) * 1000)

    def stop(self) -> None:
        self._timer.stop()

    def check_now(self) -> None:
        if self.paths.transport != "http":
            return
        with self._lock:
            if self._in_flight:
                return
            self._in_flight = True

        host = self.paths.host
        port = self.paths.port
        auth_token = self.paths.auth_token()

        def worker() -> None:
            try:
                result = probe_endpoint(host, port, auth_token=auth_token, timeout=1.5)
                self.snapshot_ready.emit(result)
            finally:
                with self._lock:
                    self._in_flight = False

        threading.Thread(target=worker, daemon=True, name="omnimcp-status-poller").start()
