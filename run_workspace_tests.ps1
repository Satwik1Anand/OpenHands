param(
    [string]$WorkspacePath = ""
)

$ErrorActionPreference = "Stop"

$repoRoot = "D:\autonomous-dev-agent"
$workspaceRoot = Join-Path $repoRoot "workspace"
$pythonExe = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $pythonExe)) {
    throw "Python executable not found at $pythonExe"
}

if ([string]::IsNullOrWhiteSpace($WorkspacePath)) {
    $candidates = Get-ChildItem -Path $workspaceRoot -Directory -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -like "demo_openHands*" } |
        Sort-Object LastWriteTime -Descending

    if (-not $candidates -or $candidates.Count -eq 0) {
        throw "No demo_openHands workspace found under $workspaceRoot"
    }

    $WorkspacePath = $candidates[0].FullName
}

if (-not (Test-Path $WorkspacePath)) {
    throw "Workspace path not found: $WorkspacePath"
}

Write-Host "Using Python: $pythonExe"
Write-Host "Workspace: $WorkspacePath"

Push-Location $WorkspacePath
try {
    $env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
    $env:PYTHONNOUSERSITE = "1"
    $env:PYTHONPATH = $WorkspacePath

    & $pythonExe -m pytest -v --tb=short --rootdir=. --confcutdir=.
    $exitCode = $LASTEXITCODE

    if ($exitCode -ne 0) {
        throw "Pytest failed with exit code $exitCode"
    }

    Write-Host "Workspace tests passed." -ForegroundColor Green
}
finally {
    Remove-Item Env:PYTEST_DISABLE_PLUGIN_AUTOLOAD -ErrorAction SilentlyContinue
    Remove-Item Env:PYTHONNOUSERSITE -ErrorAction SilentlyContinue
    Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
    Pop-Location
}
