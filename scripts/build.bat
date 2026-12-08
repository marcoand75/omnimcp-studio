@echo off
REM Crea l'eseguibile Windows di OmniMCP-Studio (PyInstaller)
setlocal
cd /d "%~dp0.."

echo [Studio] Sincronizzazione ambiente (con extra 'build')...
uv sync --extra build || goto :error

echo [Studio] Build PyInstaller in corso (puo' richiedere alcuni minuti)...
uv run pyinstaller --noconfirm --clean --windowed ^
  --name OmniMCP-Studio ^
  --icon "%CD%\src\omnimcp_studio\resources\icon.ico" ^
  --paths "%CD%\src" ^
  --add-data "%CD%\src\omnimcp_studio\resources\icon.ico;omnimcp_studio/resources" ^
  --collect-submodules omnimcp ^
  --collect-submodules omnimcp_studio ^
  --hidden-import PySide6.QtCharts ^
  "src\omnimcp_studio\__main__.py" || goto :error

echo.
echo [Studio] Build completata: %CD%\dist\OmniMCP-Studio\OmniMCP-Studio.exe
echo         (per un singolo file aggiungi --onefile; la cartella onedir e' piu' affidabile)
goto :end

:error
echo [Studio] Build fallita. Controlla l'output sopra.
pause
exit /b 1

:end
pause
endlocal