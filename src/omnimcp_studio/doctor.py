"""Diagnostica dei prerequisiti della deployment OmniMCP."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import i18n
from .config import AppPaths


def run_doctor(paths: AppPaths) -> list[str]:
    report: list[str] = [f"=== {i18n.tr('doctor.title')} ==="]
    tr = i18n.tr

    def check(label: str, ok: bool, detail: str = "") -> None:
        report.append(f"[{'OK' if ok else '!!'}] {label}" + (f" — {detail}" if detail else ""))

    omnimcp_dir = Path(paths.omnimcp_dir)
    check(tr("doctor.folder"), omnimcp_dir.is_dir(), str(omnimcp_dir))
    check(tr("doctor.exe"), paths.omnimcp_exe.exists(), str(paths.omnimcp_exe))

    bin_dir = Path.home() / ".local" / "bin"
    uv_exe = bin_dir / "uv.exe"
    check(tr("doctor.uv"), uv_exe.exists() or shutil.which("uv") is not None, str(uv_exe))

    env_values = paths.read_env_file(paths.env_file)
    key = env_values.get("OPENAI_API_KEY", "")
    check(
        tr("doctor.apikey"),
        bool(key) and not key.startswith("sk-proj-..."),
        tr("doctor.apikey.chars").format(count=len(key)),
    )
    check(
        tr("doctor.endpoint"),
        bool(env_values.get("OPENAI_BASE_URL")),
        env_values.get("OPENAI_BASE_URL", tr("doctor.endpoint.default")),
    )
    check(tr("doctor.descriptor"), bool(env_values.get("DESCRIPTOR_MODEL_NAME")),
          env_values.get("DESCRIPTOR_MODEL_NAME", ""))
    check(tr("doctor.embedding"), bool(env_values.get("EMBEDDING_MODEL_NAME")),
          env_values.get("EMBEDDING_MODEL_NAME", ""))
    check(tr("doctor.qdrant"), True, paths.qdrant_mode())
    check(tr("doctor.offload"), bool(env_values.get("TOOL_OFFLOADED_DATA_PATH")),
          str(paths.offloaded_path()))

    from .monitor import is_wildcard_host, probe_endpoint
    has_token = bool(env_values.get("OMNIMCP_AUTH_TOKEN", "").strip())
    if paths.transport == "http" and is_wildcard_host(paths.host):
        check(
            tr("doctor.network_auth"),
            has_token,
            tr("doctor.network_auth.ok") if has_token else tr("doctor.network_auth.warn"),
        )
    if paths.transport == "http":
        probe = probe_endpoint(paths.host, paths.port, auth_token=paths.auth_token(), timeout=1.0)
        check(
            tr("doctor.health"),
            True,
            tr("doctor.health.online") if probe["reachable"] else tr("doctor.health.offline"),
        )

    mcp_env = paths.read_env_file(paths.mcp_env_file)
    missing = []
    for raw_text in _iter_config_text(paths):
        for token in raw_text.split("{env:")[1:]:
            name = token.split("}", 1)[0]
            if name and name not in mcp_env:
                missing.append(name)
    check(
        tr("doctor.envkeys"),
        not missing,
        tr("doctor.envkeys.ok") if not missing
        else tr("doctor.envkeys.missing").format(keys=", ".join(sorted(set(missing)))),
    )

    try:
        json.loads(paths.mcp_config.read_text(encoding="utf-8"))
        check(tr("doctor.json"), True, str(paths.mcp_config))
    except Exception as exc:
        check(tr("doctor.json"), False, str(exc))

    try:
        import qdrant_client  # noqa: F401

        check(tr("doctor.qdrant_client"), True)
    except Exception as exc:
        check(tr("doctor.qdrant_client"), False, str(exc))

    try:
        import PySide6  # noqa: F401

        check(tr("doctor.pyside"), True)
    except Exception as exc:
        check(tr("doctor.pyside"), False, str(exc))

    report.append(f"=== {tr('doctor.end')} ===")
    return report


def _iter_config_text(paths: AppPaths):
    for file in (paths.mcp_config,):
        if file.exists():
            yield file.read_text(encoding="utf-8", errors="replace")
