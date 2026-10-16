param([int]$Port = 8765)
$ErrorActionPreference = 'Stop'
$contextLabRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $contextLabRoot
Write-Host "Starting Context Lab at http://127.0.0.1:$Port"
Write-Host 'Leave this terminal open. Press Ctrl+C to stop.'
python -m experiments.dependency_memory.inspectable_repair serve --port $Port
exit $LASTEXITCODE
