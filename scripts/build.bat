@echo off
REM ============================================================
REM  Crea l'eseguibile Windows di OmniMCP-Studio (PyInstaller).
REM  Builds the Windows executable of OmniMCP-Studio (PyInstaller).
REM  Usa la venv locale del progetto: .venv\Scripts\pyinstaller.exe
REM  Uses the project local virtual environment.
REM  Output: dist\OmniMCP-Studio\OmniMCP-Studio.exe (cartella onedir).
REM  Imposta CI=1 per eliminare le pause (GitHub Actions).
REM ============================================================
setlocal
cd /d "%~dp0.."

echo [Studio] Sincronizzazione ambiente (con extra 'build')...
uv sync --extra build --reinstall-package omnimcp || goto :error

echo [Studio] Build PyInstaller in corso (puo' richiedere alcuni minuti)...
".venv\Scripts\pyinstaller.exe" --noconfirm --clean "%CD%\OmniMCP-Studio.spec" || goto :error

echo [Studio] Copia licenze e documentazione nella cartella distribuita...
for %%F in (LICENSE NOTICE.md THIRD-PARTY-NOTICES.txt README.md README.it.md) do (
    if exist "%%F" copy /Y "%%F" "dist\OmniMCP-Studio\%%F" >nul
)

echo.
echo [Studio] Build completata: %CD%\dist\OmniMCP-Studio\OmniMCP-Studio.exe
echo         (per un singolo file aggiungi --onefile; la cartella onedir e' piu' affidabile)
goto :end

:error
echo [Studio] Build fallita. Controlla l'output sopra.
if not defined CI pause
exit /b 1

:end
if not defined CI pause
endlocal