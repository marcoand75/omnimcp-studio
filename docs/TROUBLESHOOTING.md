# Risoluzione problemi

## Qdrant: "Storage folder ... is already accessed by another instance"

**Causa**: un altro processo (server OmniMCP, vecchio `omnimcp.exe`) tiene il lock su `qdrant_data`.

**Soluzione**:

```powershell
Get-Process omnimcp -ErrorAction SilentlyContinue | Stop-Process -Force
```

Poi riprovare (Studio → Operazioni → *Elimina/Ricostruisci indice*, oppure *Avvia server*).
Un solo processo alla volta può usare l'indice locale: se ti servono più client contemporanei,
usa `QDRANT_URL` con un server Qdrant dedicato.

## Le statistiche dell'indice mostrano "-" / "Indice in uso"

È il lock di cui sopra: ferma il server e premi *Aggiorna*.

## L'app si chiude subito dopo lo splash

Era il bug della finestra distrutta dal garbage collector (risolto).
Se ricapessa: verificare che `app._studio_window` mantenga il riferimento.

## Il processo non esce dopo aver chiuso la finestra

Thread non-daemon di `pyzmq`/`tornado`: `main()` termina con `os._exit(code)`.
Lo stato viene salvato in `closeEvent`, quindi non si perde nulla.

## "Eseguibile OmniMCP non trovato: crea l'ambiente locale"

Lo Studio cerca `<deployment>\.venv\Scripts\omnimcp.exe`.
Verificare **Impostazioni → Percorsi → Cartella deployment**
(deve essere `E:\OMNIMCP-Studio\omnimcp`) oppure eseguire
*Operazioni → Crea / aggiorna ambiente*.

## Errori 401 / 404 dal provider

- `401 Incorrect API key` → chiave placeholder o errata in `.env`.
- `404 page not found` → `OPENAI_BASE_URL` corretto ma **modello inesistente per l'account**
  (es. usare un modello di embedding come descrittore): cambiare `DESCRIPTOR_MODEL_NAME`.

## "Failed to describe all tools" durante l'indicizzazione

Provider senza *structured outputs*: impostare `DESCRIPTOR_STRUCTURED_OUTPUT=false`
(il motore usa allora il fallback JSON).

## Errori di embedding (`400` con `input_type`)

Modelli asimmetrici (es. NVIDIA nemotron) richiedono `input_type`:

```dotenv
EMBEDDING_QUERY_INPUT_TYPE=query
EMBEDDING_DOCUMENT_INPUT_TYPE=passage
EMBEDDING_SEND_DIMENSIONS=false     # e DIMENSIONS allineata al modello
```

## zmq: "Proactor event loop does not implement add_reader..."

Manca `tornado` nel venv del motore: `uv --project E:\OMNIMCP-Studio\omnimcp sync`
(è già previsto in `pyproject.toml`).

## La tray non è disponibile

Sessioni headless/servizio: `QSystemTrayIcon.isSystemTrayAvailable()` è falsa.
L'app funziona comunque e alla chiusura chiede conferma.

## Vecchia cartella `E:\OMNIMCP\omnimcp` non eliminabile

Un processo (tipicamente VS Code con file aperti in quella cartella) tiene un handle.
Chiudere l'editor e poi:

```powershell
Remove-Item -LiteralPath "E:\OMNIMCP\omnimcp" -Recurse -Force
```

## `mcp-servers.json` con percorsi `E:\OMNIMCP\mcp\...`

Sono stati aggiornati a `E:\OMNIMCP-Studio\mcp\...`. Se compaiono riferimenti vecchi,
sostituirli o usare *Server MCP → Ricostruisci* dopo aver corretto il percorso.