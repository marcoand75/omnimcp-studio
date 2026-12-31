# Operazioni

## 1. Indicizzazione

Crea (o aggiorna) l'indice vettoriale dei server attivi.

```
search semantico  ──►  Tool/server trovati per similarità
```

Per ogni server **non ignorato** e non già indicizzato:
1. scoperta dei tool (`retrieve_mcp_server_tool`);
2. descrizione di ogni tool (`DescriptorService`) → titolo, sommario, utterances;
3. descrizione del server (capabilities/limitations);
4. embedding dei testi (`EmbeddingService`);
5. scrittura in Qdrant (`add_tool`, `add_server`).

Comportamenti:
- server con `ignore: true` → `[nome] Skipping (ignored)`;
- server già indicizzato → `Skipping (already indexed)` (salvo `overwrite: true`);
- se **tutti** i nuovi tentativi falliscono ma esistono server indicizzati, l'avvio
  prosegue con l'indice esistente (log di warning); con indice vuoto l'errore blocca.

Ricostruzione completa: **Operazioni → Ricostruisci indice** (ferma il processo,
elimina `qdrant_data`, ri-indicizza).

## 2. Avvio del servizio

```bat
scripts\start-http.bat                       :: HTTP su 0.0.0.0:18000
omnimcp.exe serve --config-path mcp-servers.json --transport http --skip-index
omnimcp.exe serve --config-path mcp-servers.json --transport stdio
```

> **Avvio rapido (`--skip-index`)**: se l'indice Qdrant è già popolato, Studio
> avvia automaticamente il server con `--skip-index` (o `SKIP_INDEX_ON_SERVE=true`).
> La cache `index_cache.json` evita inoltre di rigenerare descrizioni LLM per i
> tool invariati durante `omnimcp index`.
>
> **Firewall Windows (solo LAN)**: con modalità **LAN** (`0.0.0.0`), consenti la
> porta TCP `18000` in ingresso sul profilo *Privato* di Windows Defender Firewall
> e imposta `OMNIMCP_AUTH_TOKEN` nelle Impostazioni.

Dallo Studio l'avvio può essere **automatico o manuale**:
*Impostazioni → Avvio del servizio → Automatico/Manuale*. Con "Automatico" il
server OmniMCP parte all'apertura dell'app (stessa configurazione di trasporto,
host e porta mostrata in Impostazioni → Server); con "Manuale" si avvia dal
pannello Dashboard, da Operazioni o con gli script sopra.

All'avvio il server:
1. apre l'indice (lock esclusivo su `qdrant_data`);
2. se necessario indicizza i server mancanti;
3. avvia i subscriber dei tool in background;
4. espone il tool `semantic_router`.

L'endpoint HTTP è `http://host:port/mcp` (un GET senza header MCP risponde `406` è normale).
Sono inoltre esposti:
- `GET /health` — stato rapido del server (sempre pubblico);
- `GET /stats` — statistiche persistenti per ogni server MCP e tool (protetto da `OMNIMCP_AUTH_TOKEN` se configurato).

## 3. Il tool `semantic_router`

Un unico tool con `operation`:

| operation | parametri | scopo |
|---|---|---|
| `search_tools` | `query`, `limit`, `scope`, `target_servers`, `enhanced` | ricerca semantica (`enhanced=false` di default) |
| `get_server_info` | `server_name` | capabilities, limiti, stato, tool bloccati |
| `list_server_tools` | `server_name`, `limit`, `offset` | elenco tool del server |
| `get_tool_details` | `server_name`, `tool_name` | schema completo + argomenti richiesti |
| `manage_server` | `server_name`, `action` | `start` / `shutdown` |
| `list_running_servers` | — | server attivi e loro stato |
| `execute_tool` | `server_name`, `tool_name`, `arguments`, `timeout`, `in_background`, `priority` | esegue (con autostart) |
| `poll_task_result` | `task_id` | risultato task in background |
| `get_content` | `ref_id`, `chunk_index` | recupera output "offloaded" |

Stati riportati nelle risposte: `stopped`, `starting`, `running`, `failed`, più
`blocked_tools` e server ignorati. Gli errori indicano la causa esatta
(server ignorato, tool bloccato, server non avviato, argomenti non JSON, timeout…).

## 4. Offload degli output

Quando un output supera `MAX_RESULT_TOKENS` (o è un'immagine/audio), il risultato
contiene:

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

I file finiscono in `omnimcp\tool_offloaded_data\`.

## 5. Task in background

`execute_tool(..., in_background=true)` accoda il tool e restituisce un `task_id`;
`poll_task_result(task_id)` restituisce il risultato quando disponibile.
I subscriber (default 8) consumano la coda con priorità.

## 6. Integrazione con opencode

Voce attualmente in uso (config globale opencode, trasporto **remoto**):

```json
"omnimcp": {
  "type": "remote",
  "url": "http://127.0.0.1:18000/mcp",
  "enabled": true
}
```

Con questa configurazione **il server HTTP deve essere in esecuzione** prima di usare
opencode (`scripts\start-http.bat` oppure *Operazioni → Avvia server* nello Studio).
Alternativa: usare il trasporto locale `stdio` puntando direttamente all'eseguibile
`sotto omnimcp\.venv\Scripts\omnimcp.exe` con `--transport stdio`.

## 7. Lock di Qdrant

`qdrant_data` è accessibile a **un solo processo**:
- se avvii il server (HTTP o stdio), le statistiche dello Studio mostrano un avviso;
- ferma il processo per leggere l'indice o ricostruirlo.

## 8. Connessioni multiple in ingresso

Il server HTTP gestisce **più client contemporanei**: più sessioni MCP (opencode,
Claude Desktop, più client sullo stesso endpoint) condividono lo stesso processo
server. Il modello di concorrenza del motore è:

- **trasporto HTTP**: un solo processo uvicorn/FastMCP con sessioni multiple;
- **ricerca e indice**: `IndexService` usa il client Qdrant asincrono (`await`),
  quindi le query non bloccano il loop e più chiamate procedono in parallelo;
- **esecuzione tool**: ogni server MCP gira in un task dedicato con un socket
  ZMQ `ROUTER` in-process; `handle_tool_call` apre un `DEALER` per chiamata, così
  più chiamate sullo stesso server non si interferiscono;
- **task in background**: coda con priorità e subscriber dedicati.

Verifica automatica (server già avviato sulla porta 18000):

```powershell
.\.venv\Scripts\python.exe scripts\check-multi-connection.py
# oppure: ... --url http://127.0.0.1:18000/mcp
```

Lo script apre client sequenziali, contemporanei e sessioni sovrapposte e
verifica che tutti ricevano risposta (l'operazione usata è
`list_running_servers`: nessun accesso all'indice o al provider LLM).