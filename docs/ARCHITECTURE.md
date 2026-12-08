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
│  └─ SettingsView       lingua, tema, percorsi, server, comportamento               │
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
│  ├─ EmbeddingService             OpenAI-compatibile + input_type/dimensions        │
│  ├─ DescriptorService            structured output + fallback JSON                 │
│  └─ ContentManager               offload output, vision                            │
│ MCPServer (mcp_server.py)        unico tool `semantic_router`                      │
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
tab attiva, dimensione carattere del log.

## 5. Dipendenza dal progetto originale

`vendor/omnimcp` è incluso nel repo come **dipendenza di percorso**:

```toml
[tool.uv.sources]
omnimcp = { path = "vendor/omnimcp" }

# versioni allineate al lock del progetto originale (evita API cambiate)
[tool.uv]
override-dependencies = ["mcp==1.22.0", "fastmcp==2.13.1"]
```

I pin sono necessari: `mcp>=2` rimuove `mcp.client.streamable_http.streamablehttp_client`
e `fastmcp 4.x` richiede `mcp>=2`.