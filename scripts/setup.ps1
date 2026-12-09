#!/usr/bin/env pwsh
<#
    Setup locale di OmniMCP-Studio / local setup for OmniMCP-Studio.
    Verifica i prerequisiti, crea gli ambienti virtuali con uv e (opzionale)
    avvia l'applicazione.
    Checks prerequisites, creates the virtual environments with uv and
    (optionally) launches the application.

    Uso / usage:
        scripts\setup.ps1            # prepara tutto e avvia l'app
        scripts\setup.ps1 -NoRun     # prepara senza avviare
        scripts\setup.ps1 -Build     # include l'extra di build (PyInstaller)
#>
param(
    [switch]$NoRun,
    [switch]$Build
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$uvLocal = Join-Path $env:USERPROFILE ".local\bin\uv.exe"

function Test-Uv {
    if (Test-Path -LiteralPath $uvLocal) { return $uvLocal }
    $found = Get-Command uv -ErrorAction SilentlyContinue
    if ($found) { return $found.Source }
    return $null
}

Write-Host "=== OmniMCP-Studio setup ===" -ForegroundColor Cyan

$uv = Test-Uv
if (-not $uv) {
    Write-Host "[Setup] uv non trovato: installazione tramite winget..." -ForegroundColor Yellow
    winget install --id astral-sh.uv --accept-source-agreements --accept-package-agreements
    $uv = Test-Uv
    if (-not $uv) {
        Write-Host "[Setup] Installa uv manualmente da https://docs.astral.sh/uv/ quindi riprova." -ForegroundColor Red
        exit 1
    }
}
Write-Host "[Setup] uv: $uv" -ForegroundColor Green

Push-Location $root
try {
    Write-Host "[Setup] Ambiente interfaccia (.venv)..." -ForegroundColor Cyan
    if ($Build) { uv sync --extra build } else { uv sync }
    if ($LASTEXITCODE -ne 0) { throw "uv sync failed (interface environment)" }

    $deployment = Join-Path $root "omnimcp"
    if (Test-Path -LiteralPath $deployment) {
        Write-Host "[Setup] Ambiente deployment OmniMCP (omnimcp\.venv)..." -ForegroundColor Cyan
        uv sync --project $deployment
        if ($LASTEXITCODE -ne 0) { throw "uv sync failed (deployment environment)" }
    }
    else {
        Write-Host "[Setup] Deployment assente: verra' creata dalla configurazione guidata al primo avvio." -ForegroundColor Yellow
    }

    $report = & (Join-Path $root ".venv\Scripts\python.exe") -m omnimcp_studio --check
    Write-Host ($report -join "`n")
}
finally {
    Pop-Location
}

if (-not $NoRun) {
    Write-Host "[Setup] Avvio di OmniMCP-Studio..." -ForegroundColor Cyan
    & (Join-Path $root "scripts\run.bat")
}
else {
    Write-Host "[Setup] Completato. Avvia con: scripts\run.bat" -ForegroundColor Green
}