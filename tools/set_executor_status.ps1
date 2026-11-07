param(
    [Parameter(Mandatory = $true)][ValidateSet("INTERRUPT", "PENDING", "CONTINUE", "RETRY_ACCOUNTING", "PLAN_ACCOUNTING")][string]$Action,
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][string]$InputBlob,
    [string]$Reason,
    [string]$CheckpointSha,
    [string]$RepoPath,
    [string]$ExpectedDispatchHead,
    [string]$ExpectedThreadId,
    [string]$ExpectedMainBase,
    [string]$RetryPayloadPath,
    [string]$PendingDecisionPath,
    [string]$PlanPayloadPath,
    [switch]$PassThru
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

function Invoke-CheckedGit {
    $output = & git @args
    if ($LASTEXITCODE -ne 0) { throw "executor activity native git failed: $($args -join ' ')" }
    $output
}
. (Join-Path $PSScriptRoot 'exact_git_push.ps1')
$branch = "gpt-dispatch"
Invoke-CheckedGit fetch origin $branch
$validatedDispatchHead = (Invoke-CheckedGit rev-parse "origin/$branch").Trim()
if ($ExpectedDispatchHead -or $ExpectedThreadId -or $ExpectedMainBase) {
    if (-not $ExpectedDispatchHead -or -not $ExpectedThreadId -or -not $ExpectedMainBase) { throw 'executor activity expected ownership must be complete' }
    if ($validatedDispatchHead -cne $ExpectedDispatchHead) { throw 'executor activity expected transaction changed' }
}
$remoteBlob = (Invoke-CheckedGit rev-parse "origin/$branch`:CENTRAL/CODEX_INPUT.md").Trim()
if ($remoteBlob -cne $InputBlob) { throw "dispatch input blob mismatch" }
$input = Invoke-CheckedGit show "origin/$branch`:CENTRAL/CODEX_INPUT.md"
$state = Invoke-CheckedGit show "origin/$branch`:CENTRAL/CODEX_JOB_STATE.md"
if (@($state | Select-String -CaseSensitive "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1 -or
    @($state | Select-String "^running_input_blob:\s*$InputBlob$").Count -ne 1) { throw 'executor activity exact RUNNING task/input mismatch' }
$ownedThread = @($state | Select-String '^executor_thread_id:\s*(.+)$')
if ($ownedThread.Count -ne 1 -or @($input | Where-Object { $_ -ceq $ownedThread[0].Line }).Count -ne 1) { throw 'executor activity original thread mismatch' }
if (($input | Select-String -CaseSensitive "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1) { throw "dispatch task mismatch" }
if (($input | Select-String '^status:\s*READY$').Count -ne 1 -or ($state | Select-String '^status:\s*RUNNING$').Count -ne 1) { throw "dispatch is not an active RUNNING task" }
$ownedBase = @($state | Select-String '^running_main_base:\s*([0-9a-f]{40})$')
if ($ownedBase.Count -ne 1 -or (Invoke-CheckedGit rev-parse "origin/$branch").Trim() -ne $validatedDispatchHead) { throw 'executor activity checked transaction/base changed' }
foreach ($key in @('execution_checkout','target_repo','dispatch_base_commit')) {
    $rows = @($input | Select-String -CaseSensitive ("^"+[regex]::Escape($key)+":\s*(.+)$"))
    if ($rows.Count -ne 1 -or @($state | Where-Object { $_ -ceq $rows[0].Line }).Count -ne 1) { throw "executor activity exact ownership mismatch: $key" }
    if ($key -ceq 'dispatch_base_commit' -and $rows[0].Matches[0].Groups[1].Value.Trim() -cne $ownedBase[0].Matches[0].Groups[1].Value.Trim()) { throw 'executor activity exact base mismatch' }
    if ($key -ceq 'execution_checkout') { $actualCheckout = $rows[0].Matches[0].Groups[1].Value.Trim() }
    if ($key -ceq 'target_repo') { $actualTarget = $rows[0].Matches[0].Groups[1].Value.Trim() }
}
$identityPython = Get-Command python -ErrorAction Stop
& $identityPython.Source -B (Join-Path $PSScriptRoot 'execution_readiness.py') --repo $RepoPath --checkout $actualCheckout --target-repo $actualTarget --identity-only | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'executor activity actual caller checkout/origin mismatch' }
if ($ExpectedDispatchHead) {
    foreach ($line in @("executor_thread_id: $ExpectedThreadId", "running_main_base: $ExpectedMainBase")) {
        if (@($state | Where-Object { $_ -ceq $line }).Count -ne 1) { throw 'executor activity caller ownership mismatch' }
    }
    foreach ($line in @("executor_thread_id: $ExpectedThreadId", "dispatch_base_commit: $ExpectedMainBase")) {
        if (@($input | Where-Object { $_ -ceq $line }).Count -ne 1) { throw 'executor activity caller input ownership mismatch' }
    }
}
$current = @($state | Select-String '^executor_status:\s*(ACTIVE|INTERRUPTED|PENDING)$')
$currentValue = if ($current.Count -eq 1) { $current[0].Matches[0].Groups[1].Value } else { "ACTIVE" }
if ($Action -eq 'RETRY_ACCOUNTING') {
    if ($currentValue -cne 'ACTIVE' -or -not $ExpectedDispatchHead -or -not $RetryPayloadPath) { throw 'retry accounting requires exact owned ACTIVE transaction and payload' }
    $retryCandidateText = Get-Content -LiteralPath $RetryPayloadPath -Raw -Encoding UTF8
    $retryCandidate = $retryCandidateText | ConvertFrom-Json
    if ($retryCandidate.binding.task_id -cne $TaskId -or $retryCandidate.binding.input_blob -cne $InputBlob -or $retryCandidate.binding.base -cne $ExpectedMainBase) { throw 'retry accounting exact task/input/base mismatch' }
}
if ($Action -eq 'PLAN_ACCOUNTING') {
    if ($currentValue -cne 'ACTIVE' -or -not $ExpectedDispatchHead -or -not $PlanPayloadPath) { throw 'plan accounting requires exact owned ACTIVE transaction and payload' }
    $planCandidateText = Get-Content -LiteralPath $PlanPayloadPath -Raw -Encoding UTF8
    $planCandidate = $planCandidateText | ConvertFrom-Json
    if ($planCandidate.binding.task_id -cne $TaskId -or $planCandidate.binding.input_blob -cne $InputBlob -or $planCandidate.binding.base_commit -cne $ExpectedMainBase -or $planCandidate.binding.executor_thread_id -cne $ExpectedThreadId) { throw 'plan accounting exact task/input/base/thread mismatch' }
}
if ($Action -eq "PENDING" -and $currentValue -notin @("ACTIVE", "INTERRUPTED")) { throw "executor is not at a user-decision boundary" }
if ($PendingDecisionPath) {
    if ($Action -cne 'PENDING') { throw 'a pending proposal cannot be supplied as continuation approval' }
    & $identityPython.Source -B (Join-Path $PSScriptRoot 'job_controller.py') validate-pending-request --request $PendingDecisionPath --task $TaskId --input-blob $InputBlob --base $ownedBase[0].Matches[0].Groups[1].Value | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'pending reserved proposal failed exact validation' }
    $pendingDecisionPayload = [Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $PendingDecisionPath).Path))
}
if ($Action -eq "INTERRUPT" -and $currentValue -notin @("ACTIVE","INTERRUPTED")) { throw "executor is not interruptible" }
if ($Action -eq "CONTINUE" -and $currentValue -notin @("PENDING","INTERRUPTED")) { throw "executor is not resumable" }
if ($Action -in @("PENDING", "INTERRUPT") -and [string]::IsNullOrWhiteSpace($Reason)) { throw "$Action requires an exact yield reason" }
if ($Action -eq "INTERRUPT") {
    Invoke-CheckedGit fetch origin main
    $remoteMain = (Invoke-CheckedGit rev-parse origin/main).Trim()
    if ([string]::IsNullOrWhiteSpace($CheckpointSha)) { $CheckpointSha = $remoteMain }
    if ($CheckpointSha -ne $remoteMain) { throw "INTERRUPT checkpoint must equal latest origin/main SHA" }
}
if ($Action -eq "CONTINUE") {
    Invoke-CheckedGit fetch origin main
    $CheckpointSha = (Invoke-CheckedGit rev-parse origin/main).Trim()
}
$next = switch ($Action) {
    "PENDING" { "PENDING" }
    "CONTINUE" { "ACTIVE" }
    "INTERRUPT" { "INTERRUPTED" }
    "RETRY_ACCOUNTING" { "ACTIVE" }
    "PLAN_ACCOUNTING" { "ACTIVE" }
}
$note = if ($Action -eq "CONTINUE") { "executor resumed and continues in the current control flow" } else { ($Reason -replace '[\r\n]+', ' ').Trim() }
if ($Action -eq 'CONTINUE' -and @($state | Select-String '^pending_decision_b64:').Count) {
    $note += '; pending reserved proposal retained; continuation does not approve the reserved action'
}
$workRoot = Join-Path ([System.IO.Path]::GetTempPath()) "tw-stock-dispatch-worktrees"
New-Item -ItemType Directory -Force -Path $workRoot | Out-Null
$work = Join-Path $workRoot ([guid]::NewGuid().ToString("N").Substring(0, 8))
Invoke-CheckedGit worktree add --detach $work $validatedDispatchHead | Out-Null
try {
    if ((Invoke-CheckedGit -C $work rev-parse HEAD).Trim() -ne $validatedDispatchHead -or
        (Invoke-CheckedGit -C $work rev-parse 'HEAD:CENTRAL/CODEX_INPUT.md').Trim() -ne $InputBlob) { throw 'executor activity pinned input changed' }
    $statePath = Join-Path $work "CENTRAL/CODEX_JOB_STATE.md"
    $workState = @(Get-Content -LiteralPath $statePath)
    foreach ($line in @('status: RUNNING', "task_id: $TaskId", "running_input_blob: $InputBlob", $ownedThread[0].Line, $ownedBase[0].Line)) {
        if (@($workState | Where-Object { $_ -ceq $line }).Count -ne 1) { throw 'executor activity pinned ownership mismatch' }
    }
    if ($Action -eq 'PLAN_ACCOUNTING') {
        $planRelative = "TEMPORARY/$TaskId/execution-plan.json"
        $oldPlanRows = @($workState | Select-String '^execution_plan_path:\s*(.+)$')
        if ($oldPlanRows.Count -gt 1 -or ($oldPlanRows.Count -eq 1 -and $oldPlanRows[0].Matches[0].Groups[1].Value -cne $planRelative)) { throw 'ambiguous or noncanonical active plan owner' }
        $planBefore = Join-Path $work 'plan-before.json'
        $planInput = Join-Path $work 'plan-input.md'
        $planState = Join-Path $work 'plan-state.md'
        $planArgs = @()
        if ($oldPlanRows.Count -eq 1) {
            $previousPlan = (Invoke-CheckedGit -C $work show "HEAD`:$planRelative") -join "`n"
            [IO.File]::WriteAllText($planBefore, $previousPlan, (New-Object Text.UTF8Encoding($false)))
            $planArgs += @('--previous-plan', $planBefore)
        }
        [IO.File]::WriteAllText($planInput, ($input -join "`n"), (New-Object Text.UTF8Encoding($false)))
        [IO.File]::WriteAllText($planState, ($workState -join "`n"), (New-Object Text.UTF8Encoding($false)))
        & $identityPython.Source -B (Join-Path $PSScriptRoot 'execution_planner.py') validate-publication --repo $RepoPath --plan $PlanPayloadPath --input $planInput --state $planState @planArgs | Out-Null
        if ($LASTEXITCODE -ne 0) { throw 'plan publication transition failed closed' }
        $canonicalPlan = Join-Path $work $planRelative
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $canonicalPlan) | Out-Null
        [IO.File]::WriteAllText($canonicalPlan, $planCandidateText, (New-Object Text.UTF8Encoding($false)))
        Invoke-CheckedGit -C $work add -- $planRelative
        $planBlob = (Invoke-CheckedGit -C $work rev-parse ":$planRelative").Trim()
        $planLines = @($workState | Where-Object { $_ -notmatch '^execution_plan_(path|blob|version|sha256):\s*' })
        $planLines += @("execution_plan_path: $planRelative", "execution_plan_blob: $planBlob", "execution_plan_version: $($planCandidate.version)", "execution_plan_sha256: $($planCandidate.plan_sha256)")
        [IO.File]::WriteAllLines($statePath, [string[]]$planLines, (New-Object Text.UTF8Encoding($false)))
        Remove-Item -LiteralPath $planInput, $planState -ErrorAction Stop
        if (Test-Path -LiteralPath $planBefore) { Remove-Item -LiteralPath $planBefore -ErrorAction Stop }
    } elseif ($Action -eq 'RETRY_ACCOUNTING') {
        $priorRows = @($workState | Select-String '^retry_accounting_b64:\s*(.+)$')
        if ($priorRows.Count -gt 1) { throw 'ambiguous retry accounting owner' }
        $priorText = if ($priorRows.Count -eq 1) { [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($priorRows[0].Matches[0].Groups[1].Value)) } else { 'null' }
        $beforeRetry = Join-Path $work 'retry-before.json'
        $afterRetry = Join-Path $work 'retry-after.json'
        $ingressRetry = Join-Path $work 'retry-ingress.md'
        [IO.File]::WriteAllText($beforeRetry, $priorText, (New-Object Text.UTF8Encoding($false)))
        [IO.File]::WriteAllText($afterRetry, $retryCandidateText, (New-Object Text.UTF8Encoding($false)))
        $ingressRows = @($input | Select-String '^ingress:\s*(.+)$')
        if ($ingressRows.Count -ne 1) { throw 'retry accounting ingress missing' }
        $ingressRef = $ingressRows[0].Matches[0].Groups[1].Value.Trim()
        $ingressBlob = (Invoke-CheckedGit -C $work rev-parse "HEAD`:$ingressRef").Trim()
        if ($retryCandidate.binding.ingress_blob -cne $ingressBlob) { throw 'retry accounting authoritative ingress mismatch' }
        [IO.File]::WriteAllText($ingressRetry, ((Invoke-CheckedGit -C $work show $ingressBlob) -join "`n"), (New-Object Text.UTF8Encoding($false)))
        & $identityPython.Source -B (Join-Path $PSScriptRoot 'retry_guard.py') --before $beforeRetry --after $afterRetry --repo $RepoPath --ingress $ingressRetry | Out-Null
        if ($LASTEXITCODE -ne 0) { throw 'retry accounting transition failed closed' }
        $retryPayload = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($retryCandidateText))
        $updatedRetry = @($workState | Where-Object { $_ -notmatch '^retry_accounting_b64:\s*' }) + @("retry_accounting_b64: $retryPayload")
        [IO.File]::WriteAllLines($statePath, [string[]]$updatedRetry, (New-Object Text.UTF8Encoding($false)))
    } else {
    $lines = @(Get-Content $statePath | Where-Object { $_ -notmatch '^executor_status:\s*' -and $_ -notmatch '^executor_note:\s*' -and $_ -notmatch '^executor_checkpoint:\s*' })
    if ($pendingDecisionPayload) { $lines = @($lines | Where-Object { $_ -notmatch '^pending_decision_b64:\s*' }) }
    $updated = @()
    foreach ($line in $lines) {
        $updated += $line
        if ($line -match '^status:\s*RUNNING$') {
            $updated += "executor_status: $next"
            if ($note) { $updated += "executor_note: $note" }
            if ($Action -in @("INTERRUPT","CONTINUE")) { $updated += "executor_checkpoint: $CheckpointSha" }
            if ($pendingDecisionPayload) { $updated += "pending_decision_b64: $pendingDecisionPayload" }
        }
    }
    [System.IO.File]::WriteAllLines($statePath, [string[]]$updated, (New-Object System.Text.UTF8Encoding($false)))
    }
    Invoke-CheckedGit -C $work add CENTRAL/CODEX_JOB_STATE.md
    Invoke-CheckedGit -C $work commit -m "set executor $TaskId $next" | Out-Null
    $expectedActivityHead = (Invoke-CheckedGit -C $work rev-parse HEAD).Trim()
    if ((Invoke-CheckedGit -C $work rev-parse "$expectedActivityHead^" ).Trim() -ne $validatedDispatchHead) { throw 'executor activity parent mismatch' }
    Invoke-ExactGitPush $work $expectedActivityHead $validatedDispatchHead "refs/heads/$branch"
    Invoke-CheckedGit fetch origin $branch
    if ((Invoke-CheckedGit rev-parse "origin/$branch").Trim() -ne $expectedActivityHead -or
        (Invoke-CheckedGit rev-parse "origin/$branch`:CENTRAL/CODEX_INPUT.md").Trim() -ne $InputBlob) { throw 'executor activity durable transaction/input moved' }
    $durable = @(Invoke-CheckedGit show "origin/$branch`:CENTRAL/CODEX_JOB_STATE.md")
    foreach ($line in @("status: RUNNING", "task_id: $TaskId", "running_input_blob: $InputBlob", "executor_status: $next", $ownedThread[0].Line, $ownedBase[0].Line)) {
        if (@($durable | Where-Object { $_ -ceq $line }).Count -ne 1) { throw 'executor activity durable ownership mismatch' }
    }
    if ($Action -eq 'RETRY_ACCOUNTING' -and @($durable | Where-Object { $_ -ceq "retry_accounting_b64: $retryPayload" }).Count -ne 1) { throw 'retry accounting durable journal unconfirmed' }
    if ($Action -eq 'PLAN_ACCOUNTING') {
        foreach ($row in @("execution_plan_path: $planRelative", "execution_plan_blob: $planBlob", "execution_plan_version: $($planCandidate.version)", "execution_plan_sha256: $($planCandidate.plan_sha256)")) {
            if (@($durable | Where-Object { $_ -ceq $row }).Count -ne 1) { throw 'plan accounting durable owner unconfirmed' }
        }
        if ((Invoke-CheckedGit rev-parse "origin/$branch`:$planRelative").Trim() -cne $planBlob) { throw 'plan accounting durable artifact identity moved' }
    }
    if ($pendingDecisionPayload -and @($durable | Where-Object { $_ -ceq "pending_decision_b64: $pendingDecisionPayload" }).Count -ne 1) { throw 'pending proposal durable record unconfirmed' }
    if ($Action -eq 'RETRY_ACCOUNTING') {
        Remove-Item -LiteralPath $beforeRetry, $afterRetry, $ingressRetry -ErrorAction Stop
    }
    Invoke-CheckedGit worktree remove $work | Out-Null
} catch {
    throw "executor activity failed; preserve owned recovery worktree $work : $($_.Exception.Message)"
}
if ($PassThru) {
    [pscustomobject]@{verified=$true; dispatch_head=$expectedActivityHead; executor_status=$next; checkpoint=$CheckpointSha; task_id=$TaskId; input_blob=$InputBlob; base=$ownedBase[0].Matches[0].Groups[1].Value; executor_thread_id=$ownedThread[0].Matches[0].Groups[1].Value; reserved_action_approved=$false}
}
