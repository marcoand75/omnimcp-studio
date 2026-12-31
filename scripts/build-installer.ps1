#Requires -Version 5.1
<#
.SYNOPSIS
    Packages OmniMCP-Studio dist\OmniMCP-Studio into a portable ZIP (+ SHA256)
    and optionally builds the Inno Setup 6 Windows installer when ISCC.exe is present.
#>
[CmdletBinding()]
param(
    [string]$Version = "",
    [switch]$SkipInstaller
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if (-not $Version) {
    $pyproject = Get-Content -LiteralPath (Join-Path $Root "pyproject.toml") -Raw -Encoding UTF8
    if ($pyproject -match '(?m)^version\s*=\s*"([^"]+)"') {
        $Version = $matches[1]
    } else {
        throw "Could not read version from pyproject.toml"
    }
}
$Tag = if ($Version.StartsWith("v")) { $Version } else { "v$Version" }
$CleanVer = $Version.TrimStart("v", "V")

$DistApp = Join-Path $Root "dist\OmniMCP-Studio"
$ExePath = Join-Path $DistApp "OmniMCP-Studio.exe"
if (-not (Test-Path -LiteralPath $ExePath)) {
    throw "Executable not found: $ExePath. Run scripts\build.bat first."
}

$OutDir = Join-Path $Root "dist\release"
New-Item -ItemType Directory -Path $OutDir -Force | Out-Null

# 1. Portable ZIP + SHA256
$ZipName = "OmniMCP-Studio-$Tag-win64.zip"
$ZipPath = Join-Path $OutDir $ZipName
if (Test-Path -LiteralPath $ZipPath) { Remove-Item -LiteralPath $ZipPath -Force }
Compress-Archive -Path (Join-Path $DistApp "*") -DestinationPath $ZipPath -CompressionLevel Optimal
$Hash = (Get-FileHash -LiteralPath $ZipPath -Algorithm SHA256).Hash
"$Hash  $ZipName" | Out-File -FilePath "$ZipPath.sha256" -Encoding ascii
$ZipMb = [math]::Round((Get-Item -LiteralPath $ZipPath).Length / 1MB, 1)
Write-Host "[package] Portable ZIP: $ZipPath ($ZipMb MB)" -ForegroundColor Green
Write-Host "[package] SHA256: $Hash"

if ($SkipInstaller) { exit 0 }

# 2. Optional Inno Setup 6 installer
$Issc = $env:ISCC_PATH
if (-not $Issc) {
    foreach ($cand in @(
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "${env:ProgramFiles}\Inno Setup 6\ISCC.exe"
    )) {
        if (Test-Path -LiteralPath $cand) { $Issc = $cand; break }
    }
}
if (-not $Issc -or -not (Test-Path -LiteralPath $Issc)) {
    Write-Warning "[package] Inno Setup 6 (ISCC.exe) not installed. Portable ZIP is ready in $OutDir."
    Write-Warning "[package] To build the setup EXE later: install Inno Setup 6 and re-run this script."
    exit 0
}

$Iss = Join-Path $Root "packaging\installer\OmniMCP-Studio.iss"
& $Issc "/DMyAppVersion=$CleanVer" $Iss
if ($LASTEXITCODE -ne 0) { throw "Inno Setup build failed (exit=$LASTEXITCODE)" }

$SetupExe = Join-Path $Root "dist\installer\OmniMCP-Studio-v$CleanVer-win64-setup.exe"
if (Test-Path -LiteralPath $SetupExe) {
    $SetupHash = (Get-FileHash -LiteralPath $SetupExe -Algorithm SHA256).Hash
    $SetupName = Split-Path -Leaf $SetupExe
    "$SetupHash  $SetupName" | Out-File -FilePath "$SetupExe.sha256" -Encoding ascii
    $SetupMb = [math]::Round((Get-Item -LiteralPath $SetupExe).Length / 1MB, 1)
    Write-Host "[package] Installer EXE: $SetupExe ($SetupMb MB)" -ForegroundColor Green
    Write-Host "[package] SHA256: $SetupHash"
}
