# Configuration

> Paths referring to the deployment: `E:\OMNIMCP-Studio\omnimcp`

The ready-to-use template is `.env.example` in the repository root: copy it into
the deployment as `.env` (or let the first-run setup wizard write it — see
[UI.md](UI.md) §8).

## 1. Files involved

| File | Role |
|---|---|
| `mcp-servers.json` | list of MCP servers (command/args/env or url/headers) |
| `.env` | engine settings: keys, models, Qdrant, ports, logging |
| `mcp-servers.env` | **API keys of the individual MCP servers** (dedicated, referenced with `{env:VAR}`) |
| `qdrant_data/` | vector index (exclusive lock: one process at a time) |
| `tool_offloaded_data/` | output of oversized tools (chunked text, images, audio) |

## 2. `mcp-servers.json`

```json
{
  "mcpServers": {
    "nome-server": {
      "command": "npx",                       // stdio: executable
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "e:\\"],
      "env": { "CHIAVE": "{env:CHIAVE}" },    // {env:VAR} resolved from mcp-servers.env
      "timeout": 30.0,                        // seconds
      "hints": ["file", "lettura"],           // search hints
      "blocked_tools": ["tool_proibito"],     // non-executable tools
      "ignore": false,                        // true = excluded from index and search
      "overwrite": false                      // true = always re-index
    },
    "server-remoto": {
      "url": "https://mcp.example.com/mcp",
      "headers": { "Authorization": "Bearer ..." },
      "timeout": 60.0,
      "ignore": false
    }
  }
}
```

Notes:
- For local servers in `..\mcp\` paths are absolute and already aligned to the new location.
- Secrets **must not** be written in plain text here: use `{env:VAR}` + `mcp-servers.env`.

## 3. `.env` — all variables

### Required
| Variable | Description |
|---|---|
| `CONFIG_PATH` | path of `mcp-servers.json` |
| `TOOL_OFFLOADED_DATA_PATH` | output folder for tools |

### Qdrant (one mode only)
| Variable | Description |
|---|---|
| `QDRANT_DATA_PATH` | local path (e.g. `E:/OMNIMCP-Studio/omnimcp/qdrant_data`) or `:memory:` |
| `QDRANT_URL` | remote server / Qdrant Cloud (`http://host:6333`) |
| `QDRANT_API_KEY` | only with `QDRANT_URL` |

### LLM providers (all optional: local endpoints without a key work)
| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | generic key (optional) |
| `OPENAI_BASE_URL` | generic OpenAI-compatible endpoint |
| `EMBEDDING_API_KEY` / `EMBEDDING_BASE_URL` | override for the embedding service |
| `DESCRIPTOR_API_KEY` / `DESCRIPTOR_BASE_URL` | override for descriptions |
| `VISION_API_KEY` / `VISION_BASE_URL` | override for vision |

Without a key the placeholder `not-needed` is used (accepted by LM Studio, Ollama, vLLM…).

### Models
| Variable | Default |
|---|---|
| `EMBEDDING_MODEL_NAME` | `text-embedding-3-small` |
| `DESCRIPTOR_MODEL_NAME` | `gpt-4.1-mini` |
| `VISION_MODEL_NAME` | `gpt-4.1-mini` |
| `DIMENSIONS` | `1024` |

### Endpoint compatibility
| Variable | Default | Effect |
|---|---|---|
| `DESCRIPTOR_STRUCTURED_OUTPUT` | `true` | `false` → JSON fallback (servers without json_schema) |
| `EMBEDDING_SEND_DIMENSIONS` | `true` | `false` for models that reject `dimensions` |
| `EMBEDDING_QUERY_INPUT_TYPE` | empty | e.g. `query` (NVIDIA nemotron) |
| `EMBEDDING_DOCUMENT_INPUT_TYPE` | empty | e.g. `passage` (NVIDIA nemotron) |
| `DESCRIBE_IMAGES` | `true` | image description with the vision model |

### Index and search
| Variable | Default |
|---|---|
| `INDEX_NAME` | `omnimcp_idx` |
| `MCP_SERVER_EMBEDDING_WEIGHTS` | `0.1` (weight of the server vector over tools) |
| `MCP_SERVER_INDEX_RATE_LIMIT` | `3` (servers in parallel) |
| `MCP_SERVER_TOOL_INDEX_RATE_LIMIT` | `32` (descriptions in parallel) |
| `MCP_SERVER_MAX_LOOP_ERRORS` | `10` (consecutive errors before closing a server) |
| `MCP_SERVER_POLLING_INTERVAL_MS` | `5000` |
| `MAX_RESULT_TOKENS` | `5000` (offload threshold) |

### Server / queues
| Variable | Default |
|---|---|
| `TRANSPORT` | `http` |
| `HOST` / `PORT` | `127.0.0.1` / `18000` in Studio (`0.0.0.0` for LAN access) |
| `OMNIMCP_AUTH_TOKEN` | empty (when set, protects `/mcp` and `/stats` with `Bearer` / `X-API-Key`) |
| `USAGE_STATS_PATH` | empty (default: `usage_stats.json` next to the offload folder) |
| `INDEX_CACHE_PATH` | empty (default: `index_cache.json` next to Qdrant/offload) |
| `SKIP_INDEX_ON_SERVE` | `false` (`true` or `--skip-index` starts immediately on existing index) |
| `INDEX_RETRY_COOLDOWN_SECONDS` | `3600` (cooldown before retrying a failing server during `serve`) |
| `LLM_REQUEST_TIMEOUT_SECONDS` | `30` (HTTP timeout for descriptor LLM calls) |
| `LLM_MAX_RETRIES` | `1` (SDK retries for LLM calls) |
| `MCP_TOOL_AUTOSTART` | `true` (execute_tool starts the server if stopped) |
| `MCP_ENV_FILE` | path of the dedicated keys file |
| `OMNIMCP_ENV_FILE` | path of the `.env` (set by the Studio) |
| `BACKGROUND_MCP_TOOL_QUEUE_*` | queues for background tasks |


## 6. Local models (no external services)

From **Settings → Model provider** you choose between a remote provider (OpenAI or a
compatible endpoint) and **local models**: Studio installs a prebuilt inference engine
and the models, then writes the local endpoints into `.env`.

| Profile | Models | Download | RAM | VRAM | When |
|---|---|---|---|---|---|
| 1 Light (CPU) | LFM2.5-Embedding-350M Q8 + LFM3-1.7B Q4 | ~1.4 GB | ~2 GB | none | any PC, CPU only |
| 2 Medium (CPU/GPU) | same, Q6 descriptor | ~1.8 GB | ~3 GB | 2 GB | fast CPU or GPU |
| 3 Heavy (GPU) | same embedding + Qwen2.5-7B Q4 | ~5 GB | ~6-8 GB | 8 GB | NVIDIA GPU |

- **Engine**: prebuilt `llama.cpp` (automatic download, no system install), `ollama`
  or `vLLM` (the latter GPU only).
- **Device**: `cpu` (no VRAM) or `gpu` (layer offload).
- Buttons: **Install models** (downloads binary + GGUF), **Apply to project** (writes
  the endpoints into the deployment `.env`), **Start/Stop local server** (two
  OpenAI-compatible servers: embedding `:8081`, chat `:8082`).
- After indexing with a local model the descriptions stay in the index: later searches
  no longer need the descriptor.
- Downloaded files live in `%LOCALAPPDATA%\OmniMCP-Studio\local-llm` and are reused
  across projects.
## 4. Provider examples

```dotenv
# official OpenAI
OPENAI_API_KEY=sk-...

# local OpenAI-compatible endpoint (LM Studio / Ollama / vLLM)
OPENAI_BASE_URL=http://localhost:1234/v1
EMBEDDING_MODEL_NAME=nomic-embed-text
DIMENSIONS=768
DESCRIPTOR_MODEL_NAME=qwen2.5-7b-instruct
DESCRIPTOR_STRUCTURED_OUTPUT=false

# NVIDIA build (asymmetric endpoint)
OPENAI_BASE_URL=https://integrate.api.nvidia.com/v1
EMBEDDING_MODEL_NAME=nvidia/nemotron-3.5-embed-1b
DESCRIPTOR_MODEL_NAME=nvidia/nemotron-3.5-bolt-e4b
VISION_MODEL_NAME=nvidia/nemotron-3.5-super-vl-120b-a12b
DIMENSIONS=2048
EMBEDDING_SEND_DIMENSIONS=false
EMBEDDING_QUERY_INPUT_TYPE=query
EMBEDDING_DOCUMENT_INPUT_TYPE=passage
DESCRIPTOR_STRUCTURED_OUTPUT=false
```

## 5. UI-only settings

In **Settings** (saved in `%LOCALAPPDATA%\OmniMCP-Studio\state.json`): language, theme,
deployment folder, transport/host/port, automatic refresh interval,
minimize to tray, log font size.