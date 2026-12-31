#!/usr/bin/env pwsh
<#
    Preparazione di una release SemVer di OmniMCP-Studio.
    Prepares a SemVer release of OmniMCP-Studio (docs/RELEASE.md).

    - aggiorna la versione in pyproject.toml e src/omnimcp_studio/__init__.py
      updates the version in pyproject.toml and src/omnimcp_studio/__init__.py
    - trasforma la sezione [Unreleased] del CHANGELOG nella versione rilasciata
      renames the [Unreleased] CHANGELOG section into the released version
    - NON committa e NON pusha: stampa i comandi da eseguire
      does NOT commit or push: it prints the commands to run

    Uso / usage:
        scripts\release.ps1 -Bump patch            # 1.0.0 -> 1.0.1
        scripts\release.ps1 -Bump minor            # 1.0.0 -> 1.1.0
        scripts\release.ps1 -Bump major            # 1.0.0 -> 2.0.0
        scripts\release.ps1 -Version 1.2.0         # versione esplicita
        scripts\release.ps1 -Bump patch -Tag       # crea anche il tag git
#>
param(
    [ValidateSet("major", "minor", "patch")][string]$Bump,
    [string]$Version,
    [switch]$Tag
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$pyproject = Join-Path $root "pyproject.toml"
$initFile = Join-Path $root "src\omnimcp_studio\__init__.py"
$changelog = Join-Path $root "CHANGELOG.md"

if (-not $Bump -and -not $Version) {
    Write-Host "Specificare -Bump (major/minor/patch) oppure -Version x.y.z" -ForegroundColor Red
    exit 1
}

function Get-CurrentVersion {
    $match = Select-String -LiteralPath $pyproject -Pattern '^version\s*=\s*"([^"]+)"' | Select-Object -First 1
    if (-not $match) { throw "version not found in pyproject.toml" }
    return $match.Matches[0].Groups[1].Value
}

function Get-NextVersion([string]$current, [string]$bump) {
    $parts = $current.Split(".")
    if ($parts.Count -ne 3) { throw "current version '$current' is not SemVer x.y.z" }
    $major = [int]$parts[0]; $minor = [int]$parts[1]; $patch = [int]$parts[2]
    switch ($bump) {
        "major" { $major++; $minor = 0; $patch = 0 }
        "minor" { $minor++; $patch = 0 }
        "patch" { $patch++ }
    }
    return "$major.$minor.$patch"
}

function Update-File([string]$file, [scriptblock]$transform) {
    $text = Get-Content -LiteralPath $file -Raw
    $new = & $transform $text
    if ($new -ne $text) {
        Set-Content -LiteralPath $file -Value $new -NoNewline -Encoding utf8
    }
}

$current = Get-CurrentVersion
if ($Version) { $next = $Version } else { $next = Get-NextVersion $current $Bump }
if ($next -notmatch '^\d+\.\d+\.\d+$') { throw "target version '$next' is not SemVer x.y.z" }
$today = Get-Date -Format "yyyy-MM-dd"

# --- pyproject.toml ---------------------------------------------------------
Update-File $pyproject { param($text) $text -replace "(?m)^(version\s*=\s*`")$([regex]::Escape($current))(`")", "`${1}$next`${2}" }

# --- __init__.py -------------------------------------------------------------
Update-File $initFile { param($text) $text -replace "(?m)^(__version__\s*=\s*`")$([regex]::Escape($current))(`")", "`${1}$next`${2}" }

# --- packaging metadata (best effort) ----------------------------------------
$issFile = Join-Path $root "packaging\installer\OmniMCP-Studio.iss"
if (Test-Path -LiteralPath $issFile) {
    Update-File $issFile { param($text) $text -replace "(?m)^(\s*#define\s+MyAppVersion\s+`")$([regex]::Escape($current))(`")", "`${1}$next`${2}" }
}
$verInfoFile = Join-Path $root "packaging\version_info.txt"
if (Test-Path -LiteralPath $verInfoFile) {
    $p = $next.Split(".")
    $tuple = "($($p[0]), $($p[1]), $($p[2]), 0)"
    Update-File $verInfoFile {
        param($text)
        $text = $text -replace "(?m)(filevers=)\(\d+,\s*\d+,\s*\d+,\s*\d+\)", "`${1}$tuple"
        $text = $text -replace "(?m)(prodvers=)\(\d+,\s*\d+,\s*\d+,\s*\d+\)", "`${1}$tuple"
        $text = $text -replace "(?m)('FileVersion',\s*')\d+\.\d+\.\d+\.\d+(')", "`${1}$next.0`${2}"
        $text = $text -replace "(?m)('ProductVersion',\s*')\d+\.\d+\.\d+(')", "`${1}$next`${2}"
        $text
    }
}

# --- CHANGELOG.md ------------------------------------------------------------
$notes = @"
## [Unreleased]

### Aggiunto / Added

### Modificato / Changed

### Corretto / Fixed


"@
$changelogText = Get-Content -LiteralPath $changelog -Raw
if ($changelogText -match "(?ms)^## \[Unreleased\].*?(?=^## \[)") {
    $section = $matches[0].TrimEnd()
    $dated = $section -replace "(?m)^## \[Unreleased\]", "## [$next] - $today"
    $changelogText = $changelogText.Replace($section, "$dated`n`n$notes".TrimEnd())
    Set-Content -LiteralPath $changelog -Value $changelogText -NoNewline -Encoding utf8
}
else {
    Write-Host "[Release] Nessuna sezione [Unreleased] nel CHANGELOG: aggiungila prima di rilasciare." -ForegroundColor Yellow
}

Write-Host "=== Release $next preparata / prepared ===" -ForegroundColor Green
Write-Host "  pyproject.toml         : $current -> $next"
Write-Host "  __init__.py __version__: $current -> $next"
Write-Host "  CHANGELOG.md           : [Unreleased] -> [$next] - $today"
Write-Host ""
Write-Host "Verifiche / checks:" -ForegroundColor Cyan
Write-Host "  pwsh -NoProfile -File scripts\smoke-headless.ps1 -NoPause"
Write-Host ""
Write-Host "Commit e tag / commit and tag:" -ForegroundColor Cyan
Write-Host "  git add pyproject.toml src/omnimcp_studio/__init__.py CHANGELOG.md"
Write-Host "  git commit -m `"Release $next`""
Write-Host "  git push origin master"
if ($Tag) {
    git tag -a "v$next" -m "OmniMCP-Studio $next"
    Write-Host "  git push origin v$next" -ForegroundColor Green
}
else {
    Write-Host "  git tag -a v$next -m `"OmniMCP-Studio $next`""
    Write-Host "  git push origin v$next   # pubblica la release (workflow)"
}