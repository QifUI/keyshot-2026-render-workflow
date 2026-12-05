$ErrorActionPreference = "Continue"

Write-Host "=== Antigravity + KeyShot 2026 Environment Check ==="

# 1. Node.js check
$nodeCmd = Get-Command node -ErrorAction SilentlyContinue
if ($nodeCmd) {
    $nodeVer = & node -v
    Write-Host "[OK] Node.js found: $nodeVer (keyshot-mcp requires v20+)"
} else {
    Write-Host "[MISSING] Node.js not found. Install Node.js 20+ for keyshot-mcp."
}

# 2. KeyShot headless executable check
$candidates = @(
    $env:KEYSHOT_HEADLESS_EXE,
    "C:\Program Files\KeyShot Studio\bin\keyshot_headless.exe",
    "C:\Program Files\KeyShot Studio 2026\bin\keyshot_headless.exe",
    "C:\Program Files\KeyShot15\bin\keyshot_headless.exe"
) | Where-Object { $_ }

$foundExe = $null
foreach ($p in $candidates) {
    if (Test-Path $p) {
        $foundExe = (Resolve-Path $p).Path
        break
    }
}

if ($foundExe) {
    Write-Host "[OK] keyshot_headless.exe found: $foundExe"
    Write-Host "     Use this exact path for KEYSHOT_HEADLESS_EXE in Antigravity MCP config."
} else {
    Write-Host "[MISSING] keyshot_headless.exe not found in default paths."
    Write-Host "          Install official KeyShot Studio 2026 and set KEYSHOT_HEADLESS_EXE."
}

# 3. npx check
$npxCmd = Get-Command npx -ErrorAction SilentlyContinue
if ($npxCmd) {
    Write-Host "[OK] npx available: $($npxCmd.Source)"
} else {
    Write-Host "[MISSING] npx not found."
}
