@echo off
REM ============================================================
REM  OmniMCP - indicizzazione dei server configurati.
REM  OmniMCP - indexing of the configured servers.
REM  Usa la venv locale della deployment: .venv\Scripts\omnimcp.exe
REM  Uses the local virtual environment of the deployment.
REM ============================================================
setlocal
cd /d "%~dp0..\omnimcp"
if not exist ".venv\Scripts\omnimcp.exe" (
  echo [OmniMCP] Ambiente locale assente: eseguo 'uv sync'...
  REM Local environment missing: creating it with 'uv sync'...
  uv sync --project "%~dp0..\omnimcp"
)
".venv\Scripts\omnimcp.exe" index --config-path mcp-servers.json
echo.
echo [OmniMCP] Indicizzazione terminata.
REM Indexing finished.
pause
endlocal