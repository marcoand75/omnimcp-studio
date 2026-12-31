"""Internazionalizzazione (IT/EN) per OmniMCP-Studio.

Il dizionario contiene tutte le stringhe visibili: etichette, intestazioni,
tooltip, stati vuoti, messaggi di errore e nomi accessibili.  La formattazione
di numeri, orari e durate segue la lingua attiva (equivalente di `Intl`).
"""

from __future__ import annotations

import locale
from datetime import datetime
from typing import Callable

STRINGS: dict[str, dict[str, str]] = {
    "it": {
        "app.name": "OmniMCP-Studio",
        "app.tagline": "Gestione OmniMCP",

        "splash.step.config": "Caricamento configurazione",
        "splash.step.engine": "Verifica ambiente OmniMCP",
        "splash.step.mcp": "Lettura configurazione MCP",
        "splash.step.ui": "Preparazione interfaccia",
        "splash.footer": "versione {version}  •  MIT  •  marcoand75  •  derivato da OmniMCP (© Ibrahima BA)",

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
        "menu.docs": "Sito e documentazione…",
        "menu.repo": "Repository GitHub…",
        "menu.releases": "Release su GitHub…",
        "menu.engine": "OmniMCP Engine…",
        "menu.check_updates": "Controlla aggiornamenti…",
        "menu.about": "Informazioni",

        "dash.state": "Stato servizio",
        "dash.state.running": "Server in esecuzione",
        "dash.state.stopped": "Server fermo",
        "dash.state.working": "Operazione in corso",
        "dash.servers.active": "Server attivi",
        "dash.servers.ignored": "Server ignorati",
        "dash.servers.total": "Server configurati",
        "dash.servers.indexed": "Server indicizzati",
        "dash.errors": "Errori (sessione)",
        "dash.requests": "Richieste servite",
        "dash.toolcalls": "Tool eseguiti (sessione)",
        "dash.chart.share": "Attivi / ignorati",
        "dash.pie.running": "In corso",
        "dash.pie.idle": "Pronti",
        "dash.pie.ignored": "Ignorati",
        "dash.pie.empty": "Nessuno",
        "dash.usage.title": "Utilizzo",
        "dash.usage.tools": "Tool più usati",
        "dash.usage.empty": "Nessun tool eseguito in questa sessione: i dati compaiono quando i client MCP usano il router.",
        "dash.usage.summary": "{tools} tool · {servers} server",
        "dash.activity": "Attività recente",
        "dash.col.time": "Ora",
        "dash.col.action": "Operazione",
        "dash.col.status": "Stato",
        "dash.col.duration": "Durata",
        "dash.servers.table": "Statistiche per server",
        "dash.servers.empty": "Nessun server configurato.",
        "dash.servers.hint": "Tool indicizzati dal router e operazioni eseguite in questa sessione.",
        "dash.col.server": "Server",
        "dash.col.active": "Attivo",
        "dash.col.type": "Tipo",
        "dash.col.target": "Target",
        "dash.col.tools": "Tool",
        "dash.col.tool": "Tool",
        "dash.col.calls": "Esecuzioni",
        "dash.col.last": "Ultimo uso",
        "dash.col.ops": "Operazioni",
        "dash.col.detail": "Dettaglio",
        "dash.value.yes": "Sì",
        "dash.value.no": "No",
        "dash.ops.summary": "Operazioni sessione: {total} ({ok} OK, {errors} errori)",
        "dash.k.ops": "Operazioni sessione",
        "dash.refresh": "Aggiorna",
        "dash.tile.of": "{value} di {total} configurati",
        "dash.tile.ofx": "{ok} OK · {errors} errori",
        "op.progress": "Avanzamento: {done}/{total}",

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
        "act.output": "Output del processo",
        "act.output.empty": "Nessun output: avvia un'operazione per vedere le righe del processo.",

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
        "cfg.note": "I riferimenti {env:VAR} sono risolti da OmniMCP usando il file dedicato delle chiavi (mcp-servers.env).",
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
        "log.empty": "La console è vuota: nessuna riga corrisponde ai filtri attivi.",

        "set.general": "Generale",
        "set.appearance": "Aspetto",
        "set.paths": "Percorsi",
        "set.server": "Server",
        "set.behavior": "Comportamento",
        "set.language": "Lingua",
        "set.hint.language": "Lingua dell'interfaccia e tema chiaro/scuro.",
        "set.hint.deployment": "Cartella del motore OmniMCP: contiene .venv, mcp-servers.json e .env.",
        "set.hint.server": "Scegli 'Solo questo PC' per uso locale sicuro oppure 'Rete locale (LAN)' per collegarti da altri dispositivi. Con la LAN è consigliato impostare un token di sicurezza.",
        "set.hint.behavior": "Avvio del servizio, intervallo di aggiornamento (0 = solo manuale) e comportamento alla chiusura.",
        "set.lang.it": "Italiano",
        "set.lang.en": "English",
        "set.theme": "Tema",
        "set.theme.light": "Chiaro",
        "set.theme.dark": "Scuro",
        "set.deployment": "Cartella deployment OmniMCP",
        "set.browse": "Sfoglia…",
        "set.transport": "Trasporto predefinito",
        "set.host": "Host predefinito",
        "set.port": "Porta predefinita",
        "set.refresh": "Aggiornamento automatico (secondi)",
        "set.refresh.off": "Disattivato",
        "set.tray": "Riduci a icona nella barra delle applicazioni alla chiusura",
        "set.start": "Avvio del servizio",
        "set.start.auto": "Automatico all'avvio dell'app",
        "set.start.manual": "Manuale (avvio io il server)",
        "set.start.hint": "Con 'Automatico' il server OmniMCP viene avviato da Studio all'apertura.",
        "set.provider": "Provider modelli",
        "set.provider.openai": "OpenAI / endpoint remoto",
        "set.provider.local": "Modelli locali (nell'app)",
        "set.provider.hint": "Con 'Modelli locali' Studio installa un motore di inferenza e i modelli, poi punta OmniMCP agli endpoint locali.",
        "set.local.engine": "Motore di inferenza",
        "set.local.device": "Dispositivo",
        "set.local.device.cpu": "CPU (nessuna VRAM)",
        "set.local.device.gpu": "GPU (offload)",
        "set.local.tier": "Profilo (consumo crescente)",
        "set.local.install": "Installa modelli",
        "set.local.apply": "Applica al progetto",
        "set.local.serve": "Avvia server locale",
        "set.local.stop": "Ferma server locale",
        "set.local.tier.1": "Leggero (CPU)",
        "set.local.tier.2": "Medio (CPU/GPU)",
        "set.local.tier.3": "Pesante (GPU)",
        "set.local.engine.llamacpp": "llama.cpp (precompilato)",
        "set.local.engine.ollama": "Ollama",
        "set.local.engine.vllm": "vLLM",
        "local.tier.1.note": (
            "Embedding 350M multilingua (11 lingue, italiano incluso) + descrittore "
            "LFM3-1.7B 4-bit. Tutto in RAM, nessuna VRAM: va bene su qualsiasi PC. "
            "Qualità descrittive buone (IFStruct 93.7)."
        ),
        "local.tier.2.note": (
            "Stessi modelli con quantizzazione 6-bit: descrizioni più precise, "
            "~1,4 GB in più. Con GPU lo scarico via --n-gpu-layers libera RAM."
        ),
        "local.tier.3.note": (
            "Descrittore Qwen2.5-7B-Instruct 4-bit: massima qualità, ma GPU "
            "fortemente consigliata (su CPU è molto lento)."
        ),
        "local.engine.llamacpp.note": (
            "Scarica il binario ufficiale per Windows e i file GGUF, avvia due server "
            "OpenAI-compatibili (embedding 8081, chat 8082). Nessuna installazione di "
            "sistema, funziona anche solo CPU."
        ),
        "local.engine.ollama.note": (
            "Installa Ollama (winget) e scarica i modelli dal suo catalogo. Più semplice "
            "da aggiornare, ma l'installazione è di sistema e usa la GPU se disponibile."
        ),
        "local.engine.vllm.note": (
            "Massima velocità con GPU NVIDIA (batch). Richiede pip install vllm + CUDA: "
            "sconsigliato su CPU."
        ),
        "set.local.status": "Stato",
        "set.local.ready": "Installato e avviato",
        "set.local.missing": "Non installato",
        "set.local.running": "Server locale in esecuzione",
        "set.local.stopped": "Server locale fermo",
        "set.local.title": "Modelli locali",
        "set.local.installed": "Modelli e motore installati: puoi applicarli e avviare il server locale.",
        "set.preview.title": "Anteprima",
        "set.preview.hint": "Valori che verranno applicati quando salvi le impostazioni.",
        "set.preview.transport": "Trasporto",
        "set.preview.endpoint": "Endpoint",
        "set.preview.provider": "Provider",
        "set.preview.tier": "Profilo",
        "set.preview.deployment": "Deployment",
        "set.save": "Salva impostazioni",
        "set.reset": "Ripristina predefiniti",
        "set.state_file": "File di stato",
        "set.saved": "Impostazioni salvate.",

        # ---- shell: top bar, navigazione, telemetria, footer ----
        "shell.brand": "OmniMCP-Studio",
        "shell.version": "v{version}",
        "shell.menu": "Menu dell'applicazione",
        "shell.nav": "Navigazione principale",
        "shell.nav.dashboard": "Dashboard",
        "shell.nav.servers": "Server",
        "shell.nav.config": "Config",
        "shell.nav.operations": "Operazioni",
        "shell.nav.logs": "Log",
        "shell.nav.settings": "Impostazioni",
        "shell.telemetry": "Telemetria",
        "shell.telemetry.hint": "Indicatori compatti del servizio",
        "shell.theme.toggle": "Cambia tema",
        "shell.theme.light": "Chiaro",
        "shell.theme.dark": "Scuro",
        "shell.lang.toggle": "Cambia lingua",
        "shell.lang.it": "IT",
        "shell.lang.en": "EN",
        "shell.repo": "marcoand75 · MIT",
        "shell.repo.hint": "Autore: Marco Andreacchio (marcoand75) · Apri repository GitHub (MIT)",
        "shell.help": "?",
        "shell.help.hint": "Guida rapida, aggiornamenti GitHub e attribuzioni",
        "shell.footer.state": "Servizio",
        "shell.footer.queue": "Coda",
        "shell.footer.job": "Attività",
        "shell.footer.idle": "In attesa",
        "shell.footer.ready": "Pronto",
        "shell.footer.busy": "In corso",
        "shell.footer.error": "Errore",
        "shell.toast.dismiss": "Chiudi notifica",

        # ---- master-detail: colonna sinistra / colonna destra ----
        "detail.controls": "Controlli",
        "detail.monitor": "Monitoraggio",
        "detail.hint.monitor": "Colonna di monitoraggio: resta sempre visibile mentre scorri i controlli.",
        "dash.monitor.title": "Monitoraggio servizio",
        "dash.monitor.hint": "Stato del motore, code e risorse.",
        "dash.monitor.target": "Endpoint",
        "dash.monitor.engine": "Motore",
        "dash.monitor.engine.missing": "Non installato",
        "dash.monitor.engine.ready": "Installato",
        "dash.monitor.queue": "Operazioni in coda",
        "dash.monitor.queue.empty": "Nessuna operazione in coda.",
        "dash.monitor.requests": "Richieste servite",
        "dash.monitor.tools": "Tool eseguiti",
        "dash.monitor.errors": "Errori di sessione",
        "dash.detail.title": "Dettaglio server",
        "dash.detail.hint": "Seleziona un server per vederne i dettagli.",
        "dash.detail.empty": "Nessun server selezionato.",
        "dash.detail.type": "Tipo",
        "dash.detail.target": "Target",
        "dash.detail.tools": "Tool indicizzati",
        "dash.detail.state": "Stato",
        "dash.action.activate": "Attiva",
        "dash.action.deactivate": "Disattiva",

        # ---- guardrail: pulsanti disabilitati con spiegazione ----
        "guard.engine.missing": "OmniMCP non è installato: crea l'ambiente dalle Impostazioni.",
        "guard.server.running": "Il server è già in esecuzione: fermalo prima.",
        "guard.no.selection": "Seleziona una riga per procedere.",
        "guard.config.missing": "File di configurazione non presente: creane uno dall'Installazione guidata.",
        "guard.busy": "Operazione in corso: attendi il completamento.",
        "guard.local.notinstalled": "Modelli locali non installati: usa 'Installa modelli'.",

        # ---- editor: toolbar, gutter, contatori, validazione ----
        "editor.toolbar": "Barra strumenti editor",
        "editor.copy": "Copia",
        "editor.copied": "Copiato negli appunti.",
        "editor.validate": "Valida",
        "editor.expand": "Espandi",
        "editor.collapse": "Riduci",
        "editor.format": "Formatta",
        "editor.lines": "{count} righe",
        "editor.chars": "{count} caratteri",
        "editor.gutter": "Numeri di riga",
        "editor.valid": "Sintassi valida",
        "editor.invalid": "Sintassi non valida",
        "editor.json.valid": "JSON valido",
        "editor.json.invalid": "JSON non valido",

        # ---- tabelle: ordinamento e stati vuoti ----
        "table.sort.asc": "Ordina in senso crescente",
        "table.sort.desc": "Ordina in senso decrescente",
        "table.empty": "Nessun dato disponibile.",
        "table.col.active": "Attivo",
        "table.col.state": "Stato",
        "table.col.count": "Conteggio",
        "table.row.count": "{count} righe",
        "state.active": "Attivo",
        "state.inactive": "Disattivo",
        "state.ok": "Completato",
        "state.failed": "Fallito",
        "state.running": "In corso",
        "state.queued": "In coda",
        "state.idle": "Inattivo",
        "duration.hours": "{hours}h {minutes:02d}m",
        "duration.minutes": "{minutes}m {seconds:02d}s",
        "duration.seconds": "{seconds}s",

        # ---- runner / diagnostica / statistiche (messaggi utente) ----
        "run.phase.indexing": "Indicizzazione di {count} server",
        "run.phase.indexed": "Indicizzati {count} server",
        "run.phase.server_ready": "Server attivo con {count} server indicizzati",
        "run.phase.indexing_done": "Indicizzazione completata",
        "run.phase.summary": "Completato: {servers} server, {tools} tool, {errors} errori",
        "run.phase.running": "Server in esecuzione",
        "run.phase.busy": "Un'altra operazione è già in corso",
        "run.phase.done": "{task}: completato",
        "run.phase.exit": "{task}: uscita con codice {code}",
        "run.phase.interrupted": "{task}: interrotto",
        "run.phase.local.env": ".env aggiornato: {path}",
        "run.phase.local.error": "Errore scrittura .env: {error}",
        "run.local.config": "Configurazione locale",
        "run.local.models": "Modelli locali: {label}",
        "run.local.server": "Server locale: {label}",
        "run.uv.missing": "uv non trovato: installa uv per creare l'ambiente locale",
        "run.exe.missing": "Eseguibile OmniMCP non trovato (crea l'ambiente locale)",
        "doctor.title": "Diagnostica OmniMCP-Studio",
        "doctor.end": "Fine diagnostica",
        "doctor.folder": "Cartella OmniMCP",
        "doctor.exe": "Eseguibile OmniMCP",
        "doctor.uv": "uv",
        "doctor.apikey": "OPENAI_API_KEY",
        "doctor.apikey.chars": "{count} caratteri",
        "doctor.endpoint": "Endpoint OpenAI",
        "doctor.endpoint.default": "OpenAI ufficiale",
        "doctor.descriptor": "Modello descrittore",
        "doctor.embedding": "Modello embedding",
        "doctor.qdrant": "Modalità Qdrant",
        "doctor.offload": "TOOL_OFFLOADED_DATA_PATH",
        "doctor.envkeys": "Chiavi {env:VAR} referenziate",
        "doctor.envkeys.ok": "ok",
        "doctor.envkeys.missing": "mancanti: {keys}",
        "doctor.json": "mcp-servers.json valido",
        "doctor.qdrant_client": "qdrant-client",
        "doctor.pyside": "PySide6 (interfaccia)",
        "doctor.yes": "sì",
        "doctor.no": "no",
        "stats.error.local": "Qdrant non in modalità file locale (nessuna statistica disponibile).",
        "stats.error.index": "Indice non presente: {path}",
        "stats.reset.unavailable": "Qdrant non in modalità file locale: reset non applicabile.",
        "stats.reset.none": "Nessun indice da eliminare.",
        "stats.reset.done": "Indice eliminato: {path}",
        "stats.reset.error": "Errore eliminazione indice: {error}",
        "cfg.error.line": "riga {line}: manca '=' -> {value}",
        "cfg.error.env": "riga {line}: variabile non valida -> {value}",
        "prereq.critical": "critico",
        "prereq.critical.mark": "[critico]",
        "prereq.critical.mark.en": "[critical]",
        "build.source": "sorgente",
        "build.binary": "eseguibile",
        "build.stamp": "v{version} · {mode} · {date} · Marco Andreacchio (MIT)",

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
        "close.remember": "Ricorda la mia scelta",

        "about.title": "Informazioni",
        "about.body": (
            "<b>OmniMCP-Studio</b> v{version}<br>"
            "Interfaccia desktop Windows (PySide6) per <b>OmniMCP Engine</b>, "
            "il router MCP semantico.<br><br>"
            "Autore: <b>Marco Andreacchio</b> "
            "(<a href='https://github.com/marcoand75'>marcoand75</a> · "
            "marcoand75@gmail.com)<br>"
            "Sito e guide: <a href='{site}'>{site}</a><br>"
            "Repository: <a href='{repo}'>marcoand75/omnimcp-studio</a> · "
            "<a href='{repo}/releases'>Releases</a><br>"
            "Motore: <a href='{engine}'>marcoand75/omnimcp-engine</a><br><br>"
            "Derivato da <a href='{upstream}'><b>OmniMCP</b></a> © 2025 Ibrahima BA — "
            "licenza <b>MIT</b> (vedi <code>LICENSE</code>, <code>NOTICE.md</code> e "
            "<code>THIRD-PARTY-NOTICES.txt</code>)."
        ),

        "upd.title": "Aggiornamenti",
        "upd.checking": "Controllo aggiornamenti su GitHub…",
        "upd.available": "È disponibile la nuova versione <b>v{latest}</b> (attuale: v{current}).",
        "upd.up_to_date": "OmniMCP-Studio è già aggiornato (v{current}).",
        "upd.error": "Impossibile controllare gli aggiornamenti:\n{error}",
        "upd.open_release": "Apri pagina Release",
        "upd.download_install": "Scarica e installa",
        "upd.downloading": "Download e verifica SHA-256 da GitHub in corso…",
        "upd.download_failed": "Download aggiornamento non riuscito:\n{error}",
        "upd.ready_restart": (
            "Pacchetto verificato con successo:\n{path}\n\n"
            "Applicare l'aggiornamento ora? L'app si chiuderà per sostituire i binari "
            "mantenendo intatti configurazioni, server MCP e modelli."
        ),
        "guide.title": "Guida rapida & Attribuzioni",
        "guide.body": (
            "<b>OmniMCP-Studio</b> v{version} — <b>MIT License</b><br>"
            "Autore: <b>Marco Andreacchio</b> (<a href='{repo}'>marcoand75</a> · "
            "marcoand75@gmail.com) · <a href='{site}'>Sito e documentazione</a><br><br>"
            "<b>Avvio in 3 passi:</b><br>"
            "1. <b>Config &amp; Server MCP</b>: aggiungi i tuoi server in <code>mcp-servers.json</code> "
            "e imposta <code>.env</code> (OpenAI, endpoint compatibile o <b>Modelli locali</b>).<br>"
            "2. <b>Dashboard → Avvia server</b>: indicizza i tool una volta sola, poi collega "
            "il tuo client MCP all'endpoint mostrato nella toolbar.<br>"
            "3. <b>Impostazioni semplificate</b>: usa <i>Solo questo PC</i> oppure <i>LAN</i> con "
            "token Bearer, e controlla gli aggiornamenti diretti da GitHub."
            "<br><br><small>Motore: <a href='{engine}'>omnimcp-engine</a> · "
            "Upstream: <a href='{upstream}'>milkymap/omnimcp</a> © 2025 Ibrahima BA</small>"
        ),
        "guide.docs": "Sito && Guide",
        "guide.repo": "GitHub",
        "guide.updates": "Aggiornamenti",
        "guide.about": "Informazioni",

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

        # ---- primo avvio: pagina prerequisiti e configurazione guidata ----
        "prereq.title": "Controllo prerequisiti",
        "prereq.intro": "Verifica dei componenti necessari al funzionamento di OmniMCP-Studio.",
        "prereq.all_ok": "Tutti i prerequisiti sono soddisfatti.",
        "prereq.blocking": "Prerequisiti essenziali mancanti: l'applicazione non può funzionare.",
        "prereq.warnings": "Componenti mancanti: completa la configurazione guidata per prepararli.",
        "prereq.recheck": "Ricontrolla",
        "prereq.wizard": "Configurazione guidata…",
        "prereq.continue": "Continua comunque",
        "prereq.quit": "Esci",
        "prereq.col.check": "Controllo",
        "prereq.col.status": "Stato",
        "prereq.col.detail": "Dettaglio",
        "prereq.status.ok": "OK",
        "prereq.status.missing": "MANCANTE",
        "prereq.last_check": "Ultimo controllo: {time}",
        "prereq.summary": "{missing} mancanti, {critical} critici",
        "pr.engine": "Motore OmniMCP incorporato",
        "pr.deployment": "Cartella deployment OmniMCP",
        "pr.exe": "Eseguibile OmniMCP (omnimcp.exe)",
        "pr.uv": "uv (gestore degli ambienti Python)",
        "pr.config": "File mcp-servers.json",
        "pr.apikey": "Chiave OPENAI_API_KEY",
        "pr.data": "Cartella dei dati scrivibile",
        "wizard.title": "Configurazione guidata di OmniMCP-Studio",
        "wizard.welcome.title": "Benvenuto",
        "wizard.welcome.body": (
            "Questa configurazione guidata prepara l'ambiente locale in pochi passi: "
            "lingua, cartella di installazione del motore, server MCP e chiavi API. "
            "Potrai cambiare tutto in seguito dal pannello Impostazioni."
        ),
        "wizard.language": "Lingua dell'interfaccia",
        "wizard.next": "Avanti >",
        "wizard.back": "< Indietro",
        "wizard.finish": "Fine",
        "wizard.cancel": "Annulla",
        "wizard.env.title": "Ambiente OmniMCP",
        "wizard.env.deployment": "Cartella deployment",
        "wizard.env.browse": "Sfoglia…",
        "wizard.env.state": "Stato",
        "wizard.env.install": "Installa / aggiorna ambiente",
        "wizard.env.running": "Installazione dell'ambiente in corso…",
        "wizard.env.done": "Ambiente pronto: omnimcp.exe disponibile.",
        "wizard.env.fail": "Installazione non riuscita: controlla l'output sopra.",
        "wizard.env.absent": "La cartella non esiste ancora: verrà creata durante l'installazione.",
        "wizard.env.ready": "Ambiente già presente.",
        "wizard.uv.missing": (
            "uv non trovato. Installalo da https://docs.astral.sh/uv/ e riprova "
            "(lo installa anche scripts\\setup.ps1)."
        ),
        "wizard.servers.title": "Server MCP",
        "wizard.servers.file": "mcp-servers.json",
        "wizard.servers.missing": "File assente.",
        "wizard.servers.create": "Crea file minimo",
        "wizard.servers.created": "File creato con zero server: aggiungili dal pannello Server MCP.",
        "wizard.servers.found": "{count} server configurati.",
        "wizard.servers.path": "Percorso",
        "wizard.config.title": "Configurazione essenziale",
        "wizard.config.hint": (
            "Chiavi e modelli usati dal motore OmniMCP: vengono salvati nel file .env "
            "della cartella deployment."
        ),
        "wizard.config.key": "Chiave API (OPENAI_API_KEY)",
        "wizard.config.baseurl": "Endpoint OpenAI-compatibile (opzionale)",
        "wizard.config.descriptor": "Modello descrittore",
        "wizard.config.embedding": "Modello embedding",
        "wizard.config.index": "Nome dell'indice",
        "wizard.config.qdrant": "Cartella dati Qdrant",
        "wizard.config.key.placeholder": "incolla chiave provider (o lascia vuota per endpoint locale)",
        "wizard.summary.title": "Riepilogo",
        "wizard.summary.deployment": "Cartella deployment: {path}",
        "wizard.summary.engine": "Ambiente locale: {state}",
        "wizard.summary.servers": "mcp-servers.json: {state}",
        "wizard.summary.env": "Chiavi API: {state}",
        "wizard.summary.done": "Configurazione completata: puoi iniziare a usare OmniMCP-Studio.",
        "wizard.state.ready": "pronto",
        "wizard.state.missing": "mancante",
        "wizard.state.configured": "configurato",
        "wizard.state.to_configure": "da configurare",

        # ---- aggiornamenti dashboard, rete, log, impostazioni semplificate ----
        "dash.state.external": "Attivo (rete / esterno)",
        "dash.source.live": "Dati live",
        "dash.source.external": "Dati rete",
        "dash.source.disk": "Storico locale",
        "dash.source.none": "In attesa dati",
        "dash.tools.indexed": "Tool indicizzati",
        "dash.latency.avg": "Latenza media",
        "dash.tile.indexed_hint": "{ignored} server ignorati",
        "dash.tile.searches": "{count} ricerche semantiche",
        "dash.tile.session": "{count} in questa sessione",
        "dash.tile.error_rate": "Tasso errore: {rate}%",
        "dash.tile.latency_hint": "tempo medio risposta tool",
        "dash.chart.per_server": "Esecuzioni per server MCP",
        "dash.chart.per_server.empty": "Nessuna chiamata registrata ancora: avvia il server e usa un client MCP per vedere il grafico.",
        "dash.chart.tools_fallback": "Tool indicizzati per server",
        "dash.chart.hourly": "Attività ultime 24 ore",
        "dash.col.errors": "Errori",
        "dash.col.latency": "Latenza",
        "dash.detail.last_tool": "Ultimo tool",
        "dash.monitor.uptime": "Uptime",
        "dash.last_error": "Ultimo errore",
        "dash.no_recent_errors": "Nessun errore recente.",
        "state.running": "In esecuzione",
        "state.starting": "Avvio…",
        "state.failed": "Errore",
        "state.ready": "Pronto",
        "act.restart": "Riavvia",
        "guard.server.external": "Un server OmniMCP risponde già su questo indirizzo/porta: puoi monitorarlo qui senza avviare un duplicato.",
        "net.copy_url": "Copia URL",
        "net.connect_btn": "Connetti client…",
        "net.copied": "URL copiato negli appunti: {url}",
        "net.testing": "Verifica connessione in corso…",
        "net.already_running": "Un server OmniMCP è già attivo su {url}.",
        "net.local_url": "URL locale",
        "net.lan_url": "URL rete (LAN)",
        "net.local_only": "Solo questo PC",
        "net.auth.label": "Sicurezza API",
        "net.auth.on": "Protetto (token attivo)",
        "net.auth.open_warn": "Aperto in LAN (consigliato token)",
        "net.auth.off_local": "Locale senza token",
        "net.guide.title": "Collega un client MCP",
        "net.guide.intro": "Copia uno di questi blocchi nella configurazione del tuo client AI (OpenCode, Claude Desktop, Cursor…) per usare tutti i server MCP tramite OmniMCP.",
        "net.guide.auth_warn": "Attenzione: il server è esposto in rete locale senza token di sicurezza. Puoi impostarne uno in Impostazioni → Server.",
        "net.guide.close": "Chiudi",
        "set.access_mode": "Accesso di rete",
        "set.access.local": "Solo questo PC (127.0.0.1)",
        "set.access.lan": "Rete locale / LAN (0.0.0.0)",
        "set.access.custom": "Indirizzo personalizzato",
        "set.auth.token": "Token sicurezza API (opzionale)",
        "set.auth.placeholder": "lascia vuoto per nessun token",
        "set.auth.show": "Mostra",
        "set.auth.hide": "Nascondi",
        "set.auth.generate": "Genera",
        "set.close_behavior": "Alla chiusura della finestra",
        "set.close.ask": "Chiedi ogni volta",
        "set.close.tray": "Riduci a icona (tray)",
        "set.close.exit": "Esci completamente",
        "set.conn.status": "Connessione",
        "set.conn.unknown": "Non verificata",
        "set.conn.online": "Online",
        "set.conn.offline": "Offline",
        "set.conn.auth_err": "Token errato (401)",
        "set.conn.test": "Testa connessione",
        "log.cat.all": "Tutte le categorie",
        "log.cat.server": "Server HTTP",
        "log.cat.tool": "Esecuzioni tool",
        "log.cat.index": "Indicizzazione",
        "log.cat.local": "Modelli locali",
        "log.cat.system": "Sistema",
        "log.counters": "Righe: {total} · Avvisi: {warns} · Errori: {errors}",
        "cfg.help.mcp-servers.json": "Elenco dei server MCP da collegare. Imposta \"ignore\": true per disattivare temporaneamente un server.",
        "cfg.help..env": "Impostazioni principali del motore OmniMCP (chiave API AI, endpoint, Qdrant, token di sicurezza OMNIMCP_AUTH_TOKEN).",
        "cfg.help.mcp-servers.env": "Chiavi segrete usate dai singoli server MCP tramite i riferimenti {env:NOME_CHIAVE}.",
        "cfg.discard_confirm": "Ci sono modifiche non salvate in {file}. Vuoi ricaricare dal disco e perderle?",
        "doctor.network_auth": "Token sicurezza rete (OMNIMCP_AUTH_TOKEN)",
        "doctor.network_auth.ok": "Configurato",
        "doctor.network_auth.warn": "Non impostato su host 0.0.0.0 (consigliato in LAN)",
        "doctor.health": "Endpoint HTTP /health",
        "doctor.health.online": "Online e raggiungibile",
        "doctor.health.offline": "Non in esecuzione",
        "set.about.title": "Informazioni e Aggiornamenti",
        "set.about.credits": "di Marco Andreacchio (marcoand75) · derivato da OmniMCP (© Ibrahima BA) · Licenza MIT",
        "set.about.updates": "Aggiornamenti…",
        "set.about.site": "Sito web",
        "set.about.repo": "GitHub",
        "cfg.unsaved.exit": "Ci sono modifiche non salvate in: {files}.\nVuoi uscire senza salvare?",
        "wizard.step": "Passo {current} di {total}",
    },
    "en": {
        "app.name": "OmniMCP-Studio",
        "app.tagline": "OmniMCP control center",

        "splash.step.config": "Loading configuration",
        "splash.step.engine": "Checking OmniMCP environment",
        "splash.step.mcp": "Reading MCP configuration",
        "splash.step.ui": "Preparing interface",
        "splash.footer": "version {version}  •  MIT  •  marcoand75  •  derived from OmniMCP (© Ibrahima BA)",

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
        "menu.docs": "Website && documentation…",
        "menu.repo": "GitHub repository…",
        "menu.releases": "GitHub releases…",
        "menu.engine": "OmniMCP Engine…",
        "menu.check_updates": "Check for updates…",
        "menu.about": "About",

        "dash.state": "Service status",
        "dash.state.running": "Server running",
        "dash.state.stopped": "Server stopped",
        "dash.state.working": "Operation in progress",
        "dash.servers.active": "Active servers",
        "dash.servers.ignored": "Ignored servers",
        "dash.servers.total": "Configured servers",
        "dash.servers.indexed": "Indexed servers",
        "dash.errors": "Errors (session)",
        "dash.requests": "Requests served",
        "dash.toolcalls": "Tools executed (session)",
        "dash.chart.share": "Active / ignored",
        "dash.pie.running": "Running",
        "dash.pie.idle": "Ready",
        "dash.pie.ignored": "Ignored",
        "dash.pie.empty": "None",
        "dash.usage.title": "Usage",
        "dash.usage.tools": "Most used tools",
        "dash.usage.empty": "No tool executed in this session: data appears when MCP clients use the router.",
        "dash.usage.summary": "{tools} tools · {servers} servers",
        "dash.activity": "Recent activity",
        "dash.col.time": "Time",
        "dash.col.action": "Operation",
        "dash.col.status": "Status",
        "dash.col.duration": "Duration",
        "dash.servers.table": "Server statistics",
        "dash.servers.empty": "No server configured.",
        "dash.servers.hint": "Tools indexed by the router and operations run in this session.",
        "dash.col.server": "Server",
        "dash.col.active": "Active",
        "dash.col.type": "Type",
        "dash.col.target": "Target",
        "dash.col.tools": "Tools",
        "dash.col.tool": "Tool",
        "dash.col.calls": "Calls",
        "dash.col.last": "Last used",
        "dash.col.ops": "Operations",
        "dash.col.detail": "Detail",
        "dash.value.yes": "Yes",
        "dash.value.no": "No",
        "dash.ops.summary": "Session operations: {total} ({ok} OK, {errors} errors)",
        "dash.k.ops": "Session operations",
        "dash.refresh": "Refresh",
        "dash.tile.of": "{value} of {total} configured",
        "dash.tile.ofx": "{ok} OK · {errors} errors",
        "op.progress": "Progress: {done}/{total}",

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
        "act.output": "Process output",
        "act.output.empty": "No output yet: run an operation to see the process lines.",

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
        "log.empty": "The console is empty: no line matches the active filters.",

        "set.general": "General",
        "set.appearance": "Appearance",
        "set.paths": "Paths",
        "set.server": "Server",
        "set.behavior": "Behaviour",
        "set.language": "Language",
        "set.hint.language": "Interface language and light/dark theme.",
        "set.hint.deployment": "OmniMCP engine folder: contains .venv, mcp-servers.json and .env.",
        "set.hint.server": "Choose 'This PC only' for safe local use, or 'Local network (LAN)' to connect from other devices. When using LAN, setting an API security token is recommended.",
        "set.hint.behavior": "Service start, refresh interval (0 = manual only) and close behaviour.",
        "set.lang.it": "Italian",
        "set.lang.en": "English",
        "set.theme": "Theme",
        "set.theme.light": "Light",
        "set.theme.dark": "Dark",
        "set.deployment": "OmniMCP deployment folder",
        "set.browse": "Browse…",
        "set.transport": "Default transport",
        "set.host": "Default host",
        "set.port": "Default port",
        "set.refresh": "Auto refresh (seconds)",
        "set.refresh.off": "Disabled",
        "set.tray": "Minimize to the system tray on close",
        "set.start": "Service start",
        "set.start.auto": "Automatic when the app starts",
        "set.start.manual": "Manual (I start the server)",
        "set.start.hint": "With 'Automatic' Studio starts the OmniMCP server when the app opens.",
        "set.provider": "Model provider",
        "set.provider.openai": "OpenAI / remote endpoint",
        "set.provider.local": "Local models (in-app)",
        "set.provider.hint": "With 'Local models' Studio installs an inference engine and the models, then points OmniMCP to the local endpoints.",
        "set.local.engine": "Inference engine",
        "set.local.device": "Device",
        "set.local.device.cpu": "CPU (no VRAM)",
        "set.local.device.gpu": "GPU (offload)",
        "set.local.tier": "Profile (increasing footprint)",
        "set.local.install": "Install models",
        "set.local.apply": "Apply to project",
        "set.local.serve": "Start local server",
        "set.local.stop": "Stop local server",
        "set.local.tier.1": "Light (CPU)",
        "set.local.tier.2": "Medium (CPU/GPU)",
        "set.local.tier.3": "Heavy (GPU)",
        "set.local.engine.llamacpp": "llama.cpp (prebuilt)",
        "set.local.engine.ollama": "Ollama",
        "set.local.engine.vllm": "vLLM",
        "local.tier.1.note": (
            "350M multilingual embedding (11 languages, Italian included) + LFM3-1.7B "
            "4-bit descriptor. All in RAM, no VRAM: it fits any PC. Good description "
            "quality (IFStruct 93.7)."
        ),
        "local.tier.2.note": (
            "Same models with 6-bit quantization: more precise descriptions, ~1.4 GB "
            "more. On GPU the download via --n-gpu-layers frees RAM."
        ),
        "local.tier.3.note": (
            "Qwen2.5-7B-Instruct 4-bit descriptor: top quality, but a GPU is strongly "
            "recommended (on CPU it is very slow)."
        ),
        "local.engine.llamacpp.note": (
            "Downloads the official Windows binary and the GGUF files, starts two "
            "OpenAI-compatible servers (embedding 8081, chat 8082). No system install, "
            "it also works on CPU only."
        ),
        "local.engine.ollama.note": (
            "Installs Ollama (winget) and downloads the models from its catalogue. "
            "Easier to update, but it is a system install and it uses the GPU when "
            "available."
        ),
        "local.engine.vllm.note": (
            "Maximum speed with an NVIDIA GPU (batching). Requires pip install vllm + "
            "CUDA: not recommended on CPU."
        ),
        "set.local.status": "Status",
        "set.local.ready": "Installed and started",
        "set.local.missing": "Not installed",
        "set.local.running": "Local server running",
        "set.local.stopped": "Local server stopped",
        "set.local.title": "Local models",
        "set.local.installed": "Models and engine installed: you can apply them and start the local server.",
        "set.preview.title": "Preview",
        "set.preview.hint": "Values that will be applied when you save the settings.",
        "set.preview.transport": "Transport",
        "set.preview.endpoint": "Endpoint",
        "set.preview.provider": "Provider",
        "set.preview.tier": "Profile",
        "set.preview.deployment": "Deployment",
        "set.save": "Save settings",
        "set.reset": "Restore defaults",
        "set.state_file": "State file",
        "set.saved": "Settings saved.",

        # ---- shell: top bar, navigation, telemetry, footer ----
        "shell.brand": "OmniMCP-Studio",
        "shell.version": "v{version}",
        "shell.menu": "Application menu",
        "shell.nav": "Main navigation",
        "shell.nav.dashboard": "Dashboard",
        "shell.nav.servers": "Servers",
        "shell.nav.config": "Config",
        "shell.nav.operations": "Operations",
        "shell.nav.logs": "Log",
        "shell.nav.settings": "Settings",
        "shell.telemetry": "Telemetry",
        "shell.telemetry.hint": "Compact service indicators",
        "shell.theme.toggle": "Switch theme",
        "shell.theme.light": "Light",
        "shell.theme.dark": "Dark",
        "shell.lang.toggle": "Switch language",
        "shell.lang.it": "IT",
        "shell.lang.en": "EN",
        "shell.repo": "marcoand75 · MIT",
        "shell.repo.hint": "Author: Marco Andreacchio (marcoand75) · Open GitHub repository (MIT)",
        "shell.help": "?",
        "shell.help.hint": "Quick guide, GitHub updates & attributions",
        "shell.footer.state": "Service",
        "shell.footer.queue": "Queue",
        "shell.footer.job": "Activity",
        "shell.footer.idle": "Idle",
        "shell.footer.ready": "Ready",
        "shell.footer.busy": "Running",
        "shell.footer.error": "Error",
        "shell.toast.dismiss": "Dismiss notification",

        # ---- master-detail: left column / right column ----
        "detail.controls": "Controls",
        "detail.monitor": "Monitoring",
        "detail.hint.monitor": "Monitoring column: it stays visible while you scroll the controls.",
        "dash.monitor.title": "Service monitoring",
        "dash.monitor.hint": "Engine state, queues and resources.",
        "dash.monitor.target": "Endpoint",
        "dash.monitor.engine": "Engine",
        "dash.monitor.engine.missing": "Not installed",
        "dash.monitor.engine.ready": "Installed",
        "dash.monitor.queue": "Queued operations",
        "dash.monitor.queue.empty": "No queued operation.",
        "dash.monitor.requests": "Served requests",
        "dash.monitor.tools": "Executed tools",
        "dash.monitor.errors": "Session errors",
        "dash.detail.title": "Server detail",
        "dash.detail.hint": "Select a server to see its details.",
        "dash.detail.empty": "No server selected.",
        "dash.detail.type": "Type",
        "dash.detail.target": "Target",
        "dash.detail.tools": "Indexed tools",
        "dash.detail.state": "State",
        "dash.action.activate": "Enable",
        "dash.action.deactivate": "Disable",

        # ---- guardrails: disabled buttons with an explanation ----
        "guard.engine.missing": "OmniMCP is not installed: create the environment from Settings.",
        "guard.server.running": "The server is already running: stop it first.",
        "guard.no.selection": "Select a row to proceed.",
        "guard.config.missing": "Configuration file missing: create one from the setup wizard.",
        "guard.busy": "Operation in progress: wait for it to finish.",
        "guard.local.notinstalled": "Local models are not installed: use 'Install models'.",

        # ---- editor: toolbar, gutter, counters, validation ----
        "editor.toolbar": "Editor toolbar",
        "editor.copy": "Copy",
        "editor.copied": "Copied to the clipboard.",
        "editor.validate": "Validate",
        "editor.expand": "Expand",
        "editor.collapse": "Collapse",
        "editor.format": "Format",
        "editor.lines": "{count} lines",
        "editor.chars": "{count} characters",
        "editor.gutter": "Line numbers",
        "editor.valid": "Valid syntax",
        "editor.invalid": "Invalid syntax",
        "editor.json.valid": "Valid JSON",
        "editor.json.invalid": "Invalid JSON",

        # ---- tables: sorting and empty states ----
        "table.sort.asc": "Sort ascending",
        "table.sort.desc": "Sort descending",
        "table.empty": "No data available.",
        "table.col.active": "Active",
        "table.col.state": "State",
        "table.col.count": "Count",
        "table.row.count": "{count} rows",
        "state.active": "Active",
        "state.inactive": "Inactive",
        "state.ok": "Completed",
        "state.failed": "Failed",
        "state.running": "Running",
        "state.queued": "Queued",
        "state.idle": "Idle",
        "duration.hours": "{hours}h {minutes:02d}m",
        "duration.minutes": "{minutes}m {seconds:02d}s",
        "duration.seconds": "{seconds}s",

        # ---- runner / diagnostics / statistics (user-facing messages) ----
        "run.phase.indexing": "Indexing {count} servers",
        "run.phase.indexed": "Indexed {count} servers",
        "run.phase.server_ready": "Server running with {count} indexed servers",
        "run.phase.indexing_done": "Indexing completed",
        "run.phase.summary": "Completed: {servers} servers, {tools} tools, {errors} errors",
        "run.phase.running": "Server running",
        "run.phase.busy": "Another operation is already running",
        "run.phase.done": "{task}: completed",
        "run.phase.exit": "{task}: exited with code {code}",
        "run.phase.interrupted": "{task}: interrupted",
        "run.phase.local.env": ".env updated: {path}",
        "run.phase.local.error": "Error writing .env: {error}",
        "run.local.config": "Local configuration",
        "run.local.models": "Local models: {label}",
        "run.local.server": "Local server: {label}",
        "run.uv.missing": "uv not found: install uv to create the local environment",
        "run.exe.missing": "OmniMCP executable not found (create the local environment)",
        "doctor.title": "OmniMCP-Studio diagnostics",
        "doctor.end": "End of diagnostics",
        "doctor.folder": "OmniMCP folder",
        "doctor.exe": "OmniMCP executable",
        "doctor.uv": "uv",
        "doctor.apikey": "OPENAI_API_KEY",
        "doctor.apikey.chars": "{count} characters",
        "doctor.endpoint": "OpenAI endpoint",
        "doctor.endpoint.default": "Official OpenAI",
        "doctor.descriptor": "Descriptor model",
        "doctor.embedding": "Embedding model",
        "doctor.qdrant": "Qdrant mode",
        "doctor.offload": "TOOL_OFFLOADED_DATA_PATH",
        "doctor.envkeys": "Referenced {env:VAR} keys",
        "doctor.envkeys.ok": "ok",
        "doctor.envkeys.missing": "missing: {keys}",
        "doctor.json": "Valid mcp-servers.json",
        "doctor.qdrant_client": "qdrant-client",
        "doctor.pyside": "PySide6 (interface)",
        "doctor.yes": "yes",
        "doctor.no": "no",
        "stats.error.local": "Qdrant is not in local file mode (no statistics available).",
        "stats.error.index": "Index missing: {path}",
        "stats.reset.unavailable": "Qdrant is not in local file mode: reset not applicable.",
        "stats.reset.none": "No index to delete.",
        "stats.reset.done": "Index deleted: {path}",
        "stats.reset.error": "Error deleting the index: {error}",
        "cfg.error.line": "line {line}: missing '=' -> {value}",
        "cfg.error.env": "line {line}: invalid variable -> {value}",
        "prereq.critical": "critical",
        "prereq.critical.mark": "[critico]",
        "prereq.critical.mark.en": "[critical]",
        "build.source": "source",
        "build.binary": "executable",
        "build.stamp": "v{version} · {mode} · {date} · Marco Andreacchio (MIT)",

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
        "close.remember": "Remember my choice",

        "about.title": "About",
        "about.body": (
            "<b>OmniMCP-Studio</b> v{version}<br>"
            "Windows desktop UI (PySide6) for <b>OmniMCP Engine</b>, "
            "the semantic MCP router.<br><br>"
            "Author: <b>Marco Andreacchio</b> "
            "(<a href='https://github.com/marcoand75'>marcoand75</a> · "
            "marcoand75@gmail.com)<br>"
            "Website & docs: <a href='{site}'>{site}</a><br>"
            "Repository: <a href='{repo}'>marcoand75/omnimcp-studio</a> · "
            "<a href='{repo}/releases'>Releases</a><br>"
            "Engine: <a href='{engine}'>marcoand75/omnimcp-engine</a><br><br>"
            "Derived from <a href='{upstream}'><b>OmniMCP</b></a> © 2025 Ibrahima BA — "
            "<b>MIT</b> license (see <code>LICENSE</code>, <code>NOTICE.md</code> and "
            "<code>THIRD-PARTY-NOTICES.txt</code>)."
        ),

        "upd.title": "Updates",
        "upd.checking": "Checking GitHub for updates…",
        "upd.available": "A new version <b>v{latest}</b> is available (current: v{current}).",
        "upd.up_to_date": "OmniMCP-Studio is up to date (v{current}).",
        "upd.error": "Could not check for updates:\n{error}",
        "upd.open_release": "Open Release page",
        "upd.download_install": "Download && install",
        "upd.downloading": "Downloading and verifying SHA-256 package from GitHub…",
        "upd.download_failed": "Update download failed:\n{error}",
        "upd.ready_restart": (
            "Verified package ready:\n{path}\n\n"
            "Apply the update now? OmniMCP-Studio will close to swap application binaries "
            "while preserving your configurations, MCP servers, and models."
        ),
        "guide.title": "Quick Guide & Attributions",
        "guide.body": (
            "<b>OmniMCP-Studio</b> v{version} — <b>MIT License</b><br>"
            "Author: <b>Marco Andreacchio</b> (<a href='{repo}'>marcoand75</a> · "
            "marcoand75@gmail.com) · <a href='{site}'>Docs &amp; Website</a><br><br>"
            "<b>Quick start in 3 steps:</b><br>"
            "1. <b>Config &amp; MCP Servers</b>: configure your servers in <code>mcp-servers.json</code> "
            "and set <code>.env</code> (OpenAI, compatible endpoint, or <b>Local models</b>).<br>"
            "2. <b>Dashboard → Start server</b>: index tools once, then point your MCP client to "
            "the endpoint shown in the top bar.<br>"
            "3. <b>Simplified Settings</b>: pick <i>This PC only</i> or <i>LAN</i> with a Bearer "
            "token, and check GitHub releases directly from the app."
            "<br><br><small>Engine: <a href='{engine}'>omnimcp-engine</a> · "
            "Upstream: <a href='{upstream}'>milkymap/omnimcp</a> © 2025 Ibrahima BA</small>"
        ),
        "guide.docs": "Website && Docs",
        "guide.repo": "GitHub",
        "guide.updates": "Check updates",
        "guide.about": "About",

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

        # ---- first run: prerequisite page and setup wizard ----
        "prereq.title": "Prerequisite check",
        "prereq.intro": "Checking the components required by OmniMCP-Studio.",
        "prereq.all_ok": "All prerequisites are satisfied.",
        "prereq.blocking": "Essential prerequisites are missing: the application cannot run.",
        "prereq.warnings": "Missing components: run the setup wizard to prepare them.",
        "prereq.recheck": "Re-check",
        "prereq.wizard": "Setup wizard…",
        "prereq.continue": "Continue anyway",
        "prereq.quit": "Quit",
        "prereq.col.check": "Check",
        "prereq.col.status": "Status",
        "prereq.col.detail": "Detail",
        "prereq.status.ok": "OK",
        "prereq.status.missing": "MISSING",
        "prereq.last_check": "Last check: {time}",
        "prereq.summary": "{missing} missing, {critical} critical",
        "pr.engine": "Bundled OmniMCP engine",
        "pr.deployment": "OmniMCP deployment folder",
        "pr.exe": "OmniMCP executable (omnimcp.exe)",
        "pr.uv": "uv (Python environment tool)",
        "pr.config": "mcp-servers.json file",
        "pr.apikey": "OPENAI_API_KEY key",
        "pr.data": "Writable data folder",
        "wizard.title": "OmniMCP-Studio setup wizard",
        "wizard.welcome.title": "Welcome",
        "wizard.welcome.body": (
            "This wizard prepares the local environment in a few steps: language, "
            "engine installation folder, MCP servers and API keys. "
            "Everything can be changed later from the Settings panel."
        ),
        "wizard.language": "Interface language",
        "wizard.next": "Next >",
        "wizard.back": "< Back",
        "wizard.finish": "Finish",
        "wizard.cancel": "Cancel",
        "wizard.env.title": "OmniMCP environment",
        "wizard.env.deployment": "Deployment folder",
        "wizard.env.browse": "Browse…",
        "wizard.env.state": "Status",
        "wizard.env.install": "Install / update environment",
        "wizard.env.running": "Installing the environment…",
        "wizard.env.done": "Environment ready: omnimcp.exe is available.",
        "wizard.env.fail": "Installation failed: check the output above.",
        "wizard.env.absent": "The folder does not exist yet: it will be created during install.",
        "wizard.env.ready": "Environment already in place.",
        "wizard.uv.missing": (
            "uv was not found. Install it from https://docs.astral.sh/uv/ and retry "
            "(scripts\\setup.ps1 can install it as well)."
        ),
        "wizard.servers.title": "MCP servers",
        "wizard.servers.file": "mcp-servers.json",
        "wizard.servers.missing": "File missing.",
        "wizard.servers.create": "Create minimal file",
        "wizard.servers.created": "File created with zero servers: add them from the MCP servers panel.",
        "wizard.servers.found": "{count} servers configured.",
        "wizard.servers.path": "Path",
        "wizard.config.title": "Essential configuration",
        "wizard.config.hint": (
            "Keys and models used by the OmniMCP engine: they are saved in the .env "
            "file of the deployment folder."
        ),
        "wizard.config.key": "API key (OPENAI_API_KEY)",
        "wizard.config.baseurl": "OpenAI-compatible endpoint (optional)",
        "wizard.config.descriptor": "Descriptor model",
        "wizard.config.embedding": "Embedding model",
        "wizard.config.index": "Index name",
        "wizard.config.qdrant": "Qdrant data folder",
        "wizard.config.key.placeholder": "paste provider key (or leave blank for local endpoint)",
        "wizard.summary.title": "Summary",
        "wizard.summary.deployment": "Deployment folder: {path}",
        "wizard.summary.engine": "Local environment: {state}",
        "wizard.summary.servers": "mcp-servers.json: {state}",
        "wizard.summary.env": "API keys: {state}",
        "wizard.summary.done": "Setup completed: you can start using OmniMCP-Studio.",
        "wizard.state.ready": "ready",
        "wizard.state.missing": "missing",
        "wizard.state.configured": "configured",
        "wizard.state.to_configure": "to configure",

        # ---- updates: dashboard, network, logs, simplified settings ----
        "dash.state.external": "Online (network / external)",
        "dash.source.live": "Live data",
        "dash.source.external": "Network data",
        "dash.source.disk": "Saved history",
        "dash.source.none": "Waiting for data",
        "dash.tools.indexed": "Indexed tools",
        "dash.latency.avg": "Avg latency",
        "dash.tile.indexed_hint": "{ignored} ignored servers",
        "dash.tile.searches": "{count} semantic searches",
        "dash.tile.session": "{count} this session",
        "dash.tile.error_rate": "Error rate: {rate}%",
        "dash.tile.latency_hint": "average tool response time",
        "dash.chart.per_server": "Calls per MCP server",
        "dash.chart.per_server.empty": "No calls recorded yet: start the server and use an MCP client to populate this chart.",
        "dash.chart.tools_fallback": "Indexed tools per server",
        "dash.chart.hourly": "Last 24h activity",
        "dash.col.errors": "Errors",
        "dash.col.latency": "Latency",
        "dash.detail.last_tool": "Last tool",
        "dash.monitor.uptime": "Uptime",
        "dash.last_error": "Last error",
        "dash.no_recent_errors": "No recent errors.",
        "state.running": "Running",
        "state.starting": "Starting…",
        "state.failed": "Error",
        "state.ready": "Ready",
        "act.restart": "Restart",
        "guard.server.external": "An OmniMCP server is already responding on this host/port: you can monitor it here without starting a duplicate.",
        "net.copy_url": "Copy URL",
        "net.connect_btn": "Connect client…",
        "net.copied": "URL copied to clipboard: {url}",
        "net.testing": "Testing connection…",
        "net.already_running": "An OmniMCP server is already running at {url}.",
        "net.local_url": "Local URL",
        "net.lan_url": "LAN URL",
        "net.local_only": "This PC only",
        "net.auth.label": "API security",
        "net.auth.on": "Protected (token active)",
        "net.auth.open_warn": "Open on LAN (token recommended)",
        "net.auth.off_local": "Local without token",
        "net.guide.title": "Connect an MCP client",
        "net.guide.intro": "Copy one of these snippets into your AI client configuration (OpenCode, Claude Desktop, Cursor…) to reach all MCP servers through OmniMCP.",
        "net.guide.auth_warn": "Warning: the server is exposed on the local network without a security token. You can set one under Settings → Server.",
        "net.guide.close": "Close",
        "set.access_mode": "Network access",
        "set.access.local": "This PC only (127.0.0.1)",
        "set.access.lan": "Local network / LAN (0.0.0.0)",
        "set.access.custom": "Custom address",
        "set.auth.token": "API security token (optional)",
        "set.auth.placeholder": "leave empty for no token",
        "set.auth.show": "Show",
        "set.auth.hide": "Hide",
        "set.auth.generate": "Generate",
        "set.close_behavior": "When closing the window",
        "set.close.ask": "Ask every time",
        "set.close.tray": "Minimize to tray",
        "set.close.exit": "Quit completely",
        "set.conn.status": "Connection",
        "set.conn.unknown": "Not checked",
        "set.conn.online": "Online",
        "set.conn.offline": "Offline",
        "set.conn.auth_err": "Invalid token (401)",
        "set.conn.test": "Test connection",
        "log.cat.all": "All categories",
        "log.cat.server": "HTTP server",
        "log.cat.tool": "Tool calls",
        "log.cat.index": "Indexing",
        "log.cat.local": "Local models",
        "log.cat.system": "System",
        "log.counters": "Lines: {total} · Warnings: {warns} · Errors: {errors}",
        "cfg.help.mcp-servers.json": "List of MCP servers to connect. Set \"ignore\": true to temporarily disable a server.",
        "cfg.help..env": "Main OmniMCP engine settings (AI API key, endpoint, Qdrant, optional OMNIMCP_AUTH_TOKEN).",
        "cfg.help.mcp-servers.env": "Secret keys used by individual MCP servers via {env:KEY_NAME} placeholders.",
        "cfg.discard_confirm": "There are unsaved changes in {file}. Reload from disk and discard them?",
        "doctor.network_auth": "Network security token (OMNIMCP_AUTH_TOKEN)",
        "doctor.network_auth.ok": "Configured",
        "doctor.network_auth.warn": "Not set on 0.0.0.0 host (recommended for LAN)",
        "doctor.health": "HTTP /health endpoint",
        "doctor.health.online": "Online and reachable",
        "doctor.health.offline": "Not running",
        "set.about.title": "About and Updates",
        "set.about.credits": "by Marco Andreacchio (marcoand75) · derived from OmniMCP (© Ibrahima BA) · MIT License",
        "set.about.updates": "Updates…",
        "set.about.site": "Website",
        "set.about.repo": "GitHub",
        "cfg.unsaved.exit": "There are unsaved changes in: {files}.\nExit without saving?",
        "wizard.step": "Step {current} of {total}",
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

    def unsubscribe(self, callback: Callable[[], None]) -> None:
        if callback in self._listeners:
            self._listeners.remove(callback)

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


# ------------------------------------------------------------- formattazione
#: Schema numerico per lingua (separatore decimale / delle migliaia).
_NUMBER_FORMATS = {
    "it": (",", "."),
    "en": (".", ","),
}


def fmt_number(value: float, decimals: int = 0) -> str:
    """Numero formattato secondo la lingua attiva (separatori locali)."""
    decimal, thousands = _NUMBER_FORMATS.get(translator.language, (".", ","))
    return f"{value:,.{decimals}f}".replace(",", "\x00").replace(".", decimal).replace(
        "\x00", thousands
    )


def fmt_time(moment: datetime) -> str:
    """Orario locale (24h in italiano, 12h in inglese)."""
    if translator.language == "en":
        return moment.strftime("%I:%M:%S %p").lstrip("0")
    return moment.strftime("%H:%M:%S")


def fmt_datetime(moment: datetime) -> str:
    """Data e ora locali."""
    if translator.language == "en":
        return moment.strftime("%m/%d/%Y, %I:%M %p").lstrip("0")
    return moment.strftime("%d/%m/%Y, %H:%M")


def fmt_duration(seconds: float) -> str:
    """Durata compatta e localizzata (`1m 05s`, `45s`)."""
    total = int(seconds)
    minutes, secs = divmod(max(total, 0), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return tr("duration.hours").format(hours=hours, minutes=minutes)
    if minutes:
        return tr("duration.minutes").format(minutes=minutes, seconds=secs)
    return tr("duration.seconds").format(seconds=secs)