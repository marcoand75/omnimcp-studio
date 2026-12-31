"""Esecuzione dei processi OmniMCP (index/serve/uv sync) con parsing dei log."""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path

from PySide6.QtCore import QObject, QProcess, QProcessEnvironment, QTimer, Signal

from . import i18n
from .bus import LogBus
from .config import AppPaths

RE_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
RE_INDEX_TOTAL = re.compile(r"Starting indexing of (\d+) MCP servers")
RE_TOOL_DONE = re.compile(r"\[(.+?)\] Done \((\d+) tools\)")
RE_SKIP = re.compile(r"\[(.+?)\] Skipping \((\w+)\)")
RE_SUMMARY = re.compile(r"Indexing complete: (\d+) servers, (\d+) tools indexed, (\d+) failures")
RE_SERVER_COUNT = re.compile(r"MCP Server starting with (\d+) indexed servers")

#: Identificativi interni delle operazioni -> chiave i18n per la visualizzazione.
TASK_KEYS: dict[str, str] = {
    "Server": "run.server",
    "Indicizzazione": "run.index",
    "Ricostruzione indice": "run.rebuild",
    "Ambiente locale": "run.environment",
    "Diagnostica": "run.diagnose",
    "Configurazione locale": "run.local.config",
}


def task_label(task: str) -> str:
    """Nome leggibile di un'operazione, localizzato."""
    key = TASK_KEYS.get(task)
    return i18n.tr(key) if key else task


class Runner(QObject):
    started = Signal(str, int)          # nome task, id richiesta
    line = Signal(str)
    progress = Signal(int, int)         # valore, massimo (0 = indeterminato)
    phase = Signal(str)
    ready = Signal(str)                 # processo avviato e operativo (server in ascolto)
    finished = Signal(str, bool, int, int)  # nome task, ok, exit code, id richiesta
    data_changed = Signal()

    TASK_SERVER = "Server"

    def __init__(self, paths: AppPaths, bus: LogBus) -> None:
        super().__init__()
        self.paths = paths
        self.bus = bus
        self.proc: QProcess | None = None
        self.task = ""
        self.task_kind = ""  # server | index | setup | local_install | local_serve | local_config | doctor
        self.request_id = 0
        self.tools_done = 0
        self.started_monotonic = 0.0
        self.long_running = False
        self.server_ready = False
        self._last_line = ""
        self._restart_after_stop = False

    # ---------------------------------------------------------------- utils
    @property
    def running(self) -> bool:
        return self.proc is not None and self.proc.state() != QProcess.NotRunning

    @property
    def busy(self) -> bool:
        """Vera operazione in corso (indicizzazione, setup, ...), non il server avviato."""
        return self.running and not (self.long_running and self.server_ready)

    def _emit(self, text: str, *, err: bool = False) -> None:
        text = RE_ANSI.sub("", text).rstrip("\r\n")
        if not text:
            return
        self.line.emit(text)
        # il bus alimenta Log, Dashboard e tabella attività
        self.bus.line.emit(text)
        if err or "[ERROR]" in text or " ERROR " in text or "| ERROR" in text or text.startswith("Traceback"):
            self.bus.errors += 1
            self.bus.error.emit(text)

    def _parse(self, text: str) -> None:
        if not text:
            return
        tr = i18n.tr
        match = RE_INDEX_TOTAL.search(text)
        if match:
            self.progress.emit(0, int(match.group(1)))
            self.phase.emit(tr("run.phase.indexing").format(count=match.group(1)))
            return
        if RE_TOOL_DONE.search(text):
            self.tools_done += 1
            self.phase.emit(tr("run.phase.indexed").format(count=self.tools_done))
            return
        if RE_SKIP.search(text):
            self.tools_done += 1
            return
        match = RE_SERVER_COUNT.search(text)
        if match:
            self.phase.emit(tr("run.phase.server_ready").format(count=match.group(1)))
            return
        if "Indexing completed" in text or "No servers to index" in text:
            self.progress.emit(100, 100)
            self.phase.emit(tr("run.phase.indexing_done"))
            self.data_changed.emit()
            return
        match = RE_SUMMARY.search(text)
        if match:
            self.phase.emit(tr("run.phase.summary").format(
                servers=match.group(1), tools=match.group(2), errors=match.group(3)))
            self.data_changed.emit()
            return
        if "Uvicorn running on" in text or "transport 'stdio'" in text or "indexed servers" in text or "[Local] server avviati:" in text:
            # il processo è attivo: non è più una "operazione in corso"
            self.server_ready = True
            self.phase.emit(tr("run.phase.running"))
            self.ready.emit(text)
            self.progress.emit(100, 100)
            return

    # ----------------------------------------------------------- esecuzione
    def _start(self, task: str, program: str, args: list[str], *, kind: str = "", long_running: bool = False) -> bool:
        if self.running:
            self.phase.emit(i18n.tr("run.phase.busy"))
            return False

        self.task = task
        self.task_kind = kind or ("server" if task == self.TASK_SERVER else "")
        self.tools_done = 0
        self.long_running = long_running or self.task_kind in ("server", "local_serve")
        self.server_ready = False
        self.started_monotonic = time.time()
        self.request_id = self.bus.new_request(task)

        process = QProcess(self)
        environment = QProcessEnvironment.systemEnvironment()
        for key, value in self.paths.studio_env().items():
            environment.insert(key, value)
        process.setProcessEnvironment(environment)
        process.setWorkingDirectory(str(self.paths.omnimcp_dir))
        process.setProcessChannelMode(QProcess.MergedChannels)
        process.readyReadStandardOutput.connect(self._read)
        process.finished.connect(self._on_finished)
        self.proc = process
        self.progress.emit(0, 0)
        self.started.emit(task, self.request_id)
        self._emit(f"$ {Path(program).name} {' '.join(args)}")
        process.start(program, args)
        return True

    def _read(self) -> None:
        if self.proc is None:
            return
        data = bytes(self.proc.readAllStandardOutput().data())
        for line in data.decode("utf-8", errors="replace").splitlines():
            self._emit(line)
            self._parse(line)

    def _on_finished(self, code: int, status) -> None:  # noqa: ANN001
        task = self.task
        ok = code == 0
        self.bus.done_request(self.request_id, "OK" if ok else f"ERRORE ({code})", task)
        self.finished.emit(task, ok, code, self.request_id)
        self.progress.emit(0, 0)
        if ok:
            self.phase.emit(i18n.tr("run.phase.done").format(task=task_label(task)))
        else:
            self.phase.emit(i18n.tr("run.phase.exit").format(task=task_label(task), code=code))
        if self._restart_after_stop:
            self._restart_after_stop = False
            QTimer.singleShot(400, self.run_serve)

    def stop(self, *, force: bool = False) -> None:
        if not self.running:
            return
        proc = self.proc
        pid = proc.processId() if proc is not None else 0
        if not force and proc is not None:
            proc.terminate()
            if proc.waitForFinished(1800):
                self.bus.done_request(self.request_id, "INTERROTTO", self.task)
                self.phase.emit(i18n.tr("run.phase.interrupted").format(task=task_label(self.task)))
                return
        if pid:
            # cmd nasconde l'errore quando il processo è già terminato
            QProcess.startDetached("cmd", ["/c", f"taskkill /F /T /PID {pid} >nul 2>&1"])
        if proc is not None:
            proc.kill()
            proc.waitForFinished(1500)
        self.bus.done_request(self.request_id, "INTERROTTO", self.task)
        self.phase.emit(i18n.tr("run.phase.interrupted").format(task=task_label(self.task)))

    def restart_serve(self) -> None:
        """Stop current server gracefully, then start it again."""
        if self.running:
            self._restart_after_stop = True
            self.stop()
            # Only queue restart here if _on_finished did not already consume the flag.
            if not self.running and self._restart_after_stop:
                self._restart_after_stop = False
                QTimer.singleShot(400, self.run_serve)
        else:
            self.run_serve()

    # ------------------------------------------------------------- comandi
    def run_index(self) -> None:
        if not self.paths.omnimcp_exe.exists():
            self.phase.emit(i18n.tr("run.exe.missing"))
            return
        self._start("Indicizzazione", str(self.paths.omnimcp_exe), ["index", "--config-path", "mcp-servers.json"], kind="index")

    def run_serve(self, *, skip_index: bool | None = None) -> None:
        if not self.paths.omnimcp_exe.exists():
            self.phase.emit(i18n.tr("run.exe.missing"))
            return
        args = [
            "serve",
            "--config-path",
            "mcp-servers.json",
            "--transport",
            self.paths.transport,
            "--host",
            self.paths.host,
            "--port",
            str(self.paths.port),
        ]
        # Default: skip startup re-indexing when an index already exists so HTTP comes up in ~2s.
        # Users run full indexing explicitly via "Indicizza".
        if skip_index is None:
            qpath = self.paths.qdrant_path()
            env = self.paths.read_env_file(self.paths.env_file)
            has_index = bool(env.get("QDRANT_URL")) or (qpath is not None and qpath.exists())
            skip_index = has_index
        if skip_index:
            args.append("--skip-index")
        self._start("Server", str(self.paths.omnimcp_exe), args, kind="server", long_running=True)

    def run_setup(self) -> None:
        from .firstrun import find_uv

        uv_exe = find_uv()
        if uv_exe is None:
            self.phase.emit(i18n.tr("run.uv.missing"))
            return
        self._start("Ambiente locale", str(uv_exe), ["sync", "--project", self.paths.omnimcp_dir], kind="setup")

    # ------------------------------------------------------------ modelli locali
    def _local_argv(self, action: str, tier: str, device: str, engine: str) -> list[str]:
        """Argomenti per il processo dei modelli locali (sorgente o eseguibile)."""
        flags = [
            action, "--tier", tier, "--device", device, "--engine", engine,
        ]
        if getattr(sys, "frozen", False):
            return flags
        return ["-m", "omnimcp_studio", *flags]

    def run_local_install(self, tier: str, device: str, engine: str) -> None:
        """Scarica il binario di inferenza e i modelli del profilo scelto."""
        from .local_models import engine_name, tier_name

        label = f"{tier_name(tier)} · {engine_name(engine)}"
        self._start(i18n.tr("run.local.models").format(label=label), sys.executable,
                    self._local_argv("--local-install", tier, device, engine), kind="local_install")

    def run_local_serve(self, tier: str, device: str, engine: str) -> None:
        """Avvia i server locali (embedding + chat) come processo sorvegliato."""
        from .local_models import engine_name, tier_name

        label = f"{tier_name(tier)} · {engine_name(engine)}"
        self._start(i18n.tr("run.local.server").format(label=label), sys.executable,
                    self._local_argv("--local-serve", tier, device, engine),
                    kind="local_serve", long_running=True)

    def run_local_apply_env(self, tier: str, device: str, engine: str) -> None:
        """Scrive nel .env della deployment gli endpoint dei server locali."""
        from .local_models import apply_env, plan

        try:
            env_file = apply_env(self.paths, plan(tier, device, engine))
            message = i18n.tr("run.phase.local.env").format(path=env_file)
            ok = True
        except Exception as exc:  # noqa: BLE001 - il messaggio va nel log
            message = i18n.tr("run.phase.local.error").format(error=exc)
            ok = False
        task = "Configurazione locale"
        rid = self.bus.new_request(task)
        msg = ("" if ok else "[Studio] ") + message
        self.line.emit(msg)
        self.bus.line.emit(msg)
        self.bus.done_request(rid, "OK" if ok else "ERRORE", task)
        self.finished.emit(task, ok, 0 if ok else 1, rid)
        if ok:
            self.data_changed.emit()

    def run_doctor(self) -> None:
        """Diagnostica sincrona dei prerequisiti (nessun processo lungo)."""
        from .doctor import run_doctor

        report = run_doctor(self.paths)
        for line in report:
            self._emit(line)
        self.data_changed.emit()