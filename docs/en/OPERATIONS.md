# Operations

## 1. Indexing

Creates (or updates) the vector index of the active servers.

```
search semantico  ──►  Tool/server trovati per similarità
```

For each server that is **not ignored** and not already indexed:
1. tool discovery (`retrieve_mcp_server_tool`);
2. description of each tool (`DescriptorService`) → title, summary, utterances;
3. server description (capabilities/limitations);
4. embedding of the texts (`EmbeddingService`);
5. writing to Qdrant (`add_tool`, `add_server`).

Behaviors:
- server with `ignore: true` → `[nome] Skipping (ignored)`;
- server already indexed → `Skipping (already indexed)` (unless `overwrite: true`);
- if **all** new attempts fail but indexed servers exist, startup
  continues with the existing index (warning log); with an empty index the error blocks it.

Full rebuild: **Operazioni → Ricostruisci indice** (stops the process,
deletes `qdrant_data`, re-indexes).

## 2. Service startup

```bat
scripts\start-http.bat                       :: HTTP su 0.0.0.0:18000
omnimcp.exe serve --config-path mcp-servers.json --transport http --skip-index
omnimcp.exe serve --config-path mcp-servers.json --transport stdio
```

> **Fast startup (`--skip-index`)**: when Qdrant is already populated, Studio
> launches the server with `--skip-index` (or `SKIP_INDEX_ON_SERVE=true`). The
> persistent `index_cache.json` also skips LLM description calls for unchanged
> tools during `omnimcp index`.
>
> **Windows Firewall (LAN only)**: when switching to **LAN** mode (`0.0.0.0`),
> allow inbound TCP `18000` on the *Private* Windows Defender Firewall profile
> and set `OMNIMCP_AUTH_TOKEN` in Settings.

On startup the server:
1. opens the index (exclusive lock on `qdrant_data`);
2. indexes the missing servers if necessary;
3. starts the tool subscribers in background;
4. exposes the `semantic_router` tool.

From the Studio the start can be **automatic or manual**:
*Settings → Service start → Automatic/Manual*. With "Automatic" the OmniMCP
server starts when the app opens (using the transport, host and port shown in
Settings → Server); with "Manual" you start it from the Dashboard, from
Operations, or with the scripts above.

The HTTP endpoint is `http://host:port/mcp` (a GET without the MCP headers replies `406`, which is normal).
It also exposes:
- `GET /health` — lightweight server liveness probe (always public);
- `GET /stats` — persistent per-MCP server and tool statistics (protected by `OMNIMCP_AUTH_TOKEN` when configured).

## 3. The `semantic_router` tool

A single tool with `operation`:

| operation | parameters | purpose |
|---|---|---|
| `search_tools` | `query`, `limit`, `scope`, `target_servers`, `enhanced` | semantic search (`enhanced=false` by default) |
| `get_server_info` | `server_name` | capabilities, limits, status, blocked tools |
| `list_server_tools` | `server_name`, `limit`, `offset` | list of the server's tools |
| `get_tool_details` | `server_name`, `tool_name` | full schema + required arguments |
| `manage_server` | `server_name`, `action` | `start` / `shutdown` |
| `list_running_servers` | — | active servers and their status |
| `execute_tool` | `server_name`, `tool_name`, `arguments`, `timeout`, `in_background`, `priority` | executes (with autostart) |
| `poll_task_result` | `task_id` | result of the background task |
| `get_content` | `ref_id`, `chunk_index` | retrieves "offloaded" output |

Statuses reported in the responses: `stopped`, `starting`, `running`, `failed`, plus
`blocked_tools` and ignored servers. Errors indicate the exact cause
(ignored server, blocked tool, server not started, arguments not JSON, timeout…).

## 4. Offloading of outputs

When an output exceeds `MAX_RESULT_TOKENS` (or is an image/audio), the result
contains:

```
[CONTENT OFFLOADED]
reason: text exceeded 5000 tokens
ref_id: <uuid>
total_chunks: 3
total_tokens: 12000
chunk_size_tokens: 5000
Come recuperare il contenuto:
  get_content(ref_id="...")                 # contenuto completo
  get_content(ref_id="...", chunk_index=0)  # parte 1/3
  ...
```

The files end up in `omnimcp\tool_offloaded_data\`.

## 5. Background tasks

`execute_tool(..., in_background=true)` queues the tool and returns a `task_id`;
`poll_task_result(task_id)` returns the result when it is available.
The subscribers (8 by default) consume the queue by priority.

## 6. Integration with opencode

Entry currently in use (global opencode config, **remote** transport):

```json
"omnimcp": {
  "type": "remote",
  "url": "http://127.0.0.1:18000/mcp",
  "enabled": true
}
```

With this configuration **the HTTP server must be running** before using
opencode (`scripts\start-http.bat` or *Operazioni → Avvia server* in the Studio).
Alternative: use the local `stdio` transport pointing directly to the executable
`under omnimcp\.venv\Scripts\omnimcp.exe` with `--transport stdio`.

## 7. Qdrant lock

`qdrant_data` is accessible to **a single process**:
- if you start the server (HTTP or stdio), the Studio statistics show a warning;
- stop the process to read or rebuild the index.

## 8. Multiple incoming connections

The HTTP server handles **multiple concurrent clients**: several MCP sessions
(opencode, Claude Desktop, several clients on the same endpoint) share the same
server process. The concurrency model of the engine is:

- **HTTP transport**: a single uvicorn/FastMCP process with multiple sessions;
- **search and index**: `IndexService` uses the async Qdrant client (`await`),
  so queries never block the loop and several calls proceed in parallel;
- **tool execution**: every MCP server runs in a dedicated task with an
  in-process ZMQ `ROUTER` socket; `handle_tool_call` opens a `DEALER` socket per
  call, so several calls on the same server never interfere;
- **background tasks**: priority queue with dedicated subscribers.

Automated verification (server already running on port 18000):

```powershell
.\.venv\Scripts\python.exe scripts\check-multi-connection.py
# or: ... --url http://127.0.0.1:18000/mcp
```

The script opens sequential, concurrent and overlapping clients and checks that
all of them get an answer (the operation used is `list_running_servers`: no
index or LLM provider access).