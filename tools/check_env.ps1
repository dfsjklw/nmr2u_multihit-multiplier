# Checks local prerequisites for building and researching NMRiH2 Unchained native mods.
param(
    [string]$UnchainedRoot = (Join-Path (Split-Path $PSScriptRoot -Parent) "..\nmrih2_unchained"),
    [string]$GameDir = "Y:\SteamLibrary\steamapps\common\nmrih2"
)

$ErrorActionPreference = "Continue"
$ok = $true

Write-Host "=== NMRiH2 Unchained Mod Dev Env Check ==="

# 1. Upstream SDK
$unchainedH = Join-Path $UnchainedRoot "sdk\unchained.h"
if (Test-Path $unchainedH) {
    $apiLine = Select-String -Path $unchainedH -Pattern "UNCHAINED_API\s*=" | Select-Object -First 1
    Write-Host "[OK] SDK found: $unchainedH ($($apiLine.Line.Trim()))"
} else {
    Write-Host "[MISSING] SDK not found at $unchainedH"
    Write-Host "          Clone https://github.com/dysphie/nmrih2_unchained next to this repo."
    $ok = $false
}

# 2. MSVC / vswhere
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
if (Test-Path $vswhere) {
    $vsPath = & $vswhere -latest -products * -property installationPath
    if ($vsPath) {
        Write-Host "[OK] Visual Studio found: $vsPath"
    } else {
        Write-Host "[MISSING] vswhere found, but no Visual Studio installation detected."
        $ok = $false
    }
} else {
    Write-Host "[MISSING] vswhere.exe not found."
    $ok = $false
}

# 3. Python
$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    $ver = & python --version 2>&1
    Write-Host "[OK] Python found: $ver ($($py.Source))"
} else {
    Write-Host "[MISSING] python not found in PATH."
    $ok = $false
}

# 4. Game executable
$exeCandidates = @(
    (Join-Path $GameDir "NMRiH2\Binaries\Win64\NMRiH2-Win64-Shipping.exe"),
    (Join-Path $GameDir "NMRiH2-Win64-Shipping.exe")
)
$exeFound = $exeCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($exeFound) {
    Write-Host "[OK] Game executable found: $exeFound"
} else {
    Write-Host "[INFO] Game executable not found under default GameDir: $GameDir"
    Write-Host "       Pass -GameDir <path> if your Steam library is elsewhere."
}

if ($ok) {
    Write-Host "`nEnvironment looks ready."
    exit 0
} else {
    Write-Host "`nSome prerequisites are missing."
    exit 1
}
