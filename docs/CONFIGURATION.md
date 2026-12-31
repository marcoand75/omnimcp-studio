# Configurazione

> Percorsi riferiti alla deployment: `E:\OMNIMCP-Studio\omnimcp`

Il modello pronto all'uso è `.env.example` nella radice del repository: copialo
nella deployment come `.env` (oppure lascia che lo scriva la configurazione
guidata al primo avvio — vedi [UI.md](UI.md) §8).

## 1. File coinvolti

| File | Ruolo |
|---|---|
| `mcp-servers.json` | elenco dei server MCP (comando/argomenti/env oppure url/header) |
| `.env` | impostazioni del motore: chiavi, modelli, Qdrant, porte, log |
| `mcp-servers.env` | **API key dei singoli MCP** (dedicato, referenziato con `{env:VAR}`) |
| `qdrant_data/` | indice vettoriale (lock esclusivo: un solo processo alla volta) |
| `tool_offloaded_data/` | output dei tool troppo grandi (testo chunkato, immagini, audio) |

## 2. `mcp-servers.json`

```json
{
  "mcpServers": {
    "nome-server": {
      "command": "npx",                       // stdio: eseguibile
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "e:\\"],
      "env": { "CHIAVE": "{env:CHIAVE}" },    // {env:VAR} risolto da mcp-servers.env
      "timeout": 30.0,                        // secondi
      "hints": ["file", "lettura"],           // suggerimenti per la ricerca
      "blocked_tools": ["tool_proibito"],     // tool non eseguibili
      "ignore": false,                        // true = escluso da indice e ricerca
      "overwrite": false                      // true = re-indicizza sempre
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

Note:
- Per server locali in `..\mcp\` i percorsi sono assoluti e già allineati alla nuova sede.
- I segreti **non** vanno scritti in chiaro qui: usare `{env:VAR}` + `mcp-servers.env`.

## 3. `.env` — tutte le variabili

### Obbligatorie
| Variabile | Descrizione |
|---|---|
| `CONFIG_PATH` | percorso di `mcp-servers.json` |
| `TOOL_OFFLOADED_DATA_PATH` | cartella output dei tool |

### Qdrant (una modalità sola)
| Variabile | Descrizione |
|---|---|
| `QDRANT_DATA_PATH` | percorso locale (es. `E:/OMNIMCP-Studio/omnimcp/qdrant_data`) oppure `:memory:` |
| `QDRANT_URL` | server remoto / Qdrant Cloud (`http://host:6333`) |
| `QDRANT_API_KEY` | solo con `QDRANT_URL` |

### Provider LLM (tutte opzionali: endpoint locali senza chiave funzionano)
| Variabile | Descrizione |
|---|---|
| `OPENAI_API_KEY` | chiave generica (opzionale) |
| `OPENAI_BASE_URL` | endpoint OpenAI-compatibile generico |
| `EMBEDDING_API_KEY` / `EMBEDDING_BASE_URL` | override per il servizio embedding |
| `DESCRIPTOR_API_KEY` / `DESCRIPTOR_BASE_URL` | override per descrizioni |
| `VISION_API_KEY` / `VISION_BASE_URL` | override per vision |

Senza chiave viene usato il placeholder `not-needed` (accettato da LM Studio, Ollama, vLLM…).

### Modelli
| Variabile | Default |
|---|---|
| `EMBEDDING_MODEL_NAME` | `text-embedding-3-small` |
| `DESCRIPTOR_MODEL_NAME` | `gpt-4.1-mini` |
| `VISION_MODEL_NAME` | `gpt-4.1-mini` |
| `DIMENSIONS` | `1024` |

### Compatibilità endpoint
| Variabile | Default | Effetto |
|---|---|---|
| `DESCRIPTOR_STRUCTURED_OUTPUT` | `true` | `false` → fallback JSON (server senza json_schema) |
| `EMBEDDING_SEND_DIMENSIONS` | `true` | `false` per modelli che rifiutano `dimensions` |
| `EMBEDDING_QUERY_INPUT_TYPE` | vuoto | es. `query` (NVIDIA nemotron) |
| `EMBEDDING_DOCUMENT_INPUT_TYPE` | vuoto | es. `passage` (NVIDIA nemotron) |
| `DESCRIBE_IMAGES` | `true` | descrizione immagini con il modello vision |

### Indice e ricerca
| Variabile | Default |
|---|---|
| `INDEX_NAME` | `omnimcp_idx` |
| `MCP_SERVER_EMBEDDING_WEIGHTS` | `0.1` (peso del vettore server sui tool) |
| `MCP_SERVER_INDEX_RATE_LIMIT` | `3` (server in parallelo) |
| `MCP_SERVER_TOOL_INDEX_RATE_LIMIT` | `32` (descrizioni in parallelo) |
| `MCP_SERVER_MAX_LOOP_ERRORS` | `10` (errori consecutivi prima di chiudere un server) |
| `MCP_SERVER_POLLING_INTERVAL_MS` | `5000` |
| `MAX_RESULT_TOKENS` | `5000` (soglia di offload) |

### Server / code
| Variabile | Default |
|---|---|
| `TRANSPORT` | `http` |
| `HOST` / `PORT` | `127.0.0.1` / `18000` nello Studio (`0.0.0.0` per accesso LAN) |
| `OMNIMCP_AUTH_TOKEN` | vuoto (se impostato, richiede `Bearer` / `X-API-Key` su `/mcp` e `/stats`) |
| `USAGE_STATS_PATH` | vuoto (default: `usage_stats.json` accanto alla cartella di offload) |
| `INDEX_CACHE_PATH` | vuoto (default: `index_cache.json` accanto a Qdrant/offload) |
| `SKIP_INDEX_ON_SERVE` | `false` (`true` o `--skip-index` avvia subito sull'indice esistente) |
| `INDEX_RETRY_COOLDOWN_SECONDS` | `3600` (pausa prima di riprovare un server fallito in `serve`) |
| `LLM_REQUEST_TIMEOUT_SECONDS` | `30` (timeout HTTP per chiamate al modello descrittore) |
| `LLM_MAX_RETRIES` | `1` (retry SDK per chiamate LLM) |
| `MCP_TOOL_AUTOSTART` | `true` (execute_tool avvia il server se fermo) |
| `MCP_ENV_FILE` | percorso del file chiavi dedicato |
| `OMNIMCP_ENV_FILE` | percorso del `.env` (impostato dallo Studio) |
| `BACKGROUND_MCP_TOOL_QUEUE_*` | code per i task in background |

## 4. Esempi di provider

```dotenv
# OpenAI ufficiale
OPENAI_API_KEY=sk-...

# endpoint OpenAI-compatibile locale (LM Studio / Ollama / vLLM)
OPENAI_BASE_URL=http://localhost:1234/v1
EMBEDDING_MODEL_NAME=nomic-embed-text
DIMENSIONS=768
DESCRIPTOR_MODEL_NAME=qwen2.5-7b-instruct
DESCRIPTOR_STRUCTURED_OUTPUT=false

# NVIDIA build (endpoint asimmetrico)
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

## 5. Impostazioni della sola interfaccia

In **Impostazioni** (salvate in `%LOCALAPPDATA%\OmniMCP-Studio\state.json`): lingua, tema,
cartella deployment, trasporto/host/porta, intervallo di aggiornamento automatico,
riduci a icona, dimensione carattere del log.