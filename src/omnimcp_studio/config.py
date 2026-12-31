"""Percorsi, lettura file .env e stato persistente dell'applicazione."""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from . import i18n

APP_NAME = "OmniMCP-Studio"


def _default_deployment() -> str:
    """Cartella deployment predefinita, portabile su qualsiasi macchina.

    Ordine: variabile ``OMNIMCP_DIR``, poi ``<repo>\\omnimcp`` (accanto ai
    sorgenti, sia da sorgente che dall'eseguibile), infine il percorso usato
    durante lo sviluppo.
    """
    here = Path(__file__).resolve()          # src/omnimcp_studio/config.py
    override = os.environ.get("OMNIMCP_DIR", "").strip()
    candidates = [Path(override)] if override else []
    candidates.append(here.parents[2] / "omnimcp")   # <repo>\omnimcp
    candidates.append(Path(r"E:\OMNIMCP-Studio\omnimcp"))
    for candidate in candidates:
        if (candidate / "pyproject.toml").exists():
            return str(candidate)
    return str(candidates[0])


def state_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    path = Path(base) / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


@dataclass
class AppPaths:
    omnimcp_dir: str = _default_deployment()
    transport: str = "http"
    host: str = "127.0.0.1"
    port: int = 18000
    theme: str = "light"
    language: str = "it"
    refresh_seconds: int = 20
    close_to_tray: bool = False
    # "ask" = ask on close, "tray" = minimize to tray, "exit" = quit immediately
    close_behavior: str = "ask"
    log_font: int = 10
    # "auto" = il server OmniMCP parte all'apertura dell'app, "manual" = a richiesta
    start_mode: str = "manual"
    # True dopo il completamento della configurazione guidata del primo avvio
    setup_completed: bool = False
    # provider dei modelli: "openai" (cloud) o "local" (server locale del Studio)
    provider: str = "openai"
    # motore di inferenza locale: "llamacpp", "ollama", "vllm"
    local_engine: str = "llamacpp"
    # profilo di consumo: "1" leggero (CPU), "2" medio (CPU/GPU), "3" pesante (GPU)
    local_tier: str = "1"
    # dispositivo di esecuzione: "cpu" o "gpu"
    local_device: str = "cpu"

    def reset_to_defaults(self) -> None:
        """Ripristina i valori predefiniti (tema chiaro, italiano, senza tray)."""
        self.theme = "light"
        self.language = "it"
        self.refresh_seconds = 20
        self.close_to_tray = False
        self.close_behavior = "ask"
        self.start_mode = "manual"
        self.transport = "http"
        self.host = "127.0.0.1"
        self.port = 18000
        self.provider = "openai"
        self.local_engine = "llamacpp"
        self.local_tier = "1"
        self.local_device = "cpu"

    # ---- percorsi derivati -------------------------------------------------
    @property
    def omnimcp_exe(self) -> Path:
        return Path(self.omnimcp_dir) / ".venv" / "Scripts" / "omnimcp.exe"

    @property
    def mcp_config(self) -> Path:
        return Path(self.omnimcp_dir) / "mcp-servers.json"

    @property
    def env_file(self) -> Path:
        return Path(self.omnimcp_dir) / ".env"

    @property
    def mcp_env_file(self) -> Path:
        return Path(self.omnimcp_dir) / "mcp-servers.env"

    def endpoint_label(self, *, with_scheme: bool = True) -> str:
        """Human-readable transport endpoint (`http://host:port/mcp` or `stdio`)."""
        if self.transport == "http":
            host = (self.host or "127.0.0.1").strip()
            display_host = "127.0.0.1" if host in ("", "0.0.0.0", "::", "[::]") else host
            return f"http://{display_host}:{self.port}" if with_scheme else f"{display_host}:{self.port}"
        return "stdio"

    def auth_token(self) -> str:
        """Optional API token stored in deployment .env (never in state.json)."""
        return self.read_env_file(self.env_file).get("OMNIMCP_AUTH_TOKEN", "").strip()

    def write_env_key(self, file: Path, key: str, value: str) -> None:
        """Update or remove a single KEY=VALUE entry in a dotenv file, keeping comments and backup."""
        lines: list[str] = []
        found = False
        pattern = re.compile(rf"^\s*(?:export\s+)?{re.escape(key)}\s*=")
        if file.exists():
            raw_text = file.read_text(encoding="utf-8", errors="replace")
            file.with_suffix(file.suffix + ".bak").write_text(raw_text, encoding="utf-8")
            for raw in raw_text.splitlines():
                if pattern.match(raw):
                    if not found and value != "":
                        lines.append(f"{key}={value}")
                        found = True
                    # drop duplicates or deleted key
                    continue
                lines.append(raw)
        if not found and value != "":
            lines.append(f"{key}={value}")
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")

    # ---- lettura .env ------------------------------------------------------
    def read_env_file(self, file: Path, *, fallback: dict | None = None) -> dict:
        """Parsa un file dotenv. I valori esistenti in `fallback` vengono sovrascritti."""
        data = dict(fallback or {})
        if file.exists():
            for raw in file.read_text(encoding="utf-8", errors="replace").splitlines():
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                if line.startswith("export "):
                    line = line[7:].strip()
                key, value = line.split("=", 1)
                val = value.strip()
                if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                    val = val[1:-1]
                data[key.strip()] = val
        return data

    def studio_env(self) -> dict:
        """Ambiente per i processi OmniMCP: system + .env + file dedicato."""
        env = dict(os.environ)
        values = self.read_env_file(self.env_file)
        values.update(self.read_env_file(self.mcp_env_file))
        for key, value in values.items():
            env[key] = value
        # path assoluti: la cwd del lancio non deve contare
        env["OMNIMCP_ENV_FILE"] = str(self.env_file)
        env["MCP_ENV_FILE"] = str(self.mcp_env_file)
        # disable ANSI colors so Studio log console stays clean
        env["NO_COLOR"] = "1"
        env["PYTHONUNBUFFERED"] = "1"
        # uv/uvx/npx risolvibili anche senza PATH
        bin_dir = Path(os.environ.get("USERPROFILE", "")) / ".local" / "bin"
        if bin_dir.is_dir():
            env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
        return env

    # ---- percorsi dati da .env --------------------------------------------
    def _resolve(self, value: str) -> Path:
        path = Path(value)
        if not path.is_absolute():
            path = Path(self.omnimcp_dir) / path
        return path

    def qdrant_path(self) -> Path | None:
        values = self.read_env_file(self.env_file)
        raw = values.get("QDRANT_DATA_PATH") or values.get("QDRANT_URL") or ""
        if not raw or raw.startswith("http") or raw == ":memory:":
            return None
        return self._resolve(raw)

    def qdrant_mode(self) -> str:
        values = self.read_env_file(self.env_file)
        if values.get("QDRANT_URL"):
            return "remote/cloud"
        raw = values.get("QDRANT_DATA_PATH", "")
        return "in-memory" if raw == ":memory:" else "local"

    def offloaded_path(self) -> Path:
        values = self.read_env_file(self.env_file)
        raw = values.get("TOOL_OFFLOADED_DATA_PATH", "")
        return self._resolve(raw) if raw else Path(self.omnimcp_dir)

    def index_name(self) -> str:
        return self.read_env_file(self.env_file).get("INDEX_NAME", "omnimcp_idx")

    # ---- stato persistente -------------------------------------------------
    @property
    def state_file(self) -> Path:
        return state_dir() / "state.json"

    def load_state(self) -> "AppPaths":
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
        except Exception:
            return self
        if not isinstance(data, dict):
            return self
        for key, default in asdict(self).items():
            if key not in data:
                continue
            val = data[key]
            if isinstance(default, bool):
                setattr(self, key, bool(val))
            elif isinstance(default, int):
                try:
                    setattr(self, key, int(val))
                except (TypeError, ValueError):
                    pass
            elif isinstance(default, str) and val is not None:
                setattr(self, key, str(val))
        # Backward compatibility: migrate old close_to_tray=True to close_behavior="tray"
        if "close_behavior" not in data and self.close_to_tray:
            self.close_behavior = "tray"
        if self.close_behavior not in ("ask", "tray", "exit"):
            self.close_behavior = "tray" if self.close_to_tray else "ask"
        self.close_to_tray = self.close_behavior == "tray"
        if self.port < 1 or self.port > 65535:
            self.port = 18000
        if self.refresh_seconds < 0:
            self.refresh_seconds = 20
        return self

    def save_state(self, extra: dict | None = None) -> None:
        self.close_to_tray = self.close_behavior == "tray"
        payload = asdict(self)
        payload.update(extra or {})
        try:
            self.state_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except Exception:
            pass


_ENV_REF = re.compile(r"\{env:([A-Za-z_][A-Za-z0-9_]*)\}")


def expand_env_refs(text: str, values: dict) -> str:
    """Mostra i valori risolti dei {env:VAR} (per l'anteprima nell'editor)."""

    def repl(match: re.Match) -> str:
        return values.get(match.group(1), "")

    return _ENV_REF.sub(repl, text)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


_ENV_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_env_text(text: str) -> list[str]:
    """Restituisce gli errori di un testo KEY=VALUE."""
    errors: list[str] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            errors.append(i18n.tr("cfg.error.line").format(line=number, value=line[:60]))
            continue
        key, _ = line.split("=", 1)
        if not _ENV_KEY.match(key.strip()):
            errors.append(i18n.tr("cfg.error.env").format(line=number, value=key.strip()[:60]))
    return errors
