OmniMCP-Studio — derivato da OmniMCP
====================================

Questo progetto contiene codice derivato da:

    OmniMCP
    Copyright (c) 2025 Ibrahima BA
    <https://github.com/milkymap/omnimcp>  (versione v0.1.1)

Il progetto originale è rilasciato con licenza MIT. Il testo integrale della
licenza originale è conservato in:

    vendor/omnimcp/LICENSE
    LICENSE   (copia identica, con estensione del copyright per questo lavoro)

Come richiesto dalla licenza MIT, l'avviso di copyright e il testo di licenza
sopra indicati sono inclusi in tutte le copie o porzioni sostanziali del
software.

Cosa è stato incluso dal progetto originale (vendor/omnimcp)
-----------------------------------------------------------
- `src/omnimcp/`  (pacchetto Python completo: CLI index/serve, motore MCP,
  servizi embedding/descriptor/index/content, tool `semantic_router`)
- `pyproject.toml`, `README.md`, `LICENSE`, `uv.lock`, `Dockerfile`,
  `.github/`, `mcp_config.json`, `.env.example`, `mcp-servers.example.json`

Cosa NON è stato incluso (volutamente)
-------------------------------------
- immagini/documentazione dell'originale (`omnimcp*.jpeg`)
- dati runtime e segreti: `qdrant_data/`, `tool_offloaded_data/`,
  `.env`, `mcp-servers.env`
- artefatti di build (`.venv/`, `dist/`)

OmniMCP-Studio è un'interfaccia grafica (PySide6) che *usa* il pacchetto
`omnimcp` come dipendenza di percorso (`vendor/omnimcp`) e non ne modifica
il codice: tutte le modifiche/funzionalità nuove risiedono in
`src/omnimcp_studio/`.