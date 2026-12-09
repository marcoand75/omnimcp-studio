#!/usr/bin/env pwsh
<#
    Estrae le note di rilascio dal CHANGELOG per una versione SemVer.
    Extracts the release notes for a SemVer version from the CHANGELOG.
    Usato dal workflow di release / used by the release workflow.
#>
param(
    [Parameter(Mandatory = $true)][string]$Version,
    [string]$Path = "CHANGELOG.md",
    [string]$Output = "RELEASE_NOTES.md"
)

$ErrorActionPreference = "Stop"
$version = $Version.TrimStart("v", "V")
if (-not (Test-Path -LiteralPath $Path)) {
    Write-Error "CHANGELOG not found: $Path"
    exit 1
}

$text = Get-Content -LiteralPath $Path -Raw
$pattern = "(?ms)^## \[" + [regex]::Escape($version) + "\].*?(?=^## \[|\z)"
$match = [regex]::Match($text, $pattern)
if (-not $match.Success) {
    Write-Error "Version [$version] not found in $Path (expected a '## [$version]' section)."
    exit 1
}

$notes = $match.Value.TrimEnd() + "`n"
Set-Content -LiteralPath $Output -Value $notes -Encoding utf8
Write-Host "Release notes for $version -> $Output"