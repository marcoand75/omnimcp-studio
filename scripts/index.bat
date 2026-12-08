@echo off
REM ============================================================
REM  OmniMCP - indicizzazione dei server configurati
REM ============================================================
setlocal
cd /d "%~dp0..\omnimcp"
if not exist ".venv\Scripts\omnimcp.exe" (
  echo [OmniMCP] Ambiente locale assente: eseguo 'uv sync'...
  uv sync --project "%~dp0..\omnimcp"
)
".venv\Scripts\omnimcp.exe" index --config-path mcp-servers.json
echo.
echo [OmniMCP] Indicizzazione terminata.
pause
endlocal