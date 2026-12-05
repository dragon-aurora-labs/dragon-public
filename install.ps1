# DRAGON bootstrap installer (Windows PowerShell).
# Writes a per-user launcher only. Dry-run by default; pass -Write to apply.
param(
    [string]$Root = $PSScriptRoot,
    [string]$BinDir = (Join-Path $HOME ".dragon\bin"),
    [string]$Platforms = "auto",
    [string]$Project = "",
    [switch]$Write,
    [switch]$DryRun,
    [switch]$Uninstall
)
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path $Root).Path
$cli = Join-Path $Root "dragon_cli\cli.py"
if (-not (Test-Path $cli)) { Write-Error "DRAGON package not found under $Root"; exit 2 }

$python = $env:DRAGON_PYTHON
if (-not $python) {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) { $python = $cmd.Source }
}
if (-not $python) { Write-Error "Python 3.10+ is required. Set DRAGON_PYTHON to its executable."; exit 2 }
$ver = & $python -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
if ($LASTEXITCODE -ne 0) { Write-Error "Python check failed for $python"; exit 2 }
if ([version]$ver -lt [version]"3.10") { Write-Error "Python 3.10+ required, found $ver"; exit 2 }

$cmdPath = Join-Path $BinDir "dragon.cmd"
$ps1Path = Join-Path $BinDir "dragon.ps1"
$plan = @(
    "root:      $Root",
    "python:    $python ($ver)",
    "launcher:  $cmdPath",
    "launcher:  $ps1Path"
)
$plan | ForEach-Object { Write-Output $_ }

if ($Uninstall) {
    foreach ($p in @($cmdPath, $ps1Path)) {
        if (Test-Path $p) {
            $content = Get-Content $p -Raw
            if ($content -notmatch "DRAGON managed launcher") { Write-Warning "Not DRAGON-managed, skipped: $p"; continue }
            if ($Write) { Remove-Item $p -Force; Write-Output "removed $p" } else { Write-Output "would remove $p" }
        }
    }
    exit 0
}

if ($DryRun -or -not $Write) {
    Write-Output "DRY_RUN: pass -Write to create the launcher."
    exit 0
}

New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
$cmdBody = @"
@echo off
rem DRAGON managed launcher
set "DRAGON_ROOT=$Root"
set "PYTHONPATH=%DRAGON_ROOT%"
"$python" -m dragon_cli %*
"@
$ps1Body = @"
# DRAGON managed launcher
`$env:DRAGON_ROOT = '$Root'
`$env:PYTHONPATH = '$Root'
& '$python' -m dragon_cli @args
exit `$LASTEXITCODE
"@
Set-Content -Path $cmdPath -Value $cmdBody -Encoding ascii
Set-Content -Path $ps1Path -Value $ps1Body -Encoding utf8
Write-Output "installed $cmdPath"

if ($Project) {
    $proj = (Resolve-Path $Project).Path
    & $python -m dragon_cli install --project $proj --platform $Platforms --write
    exit $LASTEXITCODE
}
Write-Output "Add $BinDir to PATH, or run: & '$ps1Path' doctor"
