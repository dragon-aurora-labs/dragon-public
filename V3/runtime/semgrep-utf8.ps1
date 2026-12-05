# Semgrep wrapper for environments whose system Python site configuration
# cannot be read as cp1252. The executable is discovered from PATH or
# DRAGON_SEMGREP; no personal installation path is assumed.
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
if ($env:DRAGON_SEMGREP) {
    $exe = $env:DRAGON_SEMGREP
} else {
    $cmd = Get-Command semgrep -ErrorAction SilentlyContinue
    if (-not $cmd) { Write-Error "semgrep not found on PATH; set DRAGON_SEMGREP"; exit 2 }
    $exe = $cmd.Source
}
if (-not (Test-Path $exe)) { Write-Error "semgrep not found at $exe"; exit 2 }
& $exe @args
exit $LASTEXITCODE
