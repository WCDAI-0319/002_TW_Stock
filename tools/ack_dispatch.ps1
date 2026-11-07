param(
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][ValidateSet("COMPLETE", "BLOCKED", "FAILED")][string]$Status,
    [Parameter(Mandatory = $true)][string]$InputBlob,
    [string]$BlockerEvidence,
    [string]$RepoPath,
    [switch]$TestMode
)

if (-not $RepoPath) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path }
Set-Location -LiteralPath $RepoPath

$nativeMainState = Join-Path $RepoPath 'CENTRAL/CODEX_JOB_STATE.md'
if ((Test-Path -LiteralPath $nativeMainState -PathType Leaf) -and
    (Select-String -LiteralPath $nativeMainState -Pattern '^(status: CUTOVER_STAGED$|input_blob_sha:|writer_thread_id:)' -Quiet)) {
    if ($TaskId -cne 'GOV-003-FULL-CUTOVER-RESTART-20261107' -or
        -not (Select-String -LiteralPath $nativeMainState -Pattern '^status: CUTOVER_STAGED$' -Quiet)) {
        throw 'MAIN_ONLY_DISPATCH_REQUIRED'
    }
}

. (Join-Path $PSScriptRoot 'exact_git_push.ps1')
$branch = "gpt-dispatch"
function Resolve-PythonExecutable {
    $candidates = @()
    $command = Get-Command python -ErrorAction SilentlyContinue
    if ($command) { $candidates += $command.Source }
    $bundledPython = Join-Path $env:USERPROFILE ".cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
    if (Test-Path -LiteralPath $bundledPython -PathType Leaf) { $candidates += $bundledPython }
    $localPython = Join-Path $env:LOCALAPPDATA "Programs\Python"
    if (Test-Path -LiteralPath $localPython) {
        $candidates += @(Get-ChildItem -LiteralPath $localPython -Recurse -Filter python.exe -File -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
    }
    foreach ($candidate in @($candidates | Select-Object -Unique)) {
        try {
            $global:LASTEXITCODE = 1
            & $candidate --version *> $null
            if ($? -and $LASTEXITCODE -eq 0) { return $candidate }
        } catch { continue }
    }
    throw "foundation integrity requires a working Python executable"
}
if ($Status -ne "COMPLETE") {
    if ([string]::IsNullOrWhiteSpace($BlockerEvidence) -or -not (Test-Path -LiteralPath (Join-Path $RepoPath $BlockerEvidence))) { throw "BLOCKED ACK requires an existing blocker evidence package on main" }
    $tracked = (Invoke-PublicationGit ls-tree -r --name-only HEAD -- $BlockerEvidence)
    if ([string]::IsNullOrWhiteSpace($tracked)) { throw "BLOCKED ACK evidence must be committed in the current main checkpoint" }
    $evidence = Get-Content -LiteralPath (Join-Path $RepoPath $BlockerEvidence) -Raw
    if ($evidence -notmatch [regex]::Escape($TaskId) -or $evidence -notmatch $Status) { throw "$Status ACK evidence must name task and terminal status" }
}
Invoke-PublicationGit fetch origin $branch
$validatedDispatchHead = (Invoke-PublicationGit rev-parse "origin/$branch").Trim()
$remoteBlob = (Invoke-PublicationGit rev-parse "origin/$branch`:CENTRAL/CODEX_INPUT.md").Trim()
if ($remoteBlob -cne $InputBlob) { throw "dispatch input blob mismatch" }
$input = Invoke-PublicationGit show "origin/$branch`:CENTRAL/CODEX_INPUT.md"
if (($input | Select-String -CaseSensitive "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1) { throw "dispatch task mismatch" }
if (($input | Select-String '^status:\s*READY$').Count -ne 1) { throw "dispatch is no longer READY" }
$executionScopeMatch = @($input | Select-String '^execution_scope:\s*(.+)$')
$executionScope = if ($executionScopeMatch.Count -eq 1) { $executionScopeMatch[0].Matches[0].Groups[1].Value.Trim() } else { 'TASK' }
# Selected Skills own domain blocker/post-check procedures; exact terminal integrity follows.
$remoteState = Invoke-PublicationGit show "origin/$branch`:CENTRAL/CODEX_JOB_STATE.md"
if (($remoteState | Select-String -CaseSensitive "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1) { throw "dispatch state task mismatch" }
if (($remoteState | Select-String '^status:\s*RUNNING$').Count -ne 1) { throw "dispatch is not RUNNING" }
if (-not $TestMode) {
    foreach ($key in @('executor_thread_id','execution_checkout','dispatch_base_commit','target_repo')) {
        $rows = @($input | Select-String -CaseSensitive ("^"+[regex]::Escape($key)+":\s*(.+)$"))
        if ($rows.Count -ne 1 -or @($remoteState | Where-Object { $_ -ceq $rows[0].Line }).Count -ne 1) { throw "ACK exact ownership mismatch: $key" }
    }
    $baseRow = @($input | Select-String '^dispatch_base_commit:\s*(.+)$')[0].Matches[0].Groups[1].Value.Trim()
    foreach ($row in @("running_input_blob: $InputBlob", "running_main_base: $baseRow")) {
        if (@($remoteState | Where-Object { $_ -ceq $row }).Count -ne 1) { throw "ACK exact lock mismatch" }
    }
    $callerCheckout = @($input | Select-String '^execution_checkout:\s*(.+)$')[0].Matches[0].Groups[1].Value.Trim()
    $callerTarget = @($input | Select-String '^target_repo:\s*(.+)$')[0].Matches[0].Groups[1].Value.Trim()
    $python = Resolve-PythonExecutable
    & $python -B (Join-Path $PSScriptRoot 'execution_readiness.py') --repo $RepoPath --checkout $callerCheckout --target-repo $callerTarget --identity-only | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'ACK actual caller checkout/origin mismatch' }
    $committedContract = (Invoke-PublicationGit show HEAD:CENTRAL/ACTIVE_JOB_CONTRACT.json | Out-String) | ConvertFrom-Json
    if ($committedContract.task_id -cne $TaskId -or $committedContract.status -cne $Status) { throw 'ACK committed terminal task/status mismatch' }
    if ($committedContract.terminal_manifest) {
        $terminalPackage = (Invoke-PublicationGit show "HEAD`:$($committedContract.terminal_manifest)" | Out-String) | ConvertFrom-Json
        if ($terminalPackage.terminal_repair_proof) {
            if ($Status -cne 'BLOCKED' -or (Invoke-PublicationGit rev-parse "HEAD`:$($committedContract.terminal_manifest)").Trim() -cne (Invoke-PublicationGit hash-object --path=$($committedContract.terminal_manifest) $committedContract.terminal_manifest).Trim()) { throw 'ACK uncommitted/mismatched terminal repair receipt' }
            & $python -B (Join-Path $PSScriptRoot 'skill_router.py') verify-completion --repo $RepoPath --input (Join-Path $RepoPath 'tools/.runtime/codex/CODEX_INPUT.md') --manifest $committedContract.terminal_manifest --input-blob $InputBlob --status $Status --evidence $BlockerEvidence
            if ($LASTEXITCODE -ne 0) { throw 'ACK exact terminal repair verification failed' }
        }
    }
    if ($committedContract.current_task.intent_schema -ceq 'EXECUTION_INTENT_V1') {
        $committedAuthority = (Invoke-PublicationGit show HEAD:CENTRAL/MAINLINE_AUTHORIZATION.json | Out-String) | ConvertFrom-Json
        if ($null -ne $committedAuthority.active_task_id -or $committedAuthority.mainline_job -cne $committedContract.mainline_job) { throw 'ACK committed current-state ownership mismatch' }
        $syncRows = @($input | Select-String '^terminal_status_sync_token:\s*(.+)$')
        if ($syncRows.Count -ne 1) { throw 'ACK terminal status sync token missing' }
        & (Join-Path $PSScriptRoot 'validate_terminal_current_status.ps1') -RepoPath $RepoPath -Token $syncRows[0].Matches[0].Groups[1].Value.Trim()
        if ($LASTEXITCODE -ne 0) { throw 'ACK terminal current status mismatch' }
        foreach ($path in @('CENTRAL/CURRENT_STATUS.md','CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json')) {
            $committedBlob = (Invoke-PublicationGit rev-parse "HEAD`:$path").Trim()
            $physicalBlob = (Invoke-PublicationGit hash-object --path=$path $path).Trim()
            if ($committedBlob -cne $physicalBlob) { throw "ACK uncommitted terminal truth: $path" }
        }
    }
    Invoke-PublicationGit fetch origin main
    if ($LASTEXITCODE -ne 0) { throw "terminal ACK requires fetching origin/main for remote CI verification" }
    $head = (Invoke-PublicationGit rev-parse HEAD).Trim()
    $remoteMain = (Invoke-PublicationGit rev-parse origin/main).Trim()
    if ($head -ne $remoteMain) { throw "terminal ACK requires the exact main HEAD to be pushed before remote CI verification" }
    $remoteAudit = Join-Path $PSScriptRoot 'remote_governance_verification.py'
    if (-not (Test-Path -LiteralPath $remoteAudit -PathType Leaf)) { throw "remote governance verification tool missing" }
    $python = Resolve-PythonExecutable
    $remoteOutput = (& $python $remoteAudit --sha $head --branch main --workflow governance.yml --json 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw "terminal ACK requires an exact successful remote governance workflow: $remoteOutput" }
}
$workRoot = Join-Path ([System.IO.Path]::GetTempPath()) "tw-stock-dispatch-worktrees"
New-Item -ItemType Directory -Force -Path $workRoot | Out-Null
$work = Join-Path $workRoot ([guid]::NewGuid().ToString("N").Substring(0, 8))
Invoke-PublicationGit worktree add --detach $work $validatedDispatchHead | Out-Null
try {
    $inputPath = Join-Path $work "CENTRAL/CODEX_INPUT.md"
    $statePath = Join-Path $work "CENTRAL/CODEX_JOB_STATE.md"
    $updatedInput = @((Get-Content $inputPath) -replace '^status:\s*READY$', "status: $Status")
    $updatedState = @((Get-Content $statePath | Where-Object { $_ -notmatch '^executor_status:\s*' -and $_ -notmatch '^executor_note:\s*' -and $_ -notmatch '^executor_checkpoint:\s*' -and $_ -notmatch '^running_main_base:\s*' -and $_ -notmatch '^running_input_blob:\s*' }) -replace '^status:\s*RUNNING$', "status: $Status")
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
    Invoke-PublicationGit -C $work add -- $pathsToStage
    if ($LASTEXITCODE -ne 0) { throw "ACK staging failed" }
    Invoke-PublicationGit -C $work commit -m "ack dispatch $TaskId $Status"
    if ($LASTEXITCODE -ne 0) { throw "ACK commit failed" }
    $expectedAckHead = (Invoke-PublicationGit -C $work rev-parse HEAD).Trim()
    Invoke-ExactGitPush $work $expectedAckHead $validatedDispatchHead "refs/heads/$branch"
    Invoke-PublicationGit fetch origin $branch
    if ((Invoke-PublicationGit rev-parse "origin/$branch").Trim() -cne $expectedAckHead) { throw "ACK durable transaction not confirmed" }
    $durableAck = @(Invoke-PublicationGit show "origin/$branch`:CENTRAL/CODEX_JOB_STATE.md")
    foreach ($row in @("task_id: $TaskId", "status: $Status")) {
        if (@($durableAck | Where-Object { $_ -ceq $row }).Count -ne 1) { throw "ACK durable identity not confirmed" }
    }
    Invoke-PublicationGit worktree remove $work | Out-Null
    'ACK_DURABLE:' + $expectedAckHead
} catch {
    throw "ACK failed; preserve owned recovery worktree $work : $($_.Exception.Message)"
}
