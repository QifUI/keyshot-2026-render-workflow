param(
    [Parameter(Mandatory = $false)]
    [string]$Config = ".\configs\render_jobs.json",

    [Parameter(Mandatory = $false)]
    [string]$KeyShotExe = $env:KEYSHOT_HEADLESS_EXE
)

$ErrorActionPreference = "Stop"

function Find-KeyShotHeadless {
    param([string]$ExplicitPath)

    if ($ExplicitPath -and (Test-Path $ExplicitPath)) {
        return (Resolve-Path $ExplicitPath).Path
    }

    $candidates = @(
        "C:\Program Files\KeyShot Studio\bin\keyshot_headless.exe",
        "C:\Program Files\KeyShot Studio 2026\bin\keyshot_headless.exe",
        "C:\Program Files\KeyShot15\bin\keyshot_headless.exe",
        "$env:LOCALAPPDATA\KeyShot Studio\bin\keyshot_headless.exe"
    )

    foreach ($p in $candidates) {
        if (Test-Path $p) {
            return (Resolve-Path $p).Path
        }
    }

    throw "Could not locate keyshot_headless.exe. Set KEYSHOT_HEADLESS_EXE or pass -KeyShotExe."
}

$exe = Find-KeyShotHeadless -ExplicitPath $KeyShotExe
$repoRoot = Split-Path -Parent $PSScriptRoot
$scriptPath = Join-Path $PSScriptRoot "batch_render_headless.py"
$resolvedConfig = (Resolve-Path $Config).Path

Write-Host "[INFO] KeyShot Headless: $exe"
Write-Host "[INFO] Render Manifest : $resolvedConfig"

$env:KS_BATCH_CONFIG = $resolvedConfig
& $exe -script $scriptPath
if ($LASTEXITCODE -ne 0) {
    throw "KeyShot headless exited with code $LASTEXITCODE"
}
Write-Host "[OK] Batch render completed."
