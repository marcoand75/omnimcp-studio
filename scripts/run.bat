@echo off
REM Avvia OmniMCP-Studio (usa la venv del progetto se presente)
setlocal
cd /d "%~dp0.."
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m omnimcp_studio
) else (
  echo [Studio] Ambiente locale assente: eseguo 'uv sync' al volo...
  uv sync
  ".venv\Scripts\python.exe" -m omnimcp_studio
)
if errorlevel 1 pause
endlocal