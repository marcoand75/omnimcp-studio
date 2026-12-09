#!/usr/bin/env pwsh
<#
    Smoke test headless di OmniMCP-Studio / headless smoke test.
    Compilazione + controllo prerequisiti + primo avvio + finestra principale,
    con QT_QPA_PLATFORM=offscreen e una cartella di stato temporanea.
    Compilation + prerequisites + first run + main window, using a temporary
    state folder so the real user state is never touched.
#>
param(
    [switch]$NoPause
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $python)) {
    Write-Host "[Smoke] Venv assente: eseguo 'uv sync'..." -ForegroundColor Yellow
    Push-Location $root
    try { uv sync } finally { Pop-Location }
}

$env:QT_QPA_PLATFORM = "offscreen"
$env:LOCALAPPDATA = Join-Path $env:TEMP ("studio-smoke-" + [guid]::NewGuid().ToString("N"))

Push-Location $root
try {
    Write-Host "[Smoke] compileall..." -ForegroundColor Cyan
    & $python -m compileall -q src
    if ($LASTEXITCODE -ne 0) { throw "compileall failed" }

    Write-Host "[Smoke] prerequisite check (--check)..." -ForegroundColor Cyan
    & $python -m omnimcp_studio --check
    if ($LASTEXITCODE -ne 0) { throw "prerequisite check reported critical failures" }

    Write-Host "[Smoke] first-run flow and main window (offscreen)..." -ForegroundColor Cyan
    & $python "$PSScriptRoot\smoke_headless.py"
    if ($LASTEXITCODE -ne 0) { throw "headless smoke failed" }

    Write-Host "[Smoke] Superato / passed." -ForegroundColor Green
}
finally {
    Pop-Location
    if (-not $NoPause -and $LASTEXITCODE -ne 0) { pause }
}