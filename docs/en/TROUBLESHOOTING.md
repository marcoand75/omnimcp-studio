# Troubleshooting

## Qdrant: "Storage folder ... is already accessed by another instance"

**Cause**: another process (OmniMCP server, old `omnimcp.exe`) holds the lock on `qdrant_data`.

**Solution**:

```powershell
Get-Process omnimcp -ErrorAction SilentlyContinue | Stop-Process -Force
```

Then try again (Studio → Operazioni → *Elimina/Ricostruisci indice*, or *Avvia server*).
Only one process at a time can use the local index: if you need several clients at the same time,
use `QDRANT_URL` with a dedicated Qdrant server.

## Index statistics showing "-" / "Indice in uso"

It is the lock mentioned above: stop the server and press *Aggiorna*.

## The app closes right after the splash

It was the bug of the window destroyed by the garbage collector (fixed).
If it happens again: check that `app._studio_window` keeps the reference.

## The process does not exit after closing the window

Non-daemon threads of `pyzmq`/`tornado`: `main()` ends with `os._exit(code)`.
The state is saved in `closeEvent`, so nothing is lost.

## "Eseguibile OmniMCP non trovato: crea l'ambiente locale"

The Studio looks for `<deployment>\.venv\Scripts\omnimcp.exe`.
Check **Impostazioni → Percorsi → Cartella deployment**
(it must be `E:\OMNIMCP-Studio\omnimcp`) or run
*Operazioni → Crea / aggiorna ambiente*.

## 401 / 404 errors from the provider

- `401 Incorrect API key` → placeholder or wrong key in `.env`.
- `404 page not found` → `OPENAI_BASE_URL` is correct but the **model does not exist for the account**
  (e.g. using an embedding model as descriptor): change `DESCRIPTOR_MODEL_NAME`.

## "Failed to describe all tools" during indexing

Provider without *structured outputs*: set `DESCRIPTOR_STRUCTURED_OUTPUT=false`
(the engine then uses the JSON fallback).

## Embedding errors (`400` with `input_type`)

Asymmetric models (e.g. NVIDIA nemotron) require `input_type`:

```dotenv
EMBEDDING_QUERY_INPUT_TYPE=query
EMBEDDING_DOCUMENT_INPUT_TYPE=passage
EMBEDDING_SEND_DIMENSIONS=false     # e DIMENSIONS allineata al modello
```

## zmq: "Proactor event loop does not implement add_reader..."

**Cause**: on Windows the default asyncio loop (Proactor) does not implement
`add_reader`, required by pyzmq: pyzmq registers an extra selector thread (via
tornado) and prints the `RuntimeWarning`. It is a **warning of the OmniMCP
process itself** (the path in the message is `omnimcp\.venv\...`), not of a
configured MCP server: those run in separate venvs. The service keeps working
(`POST /mcp` requests answer `200`).

**Solution**: the engine now applies
`asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())`
when starting `index` and `serve` (`src/omnimcp/__init__.py`). After an engine
update, **restart the server** for the policy to take effect. If the warning
comes back, check that `omnimcp\src` and `vendor\omnimcp\src` are aligned (they
are the two copies of the engine).

## The tray is not available

Headless/service sessions: `QSystemTrayIcon.isSystemTrayAvailable()` is false.
The app still works and asks for confirmation on exit.

## Old `E:\OMNIMCP\omnimcp` folder that cannot be deleted

A process (typically VS Code with files open in that folder) holds a handle.
Close the editor and then:

```powershell
Remove-Item -LiteralPath "E:\OMNIMCP\omnimcp" -Recurse -Force
```

## `mcp-servers.json` with `E:\OMNIMCP\mcp\...` paths

They have been updated to `E:\OMNIMCP-Studio\mcp\...`. If old references appear,
replace them or use *Server MCP → Ricostruisci* after fixing the path.
