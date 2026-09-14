[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$python = 'C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw "Bundled Python runtime is unavailable: $python"
}

Push-Location $repoRoot
try {
    & $python -m CODE.research.build_project_data_inventory
    & $python -m CODE.research.project_data_audit --dependencies 'DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv' --sources 'DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv' --output-dir 'DATA/derived/project_data_audit' --full
    & $python -m CODE.research.project_data_audit_report --dependencies 'DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv' --json-output 'RESULTS/PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_20260914.json' --markdown-output 'RESULTS/PROJECT_WIDE_FORWARD_PIT_HISTORICAL_RECONSTRUCTION_AUDIT_20260914.md'
}
finally {
    Pop-Location
}
