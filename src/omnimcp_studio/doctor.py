"""Diagnostica dei prerequisiti della deployment OmniMCP."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .config import AppPaths


def run_doctor(paths: AppPaths) -> list[str]:
    report: list[str] = ["=== Diagnostica OmniMCP-Studio ==="]

    def check(label: str, ok: bool, detail: str = "") -> None:
        report.append(f"[{'OK' if ok else '!!'}] {label}" + (f" — {detail}" if detail else ""))

    omnimcp_dir = Path(paths.omnimcp_dir)
    check("Cartella OmniMCP", omnimcp_dir.is_dir(), str(omnimcp_dir))
    check("Eseguibile OmniMCP", paths.omnimcp_exe.exists(), str(paths.omnimcp_exe))

    bin_dir = Path.home() / ".local" / "bin"
    uv_exe = bin_dir / "uv.exe"
    check("uv", uv_exe.exists() or shutil.which("uv") is not None, str(uv_exe))

    env_values = paths.read_env_file(paths.env_file)
    key = env_values.get("OPENAI_API_KEY", "")
    check(
        "OPENAI_API_KEY",
        bool(key) and not key.startswith("sk-proj-..."),
        f"{len(key)} caratteri",
    )
    check("Endpoint OpenAI", bool(env_values.get("OPENAI_BASE_URL")), env_values.get("OPENAI_BASE_URL", "OpenAI ufficiale"))
    check("Modello descrittore", bool(env_values.get("DESCRIPTOR_MODEL_NAME")), env_values.get("DESCRIPTOR_MODEL_NAME", ""))
    check("Modello embedding", bool(env_values.get("EMBEDDING_MODEL_NAME")), env_values.get("EMBEDDING_MODEL_NAME", ""))
    check("Modalità Qdrant", True, paths.qdrant_mode())
    check("TOOL_OFFLOADED_DATA_PATH", bool(env_values.get("TOOL_OFFLOADED_DATA_PATH")), str(paths.offloaded_path()))

    mcp_env = paths.read_env_file(paths.mcp_env_file)
    missing = []
    for raw_text in _iter_config_text(paths):
        for token in raw_text.split("{env:")[1:]:
            name = token.split("}", 1)[0]
            if name and name not in mcp_env:
                missing.append(name)
    check("Chiavi {env:VAR} referenziate", not missing, "ok" if not missing else "mancanti: " + ", ".join(sorted(set(missing))))

    try:
        json.loads(paths.mcp_config.read_text(encoding="utf-8"))
        check("mcp-servers.json valido", True, str(paths.mcp_config))
    except Exception as exc:
        check("mcp-servers.json valido", False, str(exc))

    try:
        import qdrant_client  # noqa: F401

        check("qdrant-client", True)
    except Exception as exc:
        check("qdrant-client", False, str(exc))

    try:
        import PySide6  # noqa: F401

        check("PySide6 (interfaccia)", True)
    except Exception as exc:
        check("PySide6 (interfaccia)", False, str(exc))

    report.append("=== Fine diagnostica ===")
    return report


def _iter_config_text(paths: AppPaths):
    for file in (paths.mcp_config,):
        if file.exists():
            yield file.read_text(encoding="utf-8", errors="replace")