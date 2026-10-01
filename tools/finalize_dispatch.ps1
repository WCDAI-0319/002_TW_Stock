param(
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][ValidateSet('COMPLETE', 'BLOCKED', 'FAILED')][string]$Status,
    [Parameter(Mandatory = $true)][string]$Evidence,
    [Parameter(Mandatory = $true)][string]$InputBlob
)

$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $root
. (Join-Path $PSScriptRoot 'exact_git_push.ps1')

function Get-DispatchValue([string[]]$Lines, [string]$Name) {
    $matches = @($Lines | Select-String ("^{0}:\s*(.+)$" -f [regex]::Escape($Name)))
    if ($matches.Count -ne 1) { return '' }
    return $matches[0].Matches[0].Groups[1].Value.Trim()
}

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
    throw "architecture-review state requires a working Python executable"
}

# This is the only final-main-push path: validate all terminal evidence before
# staging or pushing, then verify the exact pushed SHA before ACK.
Invoke-PublicationGit fetch origin main gpt-dispatch
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:control_fetch_failed' }
$expectedMainOld = (Invoke-PublicationGit rev-parse origin/main).Trim()
$validatedDispatchHead = (Invoke-PublicationGit rev-parse origin/gpt-dispatch).Trim()
$dispatchInput = Invoke-PublicationGit show origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:control_read_failed' }
$tokenMatch = @($dispatchInput | Select-String '^terminal_status_sync_token:\s*(.+)$')
$token = if ($tokenMatch.Count -eq 1) { $tokenMatch[0].Matches[0].Groups[1].Value.Trim() } else { '' }
& (Join-Path $PSScriptRoot 'validate_terminal_evidence.ps1') -RepoPath $root -TaskId $TaskId -Status $Status -Evidence $Evidence -TerminalStatusSyncToken $token
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:prepush_validation_failed' }

$executionScope = Get-DispatchValue $dispatchInput 'execution_scope'
if ($Status -eq 'BLOCKED' -and $executionScope -eq 'ROADMAP_JOB') {
    $controller = Join-Path $PSScriptRoot 'job_controller.py'
    if (-not (Test-Path -LiteralPath $controller -PathType Leaf)) { throw 'NOT_TERMINAL:roadmap_job_controller_missing' }
    $python = Resolve-PythonExecutable
    & $python $controller validate-blocker --evidence (Join-Path $root $Evidence) | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:roadmap_job_blocker_evidence_incomplete' }
}

if ((Get-DispatchValue $dispatchInput 'task_id') -cne $TaskId) { throw 'NOT_TERMINAL:task_identity_mismatch' }
$freshInputBlob = (Invoke-PublicationGit rev-parse origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md).Trim()
if ($LASTEXITCODE -ne 0 -or $freshInputBlob -ne $InputBlob) { throw 'NOT_TERMINAL:input_identity_mismatch' }

$skillRouter = Join-Path $PSScriptRoot 'skill_router.py'
$skillRoutingPolicy = Join-Path $root 'CENTRAL/SKILL_ROUTING_POLICY.json'
$architectureReviewState = Join-Path $root 'CENTRAL/ARCHITECTURE_REVIEW_STATE.json'
$runningState = @(Invoke-PublicationGit show origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md)
if ((Get-DispatchValue $runningState 'status') -cne 'RUNNING' -or
    (Get-DispatchValue $runningState 'task_id') -cne $TaskId -or
    (Get-DispatchValue $runningState 'running_input_blob') -cne $InputBlob) { throw 'NOT_TERMINAL:exact_running_identity_mismatch' }
foreach ($key in @('executor_thread_id','execution_checkout','target_repo','dispatch_base_commit')) {
    $owned = Get-DispatchValue $dispatchInput $key
    if (-not $owned -or (Get-DispatchValue $runningState $key) -cne $owned) { throw "NOT_TERMINAL:exact_running_owner_mismatch:$key" }
}
if ((Get-DispatchValue $runningState 'running_main_base') -cne (Get-DispatchValue $dispatchInput 'dispatch_base_commit')) { throw 'NOT_TERMINAL:exact_running_base_mismatch' }

$taskClass = Get-DispatchValue $dispatchInput 'task_class'
$recordedRouteClass = Get-DispatchValue $runningState 'skill_route_class'
$recordedSkillChain = Get-DispatchValue $runningState 'resolved_skill_chain'
$recordedReviewDueReasons = Get-DispatchValue $runningState 'architecture_review_triggers'
$routerTransition = $null
$reviewStateAlreadyBound = $false
function Assert-HandoffReadiness {
    $checkout = Get-DispatchValue $dispatchInput 'execution_checkout'
    $targetRepo = Get-DispatchValue $dispatchInput 'target_repo'
    if (-not $checkout -or -not $targetRepo) { throw 'NOT_TERMINAL:handoff_readiness_identity_missing' }
    $python = Resolve-PythonExecutable
    $stageArguments = @('--allowed-staged-path', 'CENTRAL/ARCHITECTURE_REVIEW_STATE.json')
    $contractPath = Join-Path $root 'CENTRAL/ACTIVE_JOB_CONTRACT.json'
    if (Test-Path -LiteralPath $contractPath -PathType Leaf) {
        $stageContract = Get-Content -LiteralPath $contractPath -Raw | ConvertFrom-Json
        if ($stageContract.task_id -eq $TaskId -and $stageContract.terminal_manifest) { $stageArguments += @('--stage-manifest', $stageContract.terminal_manifest) }
    }
    $readiness = (& $python (Join-Path $PSScriptRoot 'execution_readiness.py') --repo $root --checkout $checkout --target-repo $targetRepo --phase handoff --task-id $TaskId --evidence $Evidence --input-blob $InputBlob @stageArguments 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw "NOT_TERMINAL:handoff_readiness:$readiness" }
}
Assert-HandoffReadiness
if ($taskClass -eq 'architecture_review' -and (Test-Path -LiteralPath $architectureReviewState -PathType Leaf)) {
    try {
        $reviewState = Get-Content -LiteralPath $architectureReviewState -Raw | ConvertFrom-Json
        $reviewStateAlreadyBound = ($reviewState.last_architecture_review_task_id -eq $TaskId -and -not [string]::IsNullOrWhiteSpace([string]$reviewState.last_architecture_review_main_sha))
    } catch {
        throw 'NOT_TERMINAL:architecture_review_state_read_failed'
    }
}
if ((Test-Path -LiteralPath $skillRouter -PathType Leaf) -and (Test-Path -LiteralPath $skillRoutingPolicy -PathType Leaf) -and (Test-Path -LiteralPath $architectureReviewState -PathType Leaf) -and $taskClass) {
    if (-not $recordedRouteClass) { throw 'NOT_TERMINAL:routed_running_state_missing_skill_route_class' }
    if (-not $recordedSkillChain) { throw 'NOT_TERMINAL:routed_running_state_missing_resolved_skill_chain' }
    if ($recordedRouteClass -ne $taskClass) { throw 'NOT_TERMINAL:routed_running_state_route_class_mismatch' }
    if ($taskClass -eq 'architecture_review' -and $Status -eq 'COMPLETE') {
        $reviewPolicy = Get-Content -LiteralPath $skillRoutingPolicy -Raw | ConvertFrom-Json
        $reviewEvidence = Get-Content -LiteralPath (Join-Path $root $Evidence) -Raw
        foreach ($section in @($reviewPolicy.architecture_review.required_result_sections)) {
            if ($reviewEvidence -notmatch [regex]::Escape([string]$section)) { throw "NOT_TERMINAL:architecture_review_evidence_missing_section:$section" }
        }
    }
    $python = Resolve-PythonExecutable
    $dueArguments = @()
    if ($recordedReviewDueReasons) { $dueArguments = @('--due-reasons', $recordedReviewDueReasons) }
    $routerOutput = (& $python $skillRouter terminal --input (Join-Path $root 'tools/.runtime/codex/CODEX_INPUT.md') --policy $skillRoutingPolicy --state $architectureReviewState --status $Status @dueArguments 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw "NOT_TERMINAL:architecture_review_state_update_failed:$routerOutput" }
    $routerTransition = $routerOutput | ConvertFrom-Json
    Invoke-PublicationGit add -- $architectureReviewState
    if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:architecture_review_state_stage_failed' }
}

Invoke-PublicationGit add -- $Evidence
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:evidence_stage_failed' }
Assert-HandoffReadiness
git diff --cached --quiet
if ($LASTEXITCODE -notin @(0,1)) { throw 'NOT_TERMINAL:staged_diff_failed' }
if ($LASTEXITCODE -ne 0) {
    Invoke-PublicationGit commit -m "terminal evidence $TaskId $Status"
    if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:evidence_commit_failed' }
    $literalMain = (Invoke-PublicationGit rev-parse HEAD).Trim()
    Invoke-ExactGitPush $root $literalMain $expectedMainOld 'refs/heads/main'
    $expectedMainOld = $literalMain
    if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:main_push_failed' }
}

if ($routerTransition -and $routerTransition.review_completed -and -not $reviewStateAlreadyBound) {
    $reviewEvidenceSha = (Invoke-PublicationGit rev-parse HEAD).Trim()
    $python = Resolve-PythonExecutable
    $routerOutput = (& $python $skillRouter bind-review-sha --state $architectureReviewState --task-id $TaskId --main-sha $reviewEvidenceSha 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw "NOT_TERMINAL:architecture_review_sha_bind_failed:$routerOutput" }
    Invoke-PublicationGit add -- $architectureReviewState
    if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:architecture_review_sha_stage_failed' }
    git diff --cached --quiet
    if ($LASTEXITCODE -ne 0) {
        Invoke-PublicationGit commit -m "record architecture review state $TaskId"
        if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:architecture_review_sha_commit_failed' }
        $literalMain = (Invoke-PublicationGit rev-parse HEAD).Trim()
        Invoke-ExactGitPush $root $literalMain $expectedMainOld 'refs/heads/main'
        $expectedMainOld = $literalMain
        if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:architecture_review_sha_push_failed' }
    }
}

Invoke-PublicationGit fetch origin main gpt-dispatch
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:remote_fetch_failed' }
if ((Invoke-PublicationGit rev-parse HEAD) -ne (Invoke-PublicationGit rev-parse origin/main)) { throw 'NOT_TERMINAL:main_remote_verify_failed' }
Assert-HandoffReadiness

& (Join-Path $PSScriptRoot 'ack_dispatch.ps1') -TaskId $TaskId -Status $Status -InputBlob $InputBlob -BlockerEvidence $(if ($Status -ne 'COMPLETE') { $Evidence } else { $null })
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:ack_failed' }

Invoke-PublicationGit fetch origin gpt-dispatch
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:ack_fetch_failed' }
$state = [string](Invoke-PublicationGit show origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md)
if ($state -notmatch "status: $Status") { throw 'NOT_TERMINAL:ack_remote_verify_failed' }
'TERMINAL:' + $Status
