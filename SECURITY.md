# Security Policy / Politica di sicurezza

## Segnalare una vulnerabilità / Reporting a vulnerability

**Non aprire una issue pubblica per un problema di sicurezza.**
**Do not open a public issue for a security problem.**

Usa la segnalazione privata di GitHub: **Security → Report a vulnerability** su
<https://github.com/marcoand75/omnimcp-studio>, oppure scrivi a
Marco Andreacchio (`marcoand75@gmail.com`). / Use GitHub's private reporting
(**Security → Report a vulnerability**) or email `marcoand75@gmail.com`.

Includi: componente interessato, passi per riprodurre, impatto e versione/commit
testato. / Include: affected component, reproduction steps, impact, and version/commit.

## Modello di sicurezza / Security model

- **Rete:** per default OmniMCP-Studio usa `127.0.0.1:18000` (solo locale).
  Quando si attiva la modalità **LAN** (`0.0.0.0`), è fortemente consigliato
  impostare `OMNIMCP_AUTH_TOKEN` nelle Impostazioni (header `Authorization: Bearer`
  o `X-API-Key` richiesto su `/mcp` e `/stats`; solo `/health` resta pubblico).
- **Segreti:** tutte le chiavi risiedono solo in `omnimcp/.env` e
  `omnimcp/mcp-servers.env` (esclusi da git) e si riferiscono in
  `mcp-servers.json` tramite `{env:VAR}`. Il token API non viene mai salvato in
  `state.json`.
- **Single-instance:** `QLocalServer` locale impedisce l'avvio di due processi
  OmniMCP-Studio e protegge il lock esclusivo di `qdrant_data/`.
- **Backup sicuri:** gli editor salvano copie `.bak` prima di sovrascrivere i
  file di configurazione.

## Versioni supportate / Supported versions

Solo l'ultima release riceve correzioni di sicurezza.
