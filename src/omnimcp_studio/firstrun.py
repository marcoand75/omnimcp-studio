"""Controllo dei prerequisiti e rilevazione del primo avvio.

Usato dalla pagina di controllo mostrata all'avvio, dalla configurazione guidata e
dall'opzione a riga di comando ``--check`` (vedi ``app.main``).
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from . import __version__, i18n
from .config import AppPaths, state_dir


@dataclass
class Check:
    """Esito di un singolo controllo."""

    key: str                 # chiave i18n dell'etichetta
    ok: bool
    detail: str = ""
    critical: bool = True    # i controlli critici bloccano l'applicazione

    @property
    def label(self) -> str:
        return i18n.tr(self.key)


def find_uv() -> Path | None:
    """Percorso di uv: prima ``~/.local/bin/uv.exe``, poi il PATH di sistema."""
    home = os.environ.get("USERPROFILE") or str(Path.home())
    local = Path(home) / ".local" / "bin" / "uv.exe"
    if local.exists():
        return local
    found = shutil.which("uv")
    return Path(found) if found else None


def placeholder_key(value: str) -> bool:
    """Vero se la chiave è vuota o è il segnaposto dell'esempio."""
    key = value.strip()
    return not key or key.startswith("sk-proj-...")


def _engine_available() -> tuple[bool, str]:
    try:
        import omnimcp  # noqa: F401
    except Exception as exc:  # noqa: BLE001 - il messaggio va mostrato all'utente
        return False, str(exc)
    return True, ""


def _data_writable() -> bool:
    try:
        directory = state_dir()
        directory.mkdir(parents=True, exist_ok=True)
        probe = directory / ".write-test"
        probe.touch()
        probe.unlink()
    except Exception:
        return False
    return True


def check_prerequisites(paths: AppPaths) -> list[Check]:
    """Esegue tutti i controlli e restituisce l'elenco ordinato degli esiti."""
    omnimcp_dir = Path(paths.omnimcp_dir)
    uv = find_uv()
    api_key = paths.read_env_file(paths.env_file).get("OPENAI_API_KEY", "")
    engine_ok, engine_detail = _engine_available()

    return [
        Check("pr.engine", engine_ok, engine_detail),
        Check("pr.deployment", omnimcp_dir.is_dir(), str(omnimcp_dir), critical=False),
        Check("pr.exe", paths.omnimcp_exe.exists(), str(paths.omnimcp_exe), critical=False),
        Check("pr.uv", uv is not None, str(uv) if uv else "", critical=False),
        Check("pr.config", paths.mcp_config.exists(), str(paths.mcp_config), critical=False),
        Check("pr.apikey", not placeholder_key(api_key), "", critical=False),
        Check("pr.data", _data_writable()),
    ]


def blocking_failures(checks: list[Check]) -> list[Check]:
    """Controlli critici non superati (impediscono l'avvio)."""
    return [check for check in checks if not check.ok and check.critical]


def needs_setup(paths: AppPaths) -> bool:
    """Vero finché la configurazione guidata non è stata completata."""
    return not getattr(paths, "setup_completed", False)


def report(paths: AppPaths) -> tuple[int, list[str]]:
    """Report testuale dei controlli (usato da ``--check``).

    Restituisce il numero di controlli **critici** non superati (0 = l'app può
    avviarsi) e le righe da stampare.
    """
    checks = check_prerequisites(paths)
    missing = sum(1 for check in checks if not check.ok)
    critical = len(blocking_failures(checks))
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mark = i18n.tr("prereq.critical.mark") if i18n.translator.language == "it" \
        else i18n.tr("prereq.critical.mark.en")
    lines = [
        f"=== {i18n.tr('prereq.title')} ({stamp}) ===",
        f"{i18n.tr('app.name')} {__version__}",
        i18n.tr("prereq.intro"),
    ]
    for check in checks:
        status = i18n.tr("prereq.status.ok") if check.ok else i18n.tr("prereq.status.missing")
        detail = f" — {check.detail}" if check.detail else ""
        flag = "" if check.ok else (f" {mark}" if check.critical else "")
        lines.append(f"[{status}] {check.label}{detail}{flag}")
    lines.append(i18n.tr("prereq.summary").format(missing=missing, critical=critical))
    return critical, lines