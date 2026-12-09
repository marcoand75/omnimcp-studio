"""Lettura statistiche: configurazione MCP e indice Qdrant."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import AppPaths


def config_counts(paths: AppPaths) -> dict[str, int]:
    try:
        data = paths.mcp_config.read_text(encoding="utf-8")
    except Exception:
        return {"total": 0, "active": 0, "ignored": 0}
    import json

    try:
        cfg = json.loads(data).get("mcpServers", {})
    except Exception:
        return {"total": 0, "active": 0, "ignored": 0}
    ignored = sum(1 for value in cfg.values() if value.get("ignore"))
    return {"total": len(cfg), "active": len(cfg) - ignored, "ignored": ignored}


def server_rows(paths: AppPaths) -> list[dict[str, Any]]:
    import json

    try:
        cfg = json.loads(paths.mcp_config.read_text(encoding="utf-8")).get("mcpServers", {})
    except Exception:
        return []
    rows: list[dict[str, Any]] = []
    for name, value in cfg.items():
        if value.get("url"):
            target, kind = value["url"], "http"
        else:
            kind = "stdio"
            command = value.get("command", "")
            args = " ".join(value.get("args", []))
            target = (command + (" " + args if args else "")).strip()
        rows.append(
            {
                "name": name,
                "type": kind,
                "target": target,
                "active": not value.get("ignore"),
                "raw": value,
            }
        )
    rows.sort(key=lambda row: (not row["active"], row["name"].lower()))
    return rows


def _qdrant_client(paths: AppPaths, values: dict):
    """Client Qdrant: remoto se `QDRANT_URL` è impostato, altrimenti in modalità file.

    La modalità remota (Qdrant in Docker/Cloud) è anche la soluzione al lock
    esclusivo: server OmniMCP e Studio possono leggere l'indice contemporaneamente.
    """
    from qdrant_client import QdrantClient

    url = values.get("QDRANT_URL")
    if url:
        api_key = values.get("QDRANT_API_KEY") or None
        return QdrantClient(url=url, api_key=api_key, prefer_grpc=False)
    return QdrantClient(path=str(paths.qdrant_path()))


def index_stats(paths: AppPaths) -> dict[str, Any]:
    """Statistiche dall'indice Qdrant (best-effort: può fallire se il lock è occupato)."""
    values = paths.read_env_file(paths.env_file)
    qdrant_url = values.get("QDRANT_URL")
    qdrant_path = paths.qdrant_path()
    if not qdrant_url and qdrant_path is None:
        return {"error": "Qdrant non in modalità file locale (nessuna statistica disponibile)."}
    if qdrant_path is not None and not qdrant_path.exists():
        return {"error": f"Indice non presente: {qdrant_path}"}
    try:
        from qdrant_client import models

        client = _qdrant_client(paths, values)
        try:
            index = paths.index_name()
            from qdrant_client.http.exceptions import UnexpectedResponse  # noqa: F401

            if not client.collection_exists(collection_name=index):
                return {"servers": 0, "tools": 0, "per_server": {}, "vectors": 0}
            servers = client.count(
                collection_name=index,
                count_filter=models.Filter(
                    must=[models.FieldCondition(key="type", match=models.MatchValue(value="server"))]
                ),
            ).count
            tools = client.count(
                collection_name=index,
                count_filter=models.Filter(
                    must=[models.FieldCondition(key="type", match=models.MatchValue(value="tool"))]
                ),
            ).count
            per_server: dict[str, int] = {}
            offset = None
            for _ in range(200):
                records, offset = client.scroll(
                    collection_name=index,
                    scroll_filter=models.Filter(
                        must=[models.FieldCondition(key="type", match=models.MatchValue(value="tool"))]
                    ),
                    with_payload=True,
                    with_vectors=False,
                    limit=512,
                    offset=offset,
                )
                for point in records:
                    name = str(point.payload.get("server_name", "?"))
                    per_server[name] = per_server.get(name, 0) + 1
                if offset is None:
                    break
            info = client.get_collection(collection_name=index)
            # qdrant-client 1.x espone points_count (vectors_count e' stato rimosso)
            points = getattr(info, "points_count", 0) or 0
            return {
                "servers": servers,
                "tools": tools,
                "per_server": dict(sorted(per_server.items(), key=lambda kv: kv[1], reverse=True)),
                "vectors": points,
                "points": points,
            }
        finally:
            client.close()
    except Exception as exc:  # lock occupato, permessi, formato...
        return {"error": f"{type(exc).__name__}: {exc}"}


def reset_index(paths: AppPaths) -> tuple[bool, str]:
    qdrant_path = paths.qdrant_path()
    if qdrant_path is None:
        return False, "Qdrant non in modalità file locale: reset non applicabile."
    if not qdrant_path.exists():
        return True, "Nessun indice da eliminare."
    import shutil

    try:
        shutil.rmtree(qdrant_path, ignore_errors=True)
        return True, f"Indice eliminato: {qdrant_path}"
    except Exception as exc:
        return False, f"Errore eliminazione indice: {exc}"