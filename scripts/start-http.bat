@echo off
REM ============================================================
REM  OmniMCP-Studio - avvio server HTTP (porta usata da opencode)
REM  OmniMCP-Studio - HTTP server start (port used by opencode)
REM  Endpoint MCP: http://127.0.0.1:18000/mcp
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
".venv\Scripts\omnimcp.exe" serve --config-path mcp-servers.json --transport http --host 0.0.0.0 --port 18000
pause
endlocal