@echo off
REM ============================================================
REM  Avvia OmniMCP-Studio (usa la venv locale del progetto).
REM  Starts OmniMCP-Studio (uses the project local virtual environment).
REM ============================================================
setlocal
cd /d "%~dp0.."
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m omnimcp_studio
) else (
  echo [Studio] Ambiente locale assente: eseguo 'uv sync' al volo...
  REM Local environment missing: creating it with 'uv sync'...
  uv sync
  ".venv\Scripts\python.exe" -m omnimcp_studio
)
if errorlevel 1 pause
endlocal