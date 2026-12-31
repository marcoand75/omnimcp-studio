# OmniMCP-Studio Architecture

## 1. Components

```
┌───────────────────────────── OmniMCP-Studio (PySide6) ─────────────────────────────┐
│ MainWindow (app.py)                                                                │
│  ├─ DashboardView      status, KPIs, charts, activity, quick actions               │
│  ├─ ServersView        MCP server table from mcp-servers.json (ignore, index)      │
│  ├─ ConfigEditorView   editor for mcp-servers.json / .env / mcp-servers.env       │
│  ├─ OperationsView     environment, index, servers, tools                         │
│  ├─ LogsView           live console (subscribes to LogBus)                         │
│  ├─ SettingsView       language, theme, provider/local models, paths, server       │
│  └─ shell.py           48px TopBar, ToastHost (bottom-right notifications)         │
│                                                                                    │
│ Theme & i18n:                                                                      │
│  theme.py              dark/light semantic tokens, QSS, tabular monospace font     │
│  i18n.py               it/en dictionaries, fmt_number/fmt_time/fmt_duration        │
│  icon.py               procedural icon with dynamic corner status dot (tray)       │
│  monitor.py            HTTP /health + /stats poller and offline usage_stats reader │
│  updater.py            stdlib GitHub Releases update checker                       │
│  local_models.py       local model catalog/download/serve (llama.cpp, ollama...)   │
│                                                                                    │
│ Runner (runner.py)  ── QProcess ──>  omnimcp.exe index / serve / uv sync           │
│ LogBus (bus.py)     ── Signal  ──>  Log, Dashboard, activity table                 │
│ stats.py            ── reads  ──>  mcp-servers.json + Qdrant (local)               │
│                                                                                    │
│ First run (app.main):                                                              │
│  check_prerequisites() → PrereqPage (check/error) → SetupWizard (guided)           │
│  firstrun.py            checks, find_uv, first-run detection, report (--check)    │
│  ui/first_run.py        prerequisite page + wizard (language, environment,        │
│                         servers, keys; copies the engine from vendor/, uv sync,   │
│                         writes .env and mcp-servers.json)                         │
└────────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────── Deployment (omnimcp\) ─────────────────────────────────┐
│ omnimcp.exe                      CLI index / serve                                 │
│ MCPEngine (mcp_engine.py)        index, background server (ZMQ), task              │
│  ├─ IndexService                 Qdrant (file/memory/remote)                      │
│  ├─ IndexCache                   SHA-256 tool/server cache + failure cooldown     │
│  ├─ UsageTracker                 persistent stats (usage_stats.json)              │
│  ├─ EmbeddingService             OpenAI-compatible + input_type/dimensions         │
│  ├─ DescriptorService            structured output + fallback JSON                 │
│  └─ ContentManager               offload output, vision                            │
│ MCPServer (mcp_server.py)        `semantic_router`, GET /health, GET /stats        │
└────────────────────────────────────────────────────────────────────────────────────┘
```

## 2. Operation flow

1. The user presses an action (or the quick action in Dashboard).
2. `Runner._start()` creates a `QProcess` with:
   - executable = `<deployment>\.venv\Scripts\omnimcp.exe`
   - working directory = `<deployment>`
   - environment = system `PATH` + values from `.env` and `mcp-servers.env`
     (plus absolute `OMNIMCP_ENV_FILE` / `MCP_ENV_FILE`).
3. Each line of output:
   - `Runner._emit()` → `LogBus.line` → Log + error counters;
   - `Runner._parse()` recognizes events and updates phase/progress.
4. Process end → `finished` signal → status and statistics update.

### Events recognized in the log

| Pattern | Effect |
|---|---|
| `Starting indexing of N MCP servers` | determinate progress 0…N |
| `[server] Done (X tools)` / `Skipping (...)` | progress increment |
| `Indexing complete: ...` / `Indexing completed.` | phase completed + data refresh |
| `MCP Server starting with N indexed servers`, `Uvicorn running on`, `transport 'stdio'` | **ready** signal: service operational |
| `ERROR` / `Traceback` | error counter increment |

## 3. Service states

The Studio distinguishes three conditions (they are the basis of the status bar):

| Condition | Meaning | Bar |
|---|---|---|
| `stopped` | no OmniMCP process started | hidden |
| `working` | operation in progress (indexing, environment, diagnostics) | indeterminate, visible |
| `running` | active and operational OmniMCP server (long-running process) | hidden |

Key properties in `Runner`:

- `running` → live process.
- `busy` → real operation in progress (**excludes** the started server: used by the auto-refresh).
- `server_ready` → the log has confirmed that the server is listening.

## 4. Persistence

UI state in `%LOCALAPPDATA%\OmniMCP-Studio\state.json`:
paths, language, theme, transport/host/port, refresh interval, minimize to tray,
active tab, log font size, `close_behavior` (`ask`/`tray`/`exit`),
`setup_completed` (setup wizard completed: when absent/false the app shows the
check page and/or the wizard). A `QLocalServer` guard enforces a single instance
and wakes the tray-hidden window on secondary launches. The optional
`OMNIMCP_AUTH_TOKEN` lives strictly in `.env`, never in `state.json`.

## 5. Dependency on OmniMCP Engine

OmniMCP-Studio acts as the desktop UI and manager for
**[OmniMCP Engine](https://github.com/marcoand75/omnimcp-engine)**
([Engine documentation](https://marcoand75.github.io/omnimcp-engine/), Windows/HTTP
fork of upstream `milkymap/omnimcp`). In the repository, `vendor/omnimcp` is included as a **path dependency**:

```toml
[tool.uv.sources]
omnimcp = { path = "vendor/omnimcp" }

# versions aligned to the original project's lock (avoids changed APIs)
[tool.uv]
override-dependencies = ["mcp==1.22.0", "fastmcp==2.13.1"]
```

The pins are necessary: `mcp>=2` removes `mcp.client.streamable_http.streamablehttp_client`
and `fastmcp 4.x` requires `mcp>=2`.

## 6. Concurrency and multiple connections

The OmniMCP server is designed for multiple concurrent clients:

- a single server process (uvicorn + FastMCP) with **multiple sessions**: every
  MCP client owns its session on the `http://host:port/mcp` endpoint;
- `IndexService` uses the **async** Qdrant client: searches never block the
  event loop and several `semantic_router` calls proceed in parallel;
- every managed MCP server runs in a dedicated asyncio task with an in-process
  ZMQ `ROUTER` socket; `handle_tool_call` opens a `DEALER` socket **per call**,
  so several calls on the same server never interfere;
- long background tasks use a priority queue with dedicated subscribers.

Verification: `scripts/check-multi-connection.py` (sequential, concurrent and
overlapping clients against a running server).