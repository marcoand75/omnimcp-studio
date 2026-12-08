"""Internazionalizzazione minimale (IT/EN) per OmniMCP-Studio."""

from __future__ import annotations

from typing import Callable

STRINGS: dict[str, dict[str, str]] = {
    "it": {
        "app.name": "OmniMCP-Studio",
        "app.tagline": "Gestione OmniMCP",

        "tab.dashboard": "Dashboard",
        "tab.servers": "Server MCP",
        "tab.config": "Configurazione",
        "tab.operations": "Operazioni",
        "tab.logs": "Log",
        "tab.settings": "Impostazioni",

        "menu.file": "File",
        "menu.save_settings": "Salva impostazioni",
        "menu.quit": "Esci",
        "menu.tools": "Strumenti",
        "menu.index": "Indicizza",
        "menu.rebuild": "Ricostruisci indice",
        "menu.start": "Avvia server",
        "menu.stop": "Ferma processo",
        "menu.doctor": "Diagnostica",
        "menu.refresh": "Aggiorna",
        "menu.view": "Visualizza",
        "menu.theme": "Tema",
        "menu.theme.light": "Chiaro",
        "menu.theme.dark": "Scuro",
        "menu.language": "Lingua",
        "menu.help": "Aiuto",
        "menu.about": "Informazioni",

        "dash.state": "Stato servizio",
        "dash.state.running": "Server in esecuzione",
        "dash.state.stopped": "Server fermo",
        "dash.state.working": "Operazione in corso",
        "dash.index": "Indice",
        "dash.servers.active": "Server attivi",
        "dash.servers.ignored": "Server ignorati",
        "dash.servers.total": "Server configurati",
        "dash.servers.indexed": "Server indicizzati",
        "dash.tools": "Tool indicizzati",
        "dash.vectors": "Vettori",
        "dash.errors": "Errori (sessione)",
        "dash.chart.tools": "Tool per server",
        "dash.chart.share": "Attivi / ignorati",
        "dash.activity": "Attività recente",
        "dash.col.time": "Ora",
        "dash.col.action": "Operazione",
        "dash.col.status": "Stato",
        "dash.col.duration": "Durata",
        "dash.no_data": "Nessun dato disponibile",
        "dash.index_locked": "Indice in uso dal server: ferma il processo per le statistiche",

        "act.start_server": "Avvia server",
        "act.stop": "Ferma",
        "act.index": "Indicizza",
        "act.rebuild": "Ricostruisci indice",
        "act.group.env": "Ambiente",
        "act.group.env.desc": "Installa o aggiorna le dipendenze di OmniMCP (.venv).",
        "act.setup": "Crea / aggiorna ambiente",
        "act.group.index": "Indice",
        "act.group.index.desc": "L'indice contiene descrizioni e vettori di tutti i tool.",
        "act.reset": "Elimina indice",
        "act.group.server": "Server MCP",
        "act.group.server.desc": "Trasporto, host e porta del servizio.",
        "act.transport": "Trasporto",
        "act.host": "Host",
        "act.port": "Porta",
        "act.group.tools": "Strumenti",
        "act.diagnose": "Esegui diagnostica",
        "act.open_project": "Apri cartella progetto",
        "act.open_data": "Apri cartella dati",
        "act.progress": "Avanzamento",

        "srv.search": "Cerca server…",
        "srv.col.active": "Attivo",
        "srv.col.name": "Server",
        "srv.col.type": "Tipo",
        "srv.col.target": "Comando / URL",
        "srv.col.tools": "Tool",
        "srv.reload": "Ricarica",
        "srv.index_one": "Indicizza",
        "srv.rebuild_one": "Ricostruisci",
        "srv.select": "Seleziona un server dalla tabella.",
        "srv.empty": "Nessun server corrisponde al filtro.",

        "cfg.mcp_json": "mcp-servers.json",
        "cfg.env": ".env",
        "cfg.mcp_env": "mcp-servers.env",
        "cfg.reload": "Ricarica",
        "cfg.save": "Salva",
        "cfg.format": "Formatta JSON",
        "cfg.open": "Apri…",
        "cfg.status": "Stato",
        "cfg.loaded": "caricato",
        "cfg.saved": "salvato",
        "cfg.invalid_json": "JSON non valido",
        "cfg.note": "I riferimenti {{env:VAR}} sono risolti da OmniMCP usando il file dedicato delle chiavi.",
        "cfg.backup": "backup .bak creato",

        "log.filter": "Filtra…",
        "log.level": "Livello",
        "log.all": "Tutti",
        "log.info": "Info",
        "log.warn": "Attenzione",
        "log.error": "Errori",
        "log.autoscroll": "Scorrimento automatico",
        "log.save": "Salva log…",
        "log.clear": "Pulisci",

        "set.general": "Generale",
        "set.appearance": "Aspetto",
        "set.paths": "Percorsi",
        "set.server": "Server",
        "set.behavior": "Comportamento",
        "set.language": "Lingua",
        "set.theme": "Tema",
        "set.deployment": "Cartella deployment OmniMCP",
        "set.browse": "Sfoglia…",
        "set.transport": "Trasporto predefinito",
        "set.host": "Host predefinito",
        "set.port": "Porta predefinita",
        "set.refresh": "Aggiornamento automatico (secondi)",
        "set.refresh.off": "Disattivato",
        "set.tray": "Riduci a icona nella barra delle applicazioni alla chiusura",
        "set.autostart": "Avvia OmniMCP automaticamente all'apertura",
        "set.save": "Salva impostazioni",
        "set.reset": "Ripristina predefiniti",
        "set.state_file": "File di stato",
        "set.saved": "Impostazioni salvate.",

        "tray.show": "Mostra",
        "tray.hide": "Nascondi",
        "tray.quit": "Esci",
        "tray.minimized": "OmniMCP-Studio è ancora in esecuzione nella barra delle applicazioni.",
        "tray.started": "OmniMCP-Studio avviato.",

        "close.title": "Chiudi OmniMCP-Studio",
        "close.question": "Cosa vuoi fare?",
        "close.exit": "Esci dall'app",
        "close.tray": "Riduci a icona",
        "close.cancel": "Annulla",
        "close.remember": "Non chiedere più (riduci a icona)",

        "about.title": "Informazioni",
        "about.body": (
            "<b>OmniMCP-Studio</b> v{version}<br>"
            "Interfaccia di gestione per OmniMCP, router MCP semantico.<br><br>"
            "Derivato da <b>OmniMCP</b> © Ibrahima BA — licenza MIT (vedi NOTICE.md)."
        ),

        "run.busy": "Un'operazione è già in corso.",
        "run.ok": "Operazione completata.",
        "run.fail": "Operazione non riuscita (codice {code}). Controlla il log.",
        "run.notfound": "Eseguibile OmniMCP non trovato: crea l'ambiente locale.",
        "run.finished": "Terminato",
        "run.running": "In corso",
        "run.interrupted": "Interrotto",
        "run.server": "Server",
        "run.index": "Indicizzazione",
        "run.rebuild": "Ricostruzione indice",
        "run.environment": "Ambiente locale",
        "run.diagnose": "Diagnostica",

        "reset.title": "Ricostruisci indice",
        "reset.question": "L'indice verrà eliminato e ricreato. Continuare?",
        "reset.done": "Indice eliminato.",
        "reset.cancelled": "Operazione annullata.",
        "reset.server": "Indice",
    },
    "en": {
        "app.name": "OmniMCP-Studio",
        "app.tagline": "OmniMCP control center",

        "tab.dashboard": "Dashboard",
        "tab.servers": "MCP servers",
        "tab.config": "Configuration",
        "tab.operations": "Operations",
        "tab.logs": "Log",
        "tab.settings": "Settings",

        "menu.file": "File",
        "menu.save_settings": "Save settings",
        "menu.quit": "Quit",
        "menu.tools": "Tools",
        "menu.index": "Index",
        "menu.rebuild": "Rebuild index",
        "menu.start": "Start server",
        "menu.stop": "Stop process",
        "menu.doctor": "Diagnostics",
        "menu.refresh": "Refresh",
        "menu.view": "View",
        "menu.theme": "Theme",
        "menu.theme.light": "Light",
        "menu.theme.dark": "Dark",
        "menu.language": "Language",
        "menu.help": "Help",
        "menu.about": "About",

        "dash.state": "Service status",
        "dash.state.running": "Server running",
        "dash.state.stopped": "Server stopped",
        "dash.state.working": "Operation in progress",
        "dash.index": "Index",
        "dash.servers.active": "Active servers",
        "dash.servers.ignored": "Ignored servers",
        "dash.servers.total": "Configured servers",
        "dash.servers.indexed": "Indexed servers",
        "dash.tools": "Indexed tools",
        "dash.vectors": "Vectors",
        "dash.errors": "Errors (session)",
        "dash.chart.tools": "Tools per server",
        "dash.chart.share": "Active / ignored",
        "dash.activity": "Recent activity",
        "dash.col.time": "Time",
        "dash.col.action": "Operation",
        "dash.col.status": "Status",
        "dash.col.duration": "Duration",
        "dash.no_data": "No data available",
        "dash.index_locked": "Index is in use by the server: stop the process for statistics",

        "act.start_server": "Start server",
        "act.stop": "Stop",
        "act.index": "Index",
        "act.rebuild": "Rebuild index",
        "act.group.env": "Environment",
        "act.group.env.desc": "Install or update OmniMCP dependencies (.venv).",
        "act.setup": "Create / update environment",
        "act.group.index": "Index",
        "act.group.index.desc": "The index holds descriptions and vectors of every tool.",
        "act.reset": "Delete index",
        "act.group.server": "MCP server",
        "act.group.server.desc": "Transport, host and port of the service.",
        "act.transport": "Transport",
        "act.host": "Host",
        "act.port": "Port",
        "act.group.tools": "Tools",
        "act.diagnose": "Run diagnostics",
        "act.open_project": "Open project folder",
        "act.open_data": "Open data folder",
        "act.progress": "Progress",

        "srv.search": "Search servers…",
        "srv.col.active": "Active",
        "srv.col.name": "Server",
        "srv.col.type": "Type",
        "srv.col.target": "Command / URL",
        "srv.col.tools": "Tools",
        "srv.reload": "Reload",
        "srv.index_one": "Index",
        "srv.rebuild_one": "Rebuild",
        "srv.select": "Select a server from the table.",
        "srv.empty": "No server matches the filter.",

        "cfg.mcp_json": "mcp-servers.json",
        "cfg.env": ".env",
        "cfg.mcp_env": "mcp-servers.env",
        "cfg.reload": "Reload",
        "cfg.save": "Save",
        "cfg.format": "Format JSON",
        "cfg.open": "Open…",
        "cfg.status": "Status",
        "cfg.loaded": "loaded",
        "cfg.saved": "saved",
        "cfg.invalid_json": "Invalid JSON",
        "cfg.note": "The {env:VAR} references are resolved by OmniMCP using the dedicated key file.",
        "cfg.backup": ".bak backup created",

        "log.filter": "Filter…",
        "log.level": "Level",
        "log.all": "All",
        "log.info": "Info",
        "log.warn": "Warning",
        "log.error": "Errors",
        "log.autoscroll": "Auto-scroll",
        "log.save": "Save log…",
        "log.clear": "Clear",

        "set.general": "General",
        "set.appearance": "Appearance",
        "set.paths": "Paths",
        "set.server": "Server",
        "set.behavior": "Behaviour",
        "set.language": "Language",
        "set.theme": "Theme",
        "set.deployment": "OmniMCP deployment folder",
        "set.browse": "Browse…",
        "set.transport": "Default transport",
        "set.host": "Default host",
        "set.port": "Default port",
        "set.refresh": "Auto refresh (seconds)",
        "set.refresh.off": "Disabled",
        "set.tray": "Minimize to the system tray on close",
        "set.autostart": "Start OmniMCP automatically on open",
        "set.save": "Save settings",
        "set.reset": "Restore defaults",
        "set.state_file": "State file",
        "set.saved": "Settings saved.",

        "tray.show": "Show",
        "tray.hide": "Hide",
        "tray.quit": "Quit",
        "tray.minimized": "OmniMCP-Studio is still running in the system tray.",
        "tray.started": "OmniMCP-Studio started.",

        "close.title": "Close OmniMCP-Studio",
        "close.question": "What do you want to do?",
        "close.exit": "Exit app",
        "close.tray": "Minimize to tray",
        "close.cancel": "Cancel",
        "close.remember": "Do not ask again (minimize to tray)",

        "about.title": "About",
        "about.body": (
            "<b>OmniMCP-Studio</b> v{version}<br>"
            "Control interface for OmniMCP, the semantic MCP router.<br><br>"
            "Derived from <b>OmniMCP</b> © Ibrahima BA — MIT license (see NOTICE.md)."
        ),

        "run.busy": "Another operation is already running.",
        "run.ok": "Operation completed.",
        "run.fail": "Operation failed (code {code}). Check the log.",
        "run.notfound": "OmniMCP executable not found: create the local environment.",
        "run.finished": "Finished",
        "run.running": "Running",
        "run.interrupted": "Interrupted",
        "run.server": "Server",
        "run.index": "Indexing",
        "run.rebuild": "Index rebuild",
        "run.environment": "Local environment",
        "run.diagnose": "Diagnostics",

        "reset.title": "Rebuild index",
        "reset.question": "The index will be deleted and recreated. Continue?",
        "reset.done": "Index deleted.",
        "reset.cancelled": "Operation cancelled.",
        "reset.server": "Index",
    },
}


class Translator:
    """Traduzione con callback per aggiornare la UI al cambio lingua."""

    def __init__(self, language: str = "it") -> None:
        self._language = language if language in STRINGS else "it"
        self._listeners: list[Callable[[], None]] = []

    @property
    def language(self) -> str:
        return self._language

    def set_language(self, language: str) -> None:
        if language in STRINGS and language != self._language:
            self._language = language
            self._notify()

    def subscribe(self, callback: Callable[[], None]) -> None:
        self._listeners.append(callback)

    def _notify(self) -> None:
        for callback in list(self._listeners):
            try:
                callback()
            except Exception:
                pass

    def tr(self, key: str) -> str:
        return STRINGS[self._language].get(key, STRINGS["it"].get(key, key))

    def languages(self) -> list[str]:
        return ["it", "en"]


translator = Translator("it")


def tr(key: str) -> str:
    return translator.tr(key)