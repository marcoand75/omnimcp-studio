# Architettura di OmniMCP-Studio

## 1. Componenti

```
┌───────────────────────────── OmniMCP-Studio (PySide6) ─────────────────────────────┐
│ MainWindow (app.py)                                                                │
│  ├─ DashboardView      stato, KPI, grafici, attività, azioni rapide                │
│  ├─ ServersView        tabella server da mcp-servers.json (ignore, indicizza)      │
│  ├─ ConfigEditorView   editor mcp-servers.json / .env / mcp-servers.env           │
│  ├─ OperationsView     ambiente, indice, server, strumenti                        │
│  ├─ LogsView           console live (si iscrive a LogBus)                          │
│  ├─ SettingsView       lingua, tema, provider/modelli locali, percorsi, server     │
│  └─ shell.py           TopBar 48px, ToastHost (notifiche in basso a destra)        │
│                                                                                    │
│ Aspetto & i18n:                                                                    │
│  theme.py              token semantici dark/light, QSS, font monospace tabulare    │
│  i18n.py               dizionari it/en, fmt_number/fmt_time/fmt_duration           │
│  icon.py               icona procedurale con pallino di stato dinamico (tray)      │
│  monitor.py            polling HTTP /health + /stats e lettura offline usage_stats │
│  updater.py            controllo aggiornamenti su GitHub Releases (solo stdlib)    │
│  local_models.py       catalogo/download/esecuzione modelli locali (llama.cpp...)  │
│                                                                                    │
│ Primo avvio (app.main):                                                            │
│  check_prerequisites() → PrereqPage (controllo/errore) → SetupWizard (guidata)     │
│  firstrun.py            controlli, find_uv, primo avvio, report (--check)          │
│  ui/first_run.py        pagina prerequisiti + wizard (lingua, ambiente, server,    │
│                         chiavi; copia il motore da vendor/, uv sync, scrittura     │
│                         .env e mcp-servers.json)                                   │
│                                                                                    │
│ Runner (runner.py)  ── QProcess ──>  omnimcp.exe index / serve / uv sync           │
│ LogBus (bus.py)     ── Signal  ──>  Log, Dashboard, tabella attività               │
│ stats.py            ── legge  ──>  mcp-servers.json + Qdrant (locale)              │
└────────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────── Deployment (omnimcp\) ─────────────────────────────────┐
│ omnimcp.exe                      CLI index / serve                                 │
│ MCPEngine (mcp_engine.py)        indice, server in background (ZMQ), task          │
│  ├─ IndexService                 Qdrant (file/memory/remote)                      │
│  ├─ IndexCache                   cache SHA-256 tool/server + cooldown fallimenti  │
│  ├─ UsageTracker                 statistiche persistenti (usage_stats.json)       │
│  ├─ EmbeddingService             OpenAI-compatibile + input_type/dimensions        │
│  ├─ DescriptorService            structured output + fallback JSON                 │
│  └─ ContentManager               offload output, vision                            │
│ MCPServer (mcp_server.py)        `semantic_router`, GET /health, GET /stats        │
└────────────────────────────────────────────────────────────────────────────────────┘
```

## 2. Flusso di un'operazione

1. L'utente preme un'azione (o l'azione rapida in Dashboard).
2. `Runner._start()` crea un `QProcess` con:
   - eseguibile = `<deployment>\.venv\Scripts\omnimcp.exe`
   - working directory = `<deployment>`
   - ambiente = `PATH` di sistema + valori di `.env` e `mcp-servers.env`
     (più `OMNIMCP_ENV_FILE` / `MCP_ENV_FILE` assoluti).
3. Ogni riga di output:
   - `Runner._emit()` → `LogBus.line` → Log + contatori errori;
   - `Runner._parse()` riconosce gli eventi e aggiorna fase/avanzamento.
4. Fine processo → segnale `finished` → aggiornamento stato e statistiche.

### Eventi riconosciuti nel log

| Pattern | Effetto |
|---|---|
| `Starting indexing of N MCP servers` | avanzamento determinato 0…N |
| `[server] Done (X tools)` / `Skipping (...)` | incremento avanzamento |
| `Indexing complete: ...` / `Indexing completed.` | fase completata + refresh dati |
| `MCP Server starting with N indexed servers`, `Uvicorn running on`, `transport 'stdio'` | segnale **ready**: servizio operativo |
| `ERROR` / `Traceback` | incremento contatore errori |

## 3. Stati del servizio

Lo Studio distingue tre condizioni (sono la base della barra di stato):

| Condizione | Significato | Barra |
|---|---|---|
| `stopped` | nessun processo OmniMCP avviato | nascosta |
| `working` | operazione in corso (indicizzazione, ambiente, diagnosi) | indeterminata, visibile |
| `running` | server OmniMCP attivo e operativo (processo long-running) | nascosta |

Proprietà chiave in `Runner`:

- `running` → processo vivo.
- `busy` → vera operazione in corso (**esclude** il server avviato: usato dall'auto-refresh).
- `server_ready` → il log ha confermato che il server è in ascolto.

## 4. Persistenza

Stato dell'interfaccia in `%LOCALAPPDATA%\OmniMCP-Studio\state.json`:
percorsi, lingua, tema, trasporto/host/porta, intervallo di refresh, riduci-a-icona,
tab attiva, dimensione carattere del log, `close_behavior` (`ask`/`tray`/`exit`),
`setup_completed` (configurazione guidata completata: se assente/falso l'app mostra
la pagina di controllo e/o il wizard). Un server locale `QLocalServer` garantisce
l'istanza singola e risveglia la finestra nascosta nella tray. Il token opzionale
`OMNIMCP_AUTH_TOKEN` resta sempre in `.env`, mai in `state.json`.

## 5. Dipendenza da OmniMCP Engine

OmniMCP-Studio funge da interfaccia desktop e gestore per
**[OmniMCP Engine](https://github.com/marcoand75/omnimcp-engine)**
([documentazione Engine](https://marcoand75.github.io/omnimcp-engine/), fork Windows/HTTP
dell'originale `milkymap/omnimcp`). Nel repository `vendor/omnimcp` è incluso come
**dipendenza di percorso**:

```toml
[tool.uv.sources]
omnimcp = { path = "vendor/omnimcp" }

# versioni allineate al lock del progetto originale (evita API cambiate)
[tool.uv]
override-dependencies = ["mcp==1.22.0", "fastmcp==2.13.1"]
```

I pin sono necessari: `mcp>=2` rimuove `mcp.client.streamable_http.streamablehttp_client`
e `fastmcp 4.x` richiede `mcp>=2`.

## 6. Concorrenza e connessioni multiple

Il server OmniMCP è progettato per più client simultanei:

- un solo processo server (uvicorn + FastMCP) con **sessioni multiple**: ogni
  client MCP ha la propria sessione sull'endpoint `http://host:port/mcp`;
- `IndexService` usa il client Qdrant **asincrono**: le ricerche non bloccano
  l'event loop e più chiamate `semantic_router` procedono in parallelo;
- ogni server MCP gestito gira in un task asyncio dedicato con un socket ZMQ
  `ROUTER` in-process; `handle_tool_call` apre un `DEALER` **per chiamata**, così
  più chiamate sullo stesso server non si interferiscono;
- i task lunghi in background usano una coda con priorità e subscriber dedicati.

Verifica: `scripts/check-multi-connection.py` (client sequenziali, contemporanei
e sessioni sovrapposte contro un server avviato).