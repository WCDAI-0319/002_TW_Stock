param(
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][ValidateSet("COMPLETE", "BLOCKED", "FAILED")][string]$Status,
    [Parameter(Mandatory = $true)][string]$InputBlob,
    [string]$BlockerEvidence,
    [string]$RepoPath,
    [switch]$TestMode
)

if (-not $RepoPath) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path }
Set-Location $RepoPath
$branch = "gpt-dispatch"
function Resolve-PythonExecutable {
    $candidates = @()
    $command = Get-Command python -ErrorAction SilentlyContinue
    if ($command) { $candidates += $command.Source }
    $localPython = Join-Path $env:LOCALAPPDATA "Programs\Python"
    if (Test-Path -LiteralPath $localPython) {
        $candidates += @(Get-ChildItem -LiteralPath $localPython -Recurse -Filter python.exe -File -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
    }
    foreach ($candidate in @($candidates | Select-Object -Unique)) {
        & $candidate --version *> $null
        if ($LASTEXITCODE -eq 0) { return $candidate }
    }
    throw "foundation integrity requires a working Python executable"
}
if ($Status -ne "COMPLETE") {
    if ([string]::IsNullOrWhiteSpace($BlockerEvidence) -or -not (Test-Path -LiteralPath (Join-Path $RepoPath $BlockerEvidence))) { throw "BLOCKED ACK requires an existing blocker evidence package on main" }
    $tracked = (git ls-tree -r --name-only HEAD -- $BlockerEvidence)
    if ([string]::IsNullOrWhiteSpace($tracked)) { throw "BLOCKED ACK evidence must be committed in the current main checkpoint" }
    $evidence = Get-Content -LiteralPath (Join-Path $RepoPath $BlockerEvidence) -Raw
    if ($evidence -notmatch [regex]::Escape($TaskId) -or $evidence -notmatch $Status) { throw "$Status ACK evidence must name task and terminal status" }
}
git fetch origin $branch
$remoteBlob = (git rev-parse "origin/$branch`:CENTRAL/CODEX_INPUT.md").Trim()
if ($remoteBlob -ne $InputBlob) { throw "dispatch input blob mismatch" }
$input = git show "origin/$branch`:CENTRAL/CODEX_INPUT.md"
if (($input | Select-String "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1) { throw "dispatch task mismatch" }
if (($input | Select-String '^status:\s*READY$').Count -ne 1) { throw "dispatch is no longer READY" }
$remoteState = git show "origin/$branch`:CENTRAL/CODEX_JOB_STATE.md"
if (($remoteState | Select-String "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1) { throw "dispatch state task mismatch" }
if (($remoteState | Select-String '^status:\s*RUNNING$').Count -ne 1) { throw "dispatch is not RUNNING" }
if ($Status -eq "COMPLETE" -and -not $TestMode) {
    $baseMatch = @($remoteState | Select-String '^running_main_base:\s*(.+)$')
    if ($baseMatch.Count -ne 1) { throw "terminal COMPLETE requires running_main_base" }
    $changed = @(git diff --name-only "$($baseMatch[0].Matches[0].Groups[1].Value.Trim())..HEAD")
    $sensitive = @($changed | Where-Object {
        $_ -in @('README.md','CENTRAL/CURRENT_STATUS.md','CENTRAL/ROADMAP.md','CENTRAL/WORKSPACE_POLICY.md','DATA/DATA_CATALOG.md','DATA/SOURCE_MANIFEST.md','DATA/PROJECT_DATA_TRUST_POLICY.md','DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv','MODEL/LATEST_MODEL.md','MODEL/MODULE_CONTRACTS.md','MODEL/JOB1_RESEARCH_FREEZE.yaml','MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml') -or $_.StartsWith('MODEL/TW_G/')
    })
    if ($sensitive.Count -gt 0) {
        if ('DATA/FOUNDATION_REFERENCE_MANIFEST.csv' -notin $changed) { throw "foundation-sensitive owners changed without foundation manifest sync" }
        if ('DATA/FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST.csv' -notin $changed) { throw "foundation-sensitive owners changed without compatibility/promotion manifest sync" }
        $audit = Join-Path $PSScriptRoot 'foundation_integrity_audit.py'
        if (-not (Test-Path -LiteralPath $audit -PathType Leaf)) { throw "foundation integrity validator missing" }
        $python = Resolve-PythonExecutable
        $output = (& $python $audit --repo $RepoPath --mode terminal --json 2>&1 | Out-String).Trim()
        if ($LASTEXITCODE -ne 0) { throw "foundation integrity terminal gate failed: $output" }
    }
    git fetch origin main
    if ($LASTEXITCODE -ne 0) { throw "terminal COMPLETE requires fetching origin/main for remote CI verification" }
    $head = (git rev-parse HEAD).Trim()
    $remoteMain = (git rev-parse origin/main).Trim()
    if ($head -ne $remoteMain) { throw "terminal COMPLETE requires the exact main HEAD to be pushed before remote CI verification" }
    $remoteAudit = Join-Path $PSScriptRoot 'remote_governance_verification.py'
    if (-not (Test-Path -LiteralPath $remoteAudit -PathType Leaf)) { throw "remote governance verification tool missing" }
    $python = Resolve-PythonExecutable
    $remoteOutput = (& $python $remoteAudit --sha $head --branch main --workflow governance.yml --json 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw "terminal COMPLETE requires an exact successful remote governance workflow: $remoteOutput" }
}
$work = Join-Path "C:\cw" ([guid]::NewGuid().ToString("N").Substring(0, 8))
git worktree add --detach $work "origin/$branch" | Out-Null
try {
    $inputPath = Join-Path $work "CENTRAL/CODEX_INPUT.md"
    $statePath = Join-Path $work "CENTRAL/CODEX_JOB_STATE.md"
    $updatedInput = @((Get-Content $inputPath) -replace '^status:\s*READY$', "status: $Status")
    $updatedState = @((Get-Content $statePath | Where-Object { $_ -notmatch '^executor_status:\s*' -and $_ -notmatch '^executor_note:\s*' -and $_ -notmatch '^running_main_base:\s*' -and $_ -notmatch '^running_input_blob:\s*' }) -replace '^status:\s*RUNNING$', "status: $Status")
    [System.IO.File]::WriteAllLines($inputPath, [string[]]$updatedInput, (New-Object System.Text.UTF8Encoding($false)))
    [System.IO.File]::WriteAllLines($statePath, [string[]]$updatedState, (New-Object System.Text.UTF8Encoding($false)))
    $ingressMatch = @($input | Select-String '^ingress:\s*(.+)$')
    $ingress = if ($ingressMatch.Count -eq 1) { $ingressMatch[0].Matches[0].Groups[1].Value.Trim() } else { "" }
    $pathsToStage = @("CENTRAL/CODEX_INPUT.md", "CENTRAL/CODEX_JOB_STATE.md")
    if ($ingress) {
        $ingressPath = Join-Path $work $ingress
        if (-not (Test-Path -LiteralPath $ingressPath -PathType Leaf)) { throw "declared dispatch ingress is missing during ACK" }
        Remove-Item -LiteralPath $ingressPath -Force
        $pathsToStage += $ingress
    }
    $manifestPath = Join-Path $work "TEMPORARY/MANIFEST.csv"
    if (Test-Path -LiteralPath $manifestPath) {
        $entries = @(Import-Csv -LiteralPath $manifestPath)
        foreach ($entry in $entries) {
            if ($entry.task_id -eq $TaskId -and $entry.status -eq "TEMPORARY") {
                $entry.status = "SUPERSEDED"
            }
        }
        $csv = @($entries | ConvertTo-Csv -NoTypeInformation)
        [System.IO.File]::WriteAllLines(
            $manifestPath,
            [string[]]$csv,
            (New-Object System.Text.UTF8Encoding($false))
        )
    }
    if (Test-Path -LiteralPath $manifestPath -PathType Leaf) { $pathsToStage += "TEMPORARY/MANIFEST.csv" }
    git -C $work add -- $pathsToStage
    if ($LASTEXITCODE -ne 0) { throw "ACK staging failed" }
    git -C $work commit -m "ack dispatch $TaskId $Status"
    if ($LASTEXITCODE -ne 0) { throw "ACK commit failed" }
    git -C $work push origin "HEAD:refs/heads/$branch"
    if ($LASTEXITCODE -ne 0) { throw "ACK push failed" }
} finally {
    git worktree remove --force $work 2>$null
}
