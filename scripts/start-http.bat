@echo off
REM ============================================================
REM  OmniMCP-Studio - avvio server HTTP (porta usata da opencode)
REM  Endpoint MCP: http://127.0.0.1:18000/mcp
REM ============================================================
setlocal
cd /d "%~dp0..\omnimcp"
if not exist ".venv\Scripts\omnimcp.exe" (
  echo [OmniMCP] Ambiente locale assente: eseguo 'uv sync'...
  uv sync --project "%~dp0..\omnimcp"
)
".venv\Scripts\omnimcp.exe" serve --config-path mcp-servers.json --transport http --host 0.0.0.0 --port 18000
pause
endlocal