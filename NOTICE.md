OmniMCP-Studio — derivato da OmniMCP
====================================

Questo progetto contiene codice derivato da:

    OmniMCP
    Copyright (c) 2025 Ibrahima BA
    <https://github.com/milkymap/omnimcp>  (baseline v0.1.1)

Il progetto originale è rilasciato con licenza MIT. Il testo integrale della
licenza originale è conservato in:

    vendor/omnimcp/LICENSE
    LICENSE   (con estensione del copyright per i contributori di OmniMCP-Studio)

Come richiesto dalla licenza MIT, l'avviso di copyright e il testo di licenza
sopra indicati sono inclusi in tutte le copie o porzioni sostanziali del
software (inclusi i pacchetti binari `dist/OmniMCP-Studio/`).

Motore vendored sincronizzato (`vendor/omnimcp`)
------------------------------------------------
OmniMCP-Studio integra come dipendenza di percorso (`vendor/omnimcp`) il fork
manutenzionato **OmniMCP Engine** (`https://github.com/marcoand75/omnimcp-engine`,
versione **v0.3.0**), a cura di **Marco Andreacchio** (`marcoand75`).

Principali modifiche presenti nel motore rispetto all'upstream `v0.1.1`
(dettaglio completo in `vendor/omnimcp/NOTICE.md`):
- Compatibilità Windows `asyncio` (`WindowsSelectorEventLoopPolicy`) per `pyzmq`
- Compatibilità multi-provider OpenAI (`OPENAI_BASE_URL`, override per servizio,
  fallback JSON, `EMBEDDING_SEND_DIMENSIONS`, `input_type` asimmetrico)
- Supporto dotenv (`OMNIMCP_ENV_FILE`, `MCP_ENV_FILE`) ed espansione `{env:VAR}`
- Affidabilità e ciclo di vita server (auto-start, backoff, lock per server,
  paginazione `nextCursor`, timeout sicurezza ZMQ, fix `CancelledError` Python 3.12+)
- Statistiche d'uso persistenti (`services/usage.py`, `usage_stats.json`)
- Cache persistente degli schemi e descrizioni (`services/index_cache.py`,
  `index_cache.json`) con cooldown sui fallimenti e flag `--skip-index`
- Endpoint HTTP `GET /health` e `GET /stats` e autenticazione opzionale
  `OMNIMCP_AUTH_TOKEN` (`Bearer` / `X-API-Key`)

File volutamente esclusi dalla copia vendored in git e dai pacchetti
------------------------------------------------------------------
- configurazioni personali (`mcp-servers.json`, `mcp_config.json`)
- workflow CI dell'upstream (`vendor/omnimcp/.github/`)
- dati runtime e segreti (`qdrant_data/`, `tool_offloaded_data/`, `.env`,
  `mcp-servers.env`)
- artefatti di build (`.venv/`, `dist/`, `__pycache__/`)

Tutte le funzionalità desktop (interfaccia PySide6, dashboard con grafici,
monitor HTTP, tray icon, single-instance lock, updater GitHub, wizard, modelli
locali, pacchetti) risiedono in `src/omnimcp_studio/` e sono documentate in
`THIRD-PARTY-NOTICES.txt`.
