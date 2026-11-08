param(
    [string]$RepoPath,
    [string]$Branch = "main",
    [string]$DispatchBranch = "gpt-dispatch",
    [string]$BeforeHead,
    [switch]$SkipPull,
    [string[]]$ChangedPaths,
    [switch]$TestMode
)

$InboxPath = "CENTRAL/CODEX_INPUT.md"
$StatePath = "CENTRAL/CODEX_JOB_STATE.md"
$authorizationPath = "CENTRAL/MAINLINE_AUTHORIZATION.json"
$knownBlockersPath = "CENTRAL/KNOWN_BLOCKERS.json"

if ([string]::IsNullOrWhiteSpace($RepoPath)) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path }
Set-Location -LiteralPath $RepoPath

function Stop-Preflight([string]$Reason, [string[]]$Paths = @()) {
    $head = (git rev-parse HEAD 2>$null).Trim()
    $blockers = @($Reason)
    if ($script:runtimeBlocker -and $Reason -ne 'MISS_MODEL') { $blockers = @('MISS_MODEL', $Reason); $Reason = 'MISS_MODEL; ' + $Reason }
    [pscustomobject]@{ decision = "STOP"; reason = $Reason; blockers = $blockers; runtime_check = $script:runtimeCheck; retry_budget_consumed = 0; current_main_head = $head; dispatch_base_commit = $script:dispatchBase; remote_task_id = $script:remoteTaskId; remote_dispatch_status = $script:remoteDispatchStatus; changed_paths = @($Paths); managed_temporary = $script:managedTemporaryDiagnostic } | ConvertTo-Json -Compress -Depth 8
    exit 2
}

function Get-Metadata([string]$Path) {
    $result = @{}
    foreach ($line in Get-Content -LiteralPath $Path -Encoding UTF8) {
        if ($line -match '^\s*#') { break }
        if ($line -match '^\s*([A-Za-z0-9_]+)\s*:\s*(.*?)\s*$') {
            if ($result.ContainsKey($matches[1])) { throw "duplicate dispatch metadata: $($matches[1])" }
            $result[$matches[1]] = $matches[2].Trim()
        }
    }
    $result
}

function Invoke-CheckedGit {
    $output = & git @args
    $code = $LASTEXITCODE
    if ($code -ne 0) { throw "native git failed ($code): $($args -join ' ')" }
    $output
}

trap { Stop-Preflight "execution gate failed closed: $($_.Exception.Message)" }

function Copy-RemoteText([string]$ObjectPath, [string]$Destination) {
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Destination) | Out-Null
    Invoke-CheckedGit show "origin/$DispatchBranch`:$ObjectPath" | Set-Content -LiteralPath $Destination -Encoding UTF8
    return $LASTEXITCODE
}

function Resolve-PythonExecutable {
    $candidates = @()
    $command = Get-Command python -ErrorAction SilentlyContinue
    if ($command) { $candidates += $command.Source }
    $pyCommand = Get-Command py -ErrorAction SilentlyContinue
    if ($pyCommand) { $candidates += $pyCommand.Source }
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

function Test-ManagedTemporaryRoot([string]$DirtyPath) {
    $temporaryRoot = Join-Path $RepoPath "TEMPORARY"
    $manifestPath = Join-Path $temporaryRoot "MANIFEST.csv"
    if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) { return $false }
    try { $entries = @(Import-Csv -LiteralPath $manifestPath) } catch { return $false }
    if ($entries.Count -eq 0) { return $false }
    $requiredColumns = @("task_id", "main_base_commit", "path", "created_at", "topic", "artifact_type", "purpose", "source_or_basis", "status")
    foreach ($entry in $entries) {
        foreach ($column in $requiredColumns) { if ($null -eq $entry.PSObject.Properties[$column]) { return $false } }
        if ($entry.status -notin @("PROMOTED", "SUPERSEDED", "DISCARDABLE")) { return $false }
        if ([string]::IsNullOrWhiteSpace($entry.path) -or -not (($entry.path -replace '[\\/]+', '/').StartsWith("TEMPORARY/"))) { return $false }
    }
    $expected = @($entries | ForEach-Object { $_.path -replace '[\\/]+', '/' })
    if ($expected.Count -ne @($expected | Select-Object -Unique).Count) { return $false }
    $normalizedDirtyPath = $DirtyPath -replace '[\\/]+', '/'
    $script:managedTemporaryDiagnostic = @{ expected = @($expected); inspected = $normalizedDirtyPath; manifest = 'TEMPORARY/MANIFEST.csv' }
    return ($normalizedDirtyPath -eq 'TEMPORARY/MANIFEST.csv' -or $normalizedDirtyPath -in $expected)
}

function Save-RunningPublishFailure([string]$TaskId, [string]$InputBlob, [string]$MainBase, [string]$FailureReason) {
    $failure = [ordered]@{task_id=$TaskId; input_blob=$InputBlob; base=$MainBase; owned_worktree=$script:runningWorktree; expected_running_head=$script:expectedRunningHead; error=$FailureReason; interruption=@{outcome='NOT_CONFIRMED'; error='exact published ownership not confirmed'}}
    $failurePath = Join-Path $runtimeRoot 'running_publish_failure.json'
    $failure | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $failurePath -Encoding UTF8
    try {
        if (-not $script:expectedRunningHead -or -not $inbox.executor_thread_id -or -not $inbox.execution_checkout) { throw 'no complete owned publication identity' }
        if ($DispatchBranch -cne 'gpt-dispatch' -or $Branch -cne 'main') { throw 'unsupported activity-helper branch; preserve evidence and HOLD' }
        Invoke-CheckedGit fetch origin $DispatchBranch
        if ((Invoke-CheckedGit rev-parse "origin/$DispatchBranch").Trim() -ne $script:expectedRunningHead) { throw 'published RUNNING ref changed; no activity write' }
        if ((Invoke-CheckedGit rev-parse "origin/$DispatchBranch`:$InboxPath").Trim() -ne $InputBlob) { throw 'published input changed; no activity write' }
        $owned = @(Invoke-CheckedGit show "origin/$DispatchBranch`:$StatePath")
        $required = @('status: RUNNING', "task_id: $TaskId", "running_input_blob: $InputBlob", "running_main_base: $MainBase", "executor_thread_id: $($inbox.executor_thread_id)", "execution_checkout: $($inbox.execution_checkout)")
        foreach ($line in $required) { if (@($owned | Where-Object { $_ -ceq $line }).Count -ne 1) { throw "published ownership mismatch: $line" } }
        if ((Invoke-CheckedGit rev-parse "$($script:expectedRunningHead)^" ).Trim() -ne $dispatchHead) { throw 'published parent changed; no activity write' }
        $receipt = @(& (Join-Path $PSScriptRoot 'set_executor_status.ps1') -Action INTERRUPT -TaskId $TaskId -InputBlob $InputBlob -Reason "preflight STOP before EXECUTE: $FailureReason" -RepoPath $RepoPath -ExpectedDispatchHead $script:expectedRunningHead -ExpectedThreadId $inbox.executor_thread_id -ExpectedMainBase $MainBase -PassThru) | Where-Object { $_ -is [pscustomobject] -and $_.verified -eq $true }
        if (@($receipt).Count -ne 1 -or $receipt.executor_status -ne 'INTERRUPTED') { throw 'activity helper has no verified interruption receipt' }
        Invoke-CheckedGit fetch origin $DispatchBranch
        if ((Invoke-CheckedGit rev-parse "origin/$DispatchBranch").Trim() -ne $receipt.dispatch_head -or
            (Invoke-CheckedGit rev-parse "$($receipt.dispatch_head)^" ).Trim() -ne $script:expectedRunningHead -or
            (Invoke-CheckedGit rev-parse "origin/$DispatchBranch`:$InboxPath").Trim() -ne $InputBlob) { throw 'interruption receipt/ref/input not confirmed' }
        $durable = @(Invoke-CheckedGit show "origin/$DispatchBranch`:$StatePath")
        foreach ($line in ($required + @('executor_status: INTERRUPTED', "executor_checkpoint: $($receipt.checkpoint)"))) {
            if (@($durable | Where-Object { $_ -ceq $line }).Count -ne 1) { throw "interruption durable mismatch: $line" }
        }
        $failure.interruption = @{outcome='VERIFIED_INTERRUPTED'; dispatch_head=$receipt.dispatch_head; checkpoint=$receipt.checkpoint}
    } catch {
        $failure.interruption = @{outcome='NOT_CONFIRMED'; error=$_.Exception.Message; note='HOLD; remote transition not securely confirmed, no successful persistence claimed'}
    }
    $failure | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $failurePath -Encoding UTF8
}

function Publish-RunningLock([string]$TaskId, [string]$InputBlob, [string]$MainBase, [string]$ExpectedStateBlob, [string]$ExecutionScope = 'TASK', [string]$SkillRouteClass = '', [string]$ResolvedSkillChain = '', [string]$ArchitectureReviewTriggers = '', [string]$GovernanceStageBundle = '') {
    Invoke-CheckedGit fetch origin $DispatchBranch
    $currentInput = (Invoke-CheckedGit rev-parse "origin/$DispatchBranch`:$InboxPath").Trim()
    $currentState = (Invoke-CheckedGit rev-parse "origin/$DispatchBranch`:$StatePath").Trim()
    if ((Invoke-CheckedGit rev-parse "origin/$DispatchBranch").Trim() -ne $dispatchHead) { throw 'full READY transaction changed while acquiring RUNNING lock' }
    if ($currentInput -ne $InputBlob -or $currentState -ne $ExpectedStateBlob) { throw "dispatch changed while acquiring RUNNING lock" }
    $workRoot = Join-Path ([System.IO.Path]::GetTempPath()) "tw-stock-preflight-worktrees"
    New-Item -ItemType Directory -Force -Path $workRoot | Out-Null
    $work = Join-Path $workRoot ([guid]::NewGuid().ToString("N").Substring(0, 8))
    $script:runningWorktree = $work
    Invoke-CheckedGit worktree add --detach $work $dispatchHead | Out-Null
    try {
        if ((Invoke-CheckedGit -C $work rev-parse HEAD).Trim() -ne $dispatchHead -or
            (Invoke-CheckedGit -C $work rev-parse "HEAD`:$InboxPath").Trim() -ne $InputBlob -or
            (Invoke-CheckedGit -C $work rev-parse "HEAD`:$StatePath").Trim() -ne $ExpectedStateBlob) {
            throw 'pinned READY transaction/input/state changed before mutation'
        }
        $workStatePath = Join-Path $work $StatePath
        $lines = @(Get-Content -LiteralPath $workStatePath | Where-Object { $_ -notmatch '^status:\s*' -and $_ -notmatch '^executor_status:\s*' -and $_ -notmatch '^executor_note:\s*' -and $_ -notmatch '^running_main_base:\s*' -and $_ -notmatch '^running_input_blob:\s*' -and $_ -notmatch '^execution_scope:\s*' -and $_ -notmatch '^skill_route_class:\s*' -and $_ -notmatch '^resolved_skill_chain:\s*' -and $_ -notmatch '^architecture_review_triggers:\s*' -and $_ -notmatch '^governance_stage_bundle:\s*' })
        $routerLines = @()
        if ($SkillRouteClass) { $routerLines += "skill_route_class: $SkillRouteClass" }
        if ($ResolvedSkillChain) { $routerLines += "resolved_skill_chain: $ResolvedSkillChain" }
        if ($ArchitectureReviewTriggers) { $routerLines += "architecture_review_triggers: $ArchitectureReviewTriggers" }
        if ($GovernanceStageBundle) { $routerLines += "governance_stage_bundle: $GovernanceStageBundle" }
        $updated = @("status: RUNNING") + $lines + $routerLines + @("execution_scope: $ExecutionScope", "executor_status: ACTIVE", "executor_note: RUNNING lock acquired; executor continues in the current control flow", "running_main_base: $MainBase", "running_input_blob: $InputBlob")
        [System.IO.File]::WriteAllLines($workStatePath, [string[]]$updated, (New-Object System.Text.UTF8Encoding($false)))
        Invoke-CheckedGit -C $work add $StatePath
        Invoke-CheckedGit -C $work commit -m "lock dispatch $TaskId RUNNING" | Out-Null
        $script:expectedRunningHead = (Invoke-CheckedGit -C $work rev-parse HEAD).Trim()
        if ((Invoke-CheckedGit -C $work rev-parse 'HEAD^').Trim() -ne $dispatchHead) { throw 'RUNNING parent changed before publication' }
        . (Join-Path $PSScriptRoot 'exact_git_push.ps1')
        Invoke-ExactGitPush $work $script:expectedRunningHead $dispatchHead "refs/heads/$DispatchBranch" | Out-Null
        Invoke-CheckedGit fetch origin $DispatchBranch
        if ((Invoke-CheckedGit rev-parse "origin/$DispatchBranch").Trim() -ne $script:expectedRunningHead) {
            throw 'published RUNNING transaction changed before verification'
        }
        $durable = @(Invoke-CheckedGit show "origin/$DispatchBranch`:$StatePath")
        foreach ($required in @("status: RUNNING", "task_id: $TaskId", "running_input_blob: $InputBlob", "running_main_base: $MainBase")) {
            if (@($durable | Where-Object { $_ -ceq $required }).Count -ne 1) { throw "durable RUNNING identity mismatch: $required" }
        }
        foreach ($field in @('executor_thread_id','execution_checkout')) {
            if ($inbox[$field] -and @($durable | Where-Object { $_ -ceq "$field`: $($inbox[$field])" }).Count -ne 1) {
                throw "durable RUNNING ownership mismatch: $field"
            }
        }
        if ((Invoke-CheckedGit rev-parse "origin/$DispatchBranch`:$InboxPath").Trim() -ne $InputBlob) { throw 'durable RUNNING input changed' }
        if ((Invoke-CheckedGit rev-parse "$($script:expectedRunningHead)^" ).Trim() -ne $dispatchHead) { throw 'RUNNING parent is not exact validated READY transaction' }
        Invoke-CheckedGit fetch origin $Branch
        if ((Invoke-CheckedGit rev-parse "origin/$Branch").Trim() -ne $MainBase) { throw 'remote main changed during RUNNING acquisition; preserve lock and HOLD' }
        Invoke-CheckedGit worktree remove $work | Out-Null
    } catch {
        # Keep the owned failed worktree/commit reachable; never erase failure evidence.
        Save-RunningPublishFailure $TaskId $InputBlob $MainBase $_.Exception.Message
        throw
    }
}

if (-not (Test-Path .git)) { Stop-Preflight "not a git repository" }
$currentBranch = (Invoke-CheckedGit branch --show-current).Trim()
if ($currentBranch -cne $Branch) { Stop-Preflight "branch mismatch: expected $Branch, got $currentBranch" }
if ([string]::IsNullOrWhiteSpace($BeforeHead)) { $BeforeHead = (Invoke-CheckedGit rev-parse HEAD).Trim() }
Invoke-CheckedGit fetch origin $DispatchBranch
if ($LASTEXITCODE -ne 0) { Stop-Preflight "git fetch dispatch branch failed" }

# The main-only pair owns all future acquisition. Legacy historical fixtures do not acquire a live lock.
$nativeControlPattern = '^(status: CUTOVER_STAGED$|input_blob_sha:|writer_thread_id:)'
function Test-NativeMainState {
    (Test-Path -LiteralPath $StatePath -PathType Leaf) -and
        (Select-String -LiteralPath $StatePath -Pattern $nativeControlPattern -Quiet)
}
if (-not $TestMode -and (Test-NativeMainState)) {
    Stop-Preflight 'MAIN_ONLY_DISPATCH_REQUIRED'
}
if (-not $TestMode) {
    Invoke-CheckedGit fetch origin $Branch
    if (@(Invoke-CheckedGit ls-tree "origin/$Branch" -- $StatePath).Count -and
        (Invoke-CheckedGit show "origin/$Branch`:$StatePath" | Select-String -Pattern $nativeControlPattern -Quiet)) {
        Stop-Preflight 'MAIN_ONLY_DISPATCH_REQUIRED'
    }
}

$dispatchHead = (Invoke-CheckedGit rev-parse "origin/$DispatchBranch").Trim()
$remoteInboxBlob = (Invoke-CheckedGit rev-parse "origin/$DispatchBranch`:$InboxPath").Trim()
$remoteStateBlob = (Invoke-CheckedGit rev-parse "origin/$DispatchBranch`:$StatePath").Trim()
if ([string]::IsNullOrWhiteSpace($remoteInboxBlob) -or [string]::IsNullOrWhiteSpace($remoteStateBlob)) { Stop-Preflight "dispatch control pair missing on remote branch" $ChangedPaths }

$runtimeRoot = Join-Path $RepoPath "tools/.runtime/codex"
$runtimeInbox = Join-Path $runtimeRoot "CODEX_INPUT.md"
$runtimeState = Join-Path $runtimeRoot "CODEX_JOB_STATE.md"
if ((Copy-RemoteText $InboxPath $runtimeInbox) -ne 0 -or (Copy-RemoteText $StatePath $runtimeState) -ne 0) { Stop-Preflight "dispatch control pair cannot be read from remote Git objects" }
$inbox = Get-Metadata $runtimeInbox
$state = Get-Metadata $runtimeState
$script:remoteTaskId = $state.task_id
$script:remoteDispatchStatus = $state.status
$script:dispatchBase = $state.dispatch_base_commit
if ([string]::IsNullOrWhiteSpace($inbox.task_id) -or $inbox.task_id -notmatch '^[A-Za-z0-9][A-Za-z0-9_.-]*$') { Stop-Preflight 'task identity missing or invalid' }

# A selected stable LEVEL is a fresh native runtime configuration check. Legacy
# advisory profile recommendations confer neither mismatch nor manual gates.
if ($inbox.recommended_level) {
    if ($state.recommended_level -cne $inbox.recommended_level) { Stop-Preflight 'stable runtime level pair mismatch' }
    $runtimeChecker = Join-Path $PSScriptRoot 'runtime_levels.py'
    try {
        $runtimePython = Get-Command python -ErrorAction Stop
        $runtimeOutput = (& $runtimePython.Source -B $runtimeChecker --repo $RepoPath --level $inbox.recommended_level --thread $inbox.executor_thread_id 2>&1 | Out-String).Trim()
        $runtimeExit = $LASTEXITCODE
        $script:runtimeCheck = $runtimeOutput | ConvertFrom-Json -ErrorAction Stop
        $script:runtimeBlocker = $runtimeExit -ne 0 -or $script:runtimeCheck.status -cne 'PASS'
        $script:runtimeDisplayStale = $inbox.recommended_runtime_display -cne $script:runtimeCheck.recommended_runtime_display
    } catch {
        $script:runtimeBlocker = $true
        $script:runtimeCheck = @{status='MISS_MODEL'; reason=$_.Exception.Message; retry_budget_consumed=0}
    }
}

if (-not $TestMode -or $inbox.execution_checkout) {
    foreach ($field in @('execution_checkout','executor_thread_id','target_repo')) {
        if (-not $inbox[$field] -or $inbox[$field] -ne $state[$field]) { Stop-Preflight "execution identity missing or mismatched: $field" }
    }
    $actualRoot = (Resolve-Path -LiteralPath $RepoPath).Path
    if (-not (Test-Path -LiteralPath $inbox.execution_checkout -PathType Container) -or
        (Resolve-Path -LiteralPath $inbox.execution_checkout).Path -ne $actualRoot) { Stop-Preflight 'EXECUTION_CHECKOUT_MISMATCH' }
}

$dirty = @(Invoke-CheckedGit status --porcelain --untracked-files=all | Where-Object {
    if (-not $_) { return $false }
    $path = ($_.Substring([Math]::Min(3, $_.Length)).Trim() -replace '\\','/')
    -not $path.StartsWith('tools/.runtime/codex/')
})
$blockingDirty = @($dirty | Where-Object {
    $path = ($_.Substring([Math]::Min(3, $_.Length)).Trim() -replace '\\','/')
    -not ($path.StartsWith('TEMPORARY/') -and (Test-ManagedTemporaryRoot $path))
})
if ($blockingDirty.Count -and -not $TestMode) { Stop-Preflight "working tree dirty before task start" $blockingDirty }
if (-not $SkipPull) {
    try { Invoke-CheckedGit pull --ff-only origin $Branch } catch { Stop-Preflight "git pull --ff-only failed: $($_.Exception.Message)" }
}
$afterHead = (Invoke-CheckedGit rev-parse HEAD).Trim()
if (-not $TestMode -and (Test-NativeMainState)) {
    Stop-Preflight 'MAIN_ONLY_DISPATCH_REQUIRED'
}
try {
    $authorization = Get-Content -LiteralPath $authorizationPath -Raw | ConvertFrom-Json
} catch {
    Stop-Preflight "mainline authorization cannot be read from aligned main HEAD: $($_.Exception.Message)" $ChangedPaths
}

function Get-AuthorizationMetadata([string]$Path) {
    $result = @{}
    $metadataStarted = $false
    foreach ($line in Get-Content -LiteralPath $Path -Encoding UTF8) {
        if ($line -match '^\s*([A-Za-z0-9_]+)\s*:\s*(.*?)\s*$') {
            if ($result.ContainsKey($matches[1])) { throw "duplicate ingress metadata: $($matches[1])" }
            $metadataStarted = $true
            $result[$matches[1]] = $matches[2].Trim()
            continue
        }
        if ($metadataStarted -and $line -match '^\s*#') { break }
    }
    $result
}

function Convert-ToBooleanOrStop([string]$Value, [string]$FieldName, [string[]]$Paths = @()) {
    try { return [bool]::Parse($Value) } catch { Stop-Preflight "$FieldName must be true or false" $Paths }
}

function Convert-ToCanonicalJobId([string]$JobId) {
    if ([string]::IsNullOrWhiteSpace($JobId)) { return '' }
    return (($JobId.Trim().ToUpperInvariant() -replace '\.', '_') -replace '-', '_')
}

function Test-RoadmapNextPhase([string]$RoadmapFile, [string]$FromJob, [string]$ToJob) {
    if (-not (Test-Path -LiteralPath $RoadmapFile -PathType Leaf)) { return $false }
    $jobs = @(
        Get-Content -LiteralPath $RoadmapFile |
            ForEach-Object {
                if ($_ -match '^##\s+Job\s+([0-9]+(?:\.[0-9]+)?)\s+-') {
                    Convert-ToCanonicalJobId ("JOB" + $matches[1])
                }
            } |
            Where-Object { $_ }
    )
    $from = Convert-ToCanonicalJobId $FromJob
    $to = Convert-ToCanonicalJobId $ToJob
    $fromIndex = [Array]::IndexOf([object[]]$jobs, $from)
    $toIndex = [Array]::IndexOf([object[]]$jobs, $to)
    return ($fromIndex -ge 0 -and $toIndex -eq ($fromIndex + 1))
}

if ($state.status -eq "RUNNING") { Stop-Preflight "dispatch is RUNNING for task $($state.task_id); terminal state is required before another dispatch" }
if ($inbox.status -ne "READY" -or $state.status -ne "READY") { Stop-Preflight "dispatch is not READY" $ChangedPaths }
if ($inbox.task_id -cne $state.task_id -or $state.input_path -ne $InboxPath -or $state.input_hash_or_blob -ne $remoteInboxBlob) { Stop-Preflight "dispatch/state mismatch" $ChangedPaths }
foreach ($field in @('scope_paths','read_paths','task_actions','intent_schema')) {
    if ($inbox[$field] -cne $state[$field]) { Stop-Preflight "READY_ACTION_PAIR_MISMATCH:$field" $ChangedPaths }
}
$executionScope = if ([string]::IsNullOrWhiteSpace($inbox.execution_scope)) { 'TASK' } else { $inbox.execution_scope.ToUpperInvariant() }
if ($executionScope -notin @('TASK', 'ROADMAP_JOB')) { Stop-Preflight "unsupported execution_scope: $executionScope" $ChangedPaths }
if (Test-Path $knownBlockersPath) {
    $known = Get-Content $knownBlockersPath -Raw | ConvertFrom-Json
    if (@($known.blockers | Where-Object {$_.task_id -eq $inbox.task_id -and $_.status -eq 'HOLD'}).Count) { Stop-Preflight "known blocker HOLD for task; resolve registry row before re-arm" $ChangedPaths }
}
if (Test-Path -LiteralPath (Join-Path $RepoPath 'CENTRAL/SKILL_ROUTING_POLICY.json')) {
    $plannerPython = Resolve-PythonExecutable
    $plannerBootstrap = (& $plannerPython (Join-Path $PSScriptRoot 'execution_planner.py') bootstrap --repo $RepoPath --input $runtimeInbox --base $inbox.dispatch_base_commit 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { Stop-Preflight "execution Planner bootstrap failed closed: $plannerBootstrap" $ChangedPaths }
}

$dispatchBase = $state.dispatch_base_commit
if ([string]::IsNullOrWhiteSpace($dispatchBase) -or $dispatchBase -ne $afterHead) { Stop-Preflight "dispatch_base_commit must match main HEAD at task start" $ChangedPaths }
$dispatchUses2026 = Convert-ToBooleanOrStop $inbox.uses_2026_outcomes 'uses_2026_outcomes' $ChangedPaths
$authorityMode = if ([string]::IsNullOrWhiteSpace($inbox.authority_mode)) { 'ACTIVE_JOB' } else { $inbox.authority_mode.ToUpperInvariant() }
$isGovernanceTransition = $authorityMode -eq 'GOVERNANCE_TRANSITION'
$isGovernanceReopen = $authorityMode -eq 'GOVERNANCE_REOPEN'
if ($authorityMode -notin @('ACTIVE_JOB', 'GOVERNANCE_TRANSITION', 'GOVERNANCE_REOPEN')) {
    Stop-Preflight 'unsupported authority_mode' $ChangedPaths
}
$roadmapPath = Join-Path $RepoPath 'CENTRAL/ROADMAP.md'
$activeJobContract = Join-Path $RepoPath 'CENTRAL/ACTIVE_JOB_CONTRACT.json'
$contract = $null
if (-not (Test-Path -LiteralPath $activeJobContract -PathType Leaf)) {
    Stop-Preflight 'active Job Contract authority is missing' $ChangedPaths
}
try {
    $contract = Get-Content -LiteralPath $activeJobContract -Raw | ConvertFrom-Json
} catch {
    Stop-Preflight "active Job Contract failed closed: $($_.Exception.Message)" $ChangedPaths
}
$contractAudit = Join-Path $RepoPath 'tools/governance_contract_audit.py'
if ((Test-Path -LiteralPath (Join-Path $RepoPath 'CENTRAL/WORKSPACE_POLICY.md') -PathType Leaf) -and
    -not (Test-Path -LiteralPath $contractAudit -PathType Leaf)) {
    Stop-Preflight 'active Job Contract scenario audit failed closed: checker missing' $ChangedPaths
}
if (Test-Path -LiteralPath $contractAudit -PathType Leaf) {
    try {
        $contractPython = Resolve-PythonExecutable
        $contractAuditOutput = (& $contractPython $contractAudit --contract $activeJobContract 2>&1 | Out-String).Trim()
        if ($LASTEXITCODE -ne 0) { Stop-Preflight "active Job Contract scenario audit failed closed: $contractAuditOutput" $ChangedPaths }
    } catch {
        Stop-Preflight "active Job Contract scenario audit failed closed: $($_.Exception.Message)" $ChangedPaths
    }
}

$ingressPath = $inbox.ingress
$runtimeIngress = $null
$ingressMetadata = @{}
if (-not [string]::IsNullOrWhiteSpace($ingressPath)) {
    $runtimeIngress = Join-Path $runtimeRoot $ingressPath
    if ((Copy-RemoteText $ingressPath $runtimeIngress) -ne 0) { Stop-Preflight "declared ingress handoff is missing" $ChangedPaths }
    $ingressMetadata = Get-AuthorizationMetadata $runtimeIngress
}

if ($isGovernanceReopen) {
    foreach ($field in @('authority_mode', 'reopen_job', 'reopen_from_job', 'mainline_job', 'ingress', 'job_contract', 'execution_scope', 'uses_2026_outcomes', 'dispatch_base_commit')) {
        if ($state[$field] -cne $inbox[$field]) {
            Stop-Preflight "GOVERNANCE_REOPEN metadata is not bound identically to the READY pair: $field" $ChangedPaths
        }
    }
    if ($executionScope -ne 'ROADMAP_JOB' -or $inbox.job_contract -ne 'CENTRAL/ACTIVE_JOB_CONTRACT.json') {
        Stop-Preflight 'GOVERNANCE_REOPEN requires ROADMAP_JOB and the canonical terminal Job Contract' $ChangedPaths
    }
    if ([string]::IsNullOrWhiteSpace($ingressPath) -or
        $ingressMetadata.status -cne 'USER_AUTHORIZED_REOPEN' -or
        $ingressMetadata.task_id -cne $inbox.task_id -or
        $ingressMetadata.authority_mode -cne 'GOVERNANCE_REOPEN' -or
        $ingressMetadata.reopen_job -cne $inbox.reopen_job -or
        $ingressMetadata.reopen_from_job -cne $inbox.reopen_from_job -or
        $ingressMetadata.mainline_job -cne $inbox.mainline_job -or
        $ingressMetadata.execution_scope -cne 'ROADMAP_JOB' -or
        (Convert-ToBooleanOrStop $ingressMetadata.uses_2026_outcomes 'ingress uses_2026_outcomes' $ChangedPaths) -ne $dispatchUses2026) {
        Stop-Preflight 'GOVERNANCE_REOPEN user authorization ingress is missing, incorrect, or not task-bound' $ChangedPaths
    }
    if ($contract.status -notin @('COMPLETE', 'BLOCKED', 'FAILED')) {
        Stop-Preflight 'GOVERNANCE_REOPEN requires a terminal, non-ACTIVE Job Contract' $ChangedPaths
    }
    if ($contract.task_id -ceq $inbox.task_id) {
        Stop-Preflight 'GOVERNANCE_REOPEN task-bound authorization already consumed by terminal Contract' $ChangedPaths
    }
    if (-not [string]::IsNullOrWhiteSpace([string]$authorization.active_task_id)) {
        Stop-Preflight 'GOVERNANCE_REOPEN found a conflicting active task' $ChangedPaths
    }
    $reopenJob = Convert-ToCanonicalJobId $inbox.reopen_job
    if (-not $reopenJob -or $reopenJob -ne (Convert-ToCanonicalJobId $inbox.mainline_job)) {
        Stop-Preflight 'GOVERNANCE_REOPEN reopen_job must match current authorization, terminal Contract, and dispatch' $ChangedPaths
    }
    # Omitted from-Job retains the existing same-Job semantics. A different
    # target requires an exact task-bound from-Job and Roadmap adjacency.
    $reopenFromJob = if ([string]::IsNullOrWhiteSpace($inbox.reopen_from_job)) { $reopenJob } else { Convert-ToCanonicalJobId $inbox.reopen_from_job }
    if (-not $reopenFromJob -or $reopenFromJob -ne (Convert-ToCanonicalJobId $contract.mainline_job) -or
        $reopenFromJob -ne (Convert-ToCanonicalJobId $authorization.mainline_job)) {
        $field = if ([string]::IsNullOrWhiteSpace($inbox.reopen_from_job)) { 'reopen_job' } else { 'reopen_from_job' }
        Stop-Preflight "GOVERNANCE_REOPEN $field must match current authorization and terminal Contract" $ChangedPaths
    }
    if ($reopenFromJob -ne $reopenJob -and -not (Test-RoadmapNextPhase $roadmapPath $reopenJob $reopenFromJob)) {
        Stop-Preflight 'GOVERNANCE_REOPEN reopen_job is not the Roadmap-legal previous phase' $ChangedPaths
    }
    if ($authorization.uses_2026_outcomes -isnot [bool] -or $contract.uses_2026_outcomes -isnot [bool]) {
        Stop-Preflight 'GOVERNANCE_REOPEN requires explicit JSON boolean false for canonical 2026 authority' $ChangedPaths
    }
    if ($dispatchUses2026 -or $dispatchUses2026 -ne [bool]$authorization.uses_2026_outcomes -or
        $dispatchUses2026 -ne [bool]$contract.uses_2026_outcomes) {
        Stop-Preflight 'GOVERNANCE_REOPEN 2026 authorization mismatch' $ChangedPaths
    }
    foreach ($metadata in @($inbox, $state, $ingressMetadata)) {
        foreach ($field in @('freeze_authorized', 'production_promotion_authorized', 'quarantine_archive_deletion_authorized', 'job4_5_authorized', 'job5_authorized', 'job6_authorized')) {
            if (-not [string]::IsNullOrWhiteSpace([string]$metadata[$field]) -and (Convert-ToBooleanOrStop $metadata[$field] $field $ChangedPaths)) {
                Stop-Preflight "GOVERNANCE_REOPEN cannot grant prohibited authority: $field" $ChangedPaths
            }
        }
    }
} elseif ($isGovernanceTransition) {
    if ($state.authority_mode -ne $inbox.authority_mode -or
        $state.transition_from_job -ne $inbox.transition_from_job -or
        $state.transition_to_job -ne $inbox.transition_to_job -or
        $state.mainline_job -ne $inbox.mainline_job -or
        $state.ingress -ne $inbox.ingress) {
        Stop-Preflight 'GOVERNANCE_TRANSITION metadata is not bound identically to the READY pair' $ChangedPaths
    }
    if ($executionScope -ne 'ROADMAP_JOB') {
        Stop-Preflight 'GOVERNANCE_TRANSITION requires ROADMAP_JOB execution_scope' $ChangedPaths
    }
    if ([string]::IsNullOrWhiteSpace($ingressPath) -or
        $ingressMetadata.status -ne 'USER_AUTHORIZED_TRANSITION' -or
        $ingressMetadata.task_id -ne $inbox.task_id -or
        $ingressMetadata.authority_mode -ne 'GOVERNANCE_TRANSITION' -or
        $ingressMetadata.transition_from_job -ne $inbox.transition_from_job -or
        $ingressMetadata.transition_to_job -ne $inbox.transition_to_job -or
        $ingressMetadata.mainline_job -ne $inbox.mainline_job -or
        $ingressMetadata.execution_scope -ne 'ROADMAP_JOB' -or
        (Convert-ToBooleanOrStop $ingressMetadata.uses_2026_outcomes 'ingress uses_2026_outcomes' $ChangedPaths) -ne $dispatchUses2026) {
        Stop-Preflight 'GOVERNANCE_TRANSITION user authorization ingress is missing, incorrect, or not task-bound' $ChangedPaths
    }
    if ($inbox.job_contract -ne 'CENTRAL/ACTIVE_JOB_CONTRACT.json') {
        Stop-Preflight 'GOVERNANCE_TRANSITION must reference the canonical terminal Job Contract' $ChangedPaths
    }
    if ($contract.status -eq 'ACTIVE' -or $contract.status -notin @('COMPLETE', 'BLOCKED', 'FAILED')) {
        Stop-Preflight 'GOVERNANCE_TRANSITION requires a terminal, non-ACTIVE Job Contract' $ChangedPaths
    }
    if (-not [string]::IsNullOrWhiteSpace([string]$authorization.active_task_id)) {
        Stop-Preflight 'GOVERNANCE_TRANSITION found a conflicting active task' $ChangedPaths
    }
    $fromJob = Convert-ToCanonicalJobId $inbox.transition_from_job
    $toJob = Convert-ToCanonicalJobId $inbox.transition_to_job
    if (-not $fromJob -or $fromJob -ne (Convert-ToCanonicalJobId $authorization.mainline_job) -or $fromJob -ne (Convert-ToCanonicalJobId $contract.mainline_job)) {
        Stop-Preflight 'GOVERNANCE_TRANSITION transition_from_job does not match current authorization and terminal Contract' $ChangedPaths
    }
    if (-not $toJob -or $toJob -ne (Convert-ToCanonicalJobId $inbox.mainline_job)) {
        Stop-Preflight 'GOVERNANCE_TRANSITION transition_to_job does not match dispatch mainline_job' $ChangedPaths
    }
    if (-not (Test-RoadmapNextPhase $roadmapPath $fromJob $toJob)) {
        Stop-Preflight 'GOVERNANCE_TRANSITION transition_to_job is not the Roadmap-legal next phase' $ChangedPaths
    }
    if ($dispatchUses2026 -ne [bool]$authorization.uses_2026_outcomes -or
        $dispatchUses2026 -ne [bool]$contract.uses_2026_outcomes) {
        Stop-Preflight 'GOVERNANCE_TRANSITION 2026 authorization mismatch' $ChangedPaths
    }
    foreach ($field in @('freeze_authorized', 'production_promotion_authorized', 'quarantine_archive_deletion_authorized')) {
        if (-not [string]::IsNullOrWhiteSpace([string]$inbox[$field]) -and (Convert-ToBooleanOrStop $inbox[$field] $field $ChangedPaths)) {
            Stop-Preflight "GOVERNANCE_TRANSITION cannot grant prohibited authority: $field" $ChangedPaths
        }
    }
} else {
    if ($inbox.mainline_job -ne $authorization.mainline_job -or $dispatchUses2026 -ne [bool]$authorization.uses_2026_outcomes) {
        Stop-Preflight 'dispatch job or 2026 authorization mismatch' $ChangedPaths
    }
}
$feasibilityRef = $inbox.feasibility_ref
if (-not [string]::IsNullOrWhiteSpace($feasibilityRef)) {
    $runtimeFeasibility = Join-Path $runtimeRoot "FEASIBILITY.md"
    if ((Copy-RemoteText $feasibilityRef $runtimeFeasibility) -ne 0) { Stop-Preflight "declared feasibility proof is missing" $ChangedPaths }
    $feasibility = Get-Metadata $runtimeFeasibility
    if ($inbox.feasibility_status -eq "FEASIBLE" -and ($feasibility.status -ne "FEASIBLE" -or $feasibility.task_id -ne $inbox.task_id -or $feasibility.evaluated_main_commit -ne $afterHead)) { Stop-Preflight "declared feasibility proof is invalid" $ChangedPaths }
}
foreach ($skillPath in @($inbox.required_skills -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })) {
    if ($skillPath.StartsWith('global:')) { continue }
    if (-not (Test-Path -LiteralPath $skillPath -PathType Leaf)) { Stop-Preflight "required safety skill not found: $skillPath" $ChangedPaths }
}
$dispatchCompliance = Join-Path $PSScriptRoot "validate_dispatch_content.ps1"
$workspacePolicy = Join-Path $RepoPath "CENTRAL/WORKSPACE_POLICY.md"
if ((Test-Path -LiteralPath $dispatchCompliance -PathType Leaf) -and (Test-Path -LiteralPath $workspacePolicy -PathType Leaf)) {
    & $dispatchCompliance -InputPath $runtimeInbox -AuthorityPath $workspacePolicy -ValidateRequiredSkills | Out-Null
    if ($LASTEXITCODE -ne 0) { Stop-Preflight "dispatch repeats canonical authority content; use an exact authority pointer instead" $ChangedPaths }
}

$skillRouter = Join-Path $RepoPath 'tools/skill_router.py'
$skillRoutingPolicy = Join-Path $RepoPath 'CENTRAL/SKILL_ROUTING_POLICY.json'
$architectureReviewState = Join-Path $RepoPath 'CENTRAL/ARCHITECTURE_REVIEW_STATE.json'
$routerPayload = $null
if (-not $isGovernanceTransition -and -not $isGovernanceReopen) {
    if ($inbox.job_contract -ne 'CENTRAL/ACTIVE_JOB_CONTRACT.json') { Stop-Preflight 'dispatch must inherit the active Job Contract by exact reference' $ChangedPaths }
    if ($contract.status -ne 'ACTIVE' -or $contract.mainline_job -ne $inbox.mainline_job) { Stop-Preflight 'active Job Contract does not match dispatch mainline_job' $ChangedPaths }
}
if ((Test-Path -LiteralPath $skillRoutingPolicy -PathType Leaf) -or (Test-Path -LiteralPath $skillRouter -PathType Leaf) -or (Test-Path -LiteralPath $architectureReviewState -PathType Leaf)) {
    foreach ($requiredRoutingPath in @($skillRouter, $skillRoutingPolicy, $architectureReviewState)) {
        if (-not (Test-Path -LiteralPath $requiredRoutingPath -PathType Leaf)) {
            Stop-Preflight "skill routing failed closed: required routing file missing: $requiredRoutingPath" $ChangedPaths
        }
    }
    if (-not (Test-Path -LiteralPath $roadmapPath -PathType Leaf)) { Stop-Preflight "skill routing failed closed: ROADMAP phase authority missing" $ChangedPaths }
    try {
        $python = Resolve-PythonExecutable
        $projectionChecker = Join-Path $RepoPath 'tools/workflow_policy_projection.py'
        if ((Test-Path -LiteralPath $workspacePolicy -PathType Leaf) -and
            -not (Test-Path -LiteralPath $projectionChecker -PathType Leaf)) {
            Stop-Preflight 'workflow routing projection failed closed: checker missing' $ChangedPaths
        }
        if (Test-Path -LiteralPath $projectionChecker -PathType Leaf) {
            $projectionOutput = (& $python $projectionChecker --repo $RepoPath 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0) { Stop-Preflight "workflow routing projection failed closed: $projectionOutput" $ChangedPaths }
        }
        $routerOutput = (& $python $skillRouter resolve --input $runtimeInbox --policy $skillRoutingPolicy --state $architectureReviewState --project-root $RepoPath --roadmap $roadmapPath 2>&1 | Out-String).Trim()
        if ($LASTEXITCODE -ne 0) { Stop-Preflight "skill routing failed closed: $routerOutput" $ChangedPaths }
        $routerPayload = $routerOutput | ConvertFrom-Json
    } catch {
        Stop-Preflight "skill routing failed closed: $($_.Exception.Message)" $ChangedPaths
    }
}

$scopeGuard = Join-Path $PSScriptRoot "gpt_dispatch_write_scope.ps1"
$scopeResult = & $scopeGuard -RepoPath $RepoPath -BaseCommit $dispatchBase -DispatchParentCommit $state.dispatch_parent_commit -Head $dispatchHead
if ($LASTEXITCODE -ne 0) { Stop-Preflight "GPT dispatch write-scope guard failed: $scopeResult" $ChangedPaths }
$scopePayload = $scopeResult | ConvertFrom-Json
if (-not $ChangedPaths) { $ChangedPaths = @($scopePayload.changed_paths) }
$unknown = @($ChangedPaths | Where-Object { $_ -and $_ -notin @($InboxPath, $StatePath) -and -not $_.StartsWith("DATA/Download/") -and -not $_.StartsWith("TEMPORARY/") })
if ($unknown.Count) { Stop-Preflight "dispatch includes paths outside the control-plane write scope" $unknown }

$routeClass = if ($routerPayload) { [string]$routerPayload.task_class } else { '' }
$resolvedChain = if ($routerPayload) { @($routerPayload.resolved_skill_chain) -join '|' } else { '' }
$reviewTriggers = if ($routerPayload -and $routerPayload.architecture_review_gate.due) { @($routerPayload.architecture_review_gate.reasons) -join ',' } else { '' }
$governanceStages = if ($routerPayload) { @($routerPayload.governance_stage_bundle) -join '>' } else { '' }
if (-not $TestMode -or $inbox.execution_checkout) {
    $python = Resolve-PythonExecutable
    $readinessOutput = (& $python (Join-Path $PSScriptRoot 'execution_readiness.py') --repo $RepoPath --checkout $inbox.execution_checkout --target-repo $inbox.target_repo --base $dispatchBase --phase preflight --task-id $inbox.task_id 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { Stop-Preflight "actual checkout readiness failed: $readinessOutput" }
}
if ($script:runtimeBlocker) { Stop-Preflight 'MISS_MODEL' $ChangedPaths }
try { Publish-RunningLock $inbox.task_id $remoteInboxBlob $dispatchBase $remoteStateBlob $executionScope $routeClass $resolvedChain $reviewTriggers $governanceStages } catch { Stop-Preflight "RUNNING lock publish failed: $($_.Exception.Message)" $ChangedPaths }
try {
    Invoke-CheckedGit fetch origin $DispatchBranch
    $runningHead = (Invoke-CheckedGit rev-parse "origin/$DispatchBranch").Trim()
    if ($runningHead -ne $script:expectedRunningHead) { throw 'RUNNING transaction changed after publication' }
} catch {
    Save-RunningPublishFailure $inbox.task_id $remoteInboxBlob $dispatchBase $_.Exception.Message
    Stop-Preflight "RUNNING final verification failed: $($_.Exception.Message)" $ChangedPaths
}
$hasIngress = @($ChangedPaths | Where-Object { $_ -and $_.StartsWith("DATA/Download/") }).Count -gt 0
$classification = if ($hasIngress) { "DISPATCH_PLUS_INGRESS" } else { "DISPATCH_ONLY" }
[pscustomobject]@{ decision = "EXECUTE"; classification = $classification; task_id = $inbox.task_id; initial_main_head = $BeforeHead; main_head = $afterHead; dispatch_head = $runningHead; input_blob = $remoteInboxBlob; ingress_runtime_path = $runtimeIngress; runtime_check = $script:runtimeCheck; stale_dispatch_runtime_display = $script:runtimeDisplayStale; changed_paths = @($ChangedPaths); planner_entry_required = ($inbox.intent_schema -ceq 'EXECUTION_INTENT_V1'); canonical_mutations_allowed = ($inbox.intent_schema -cne 'EXECUTION_INTENT_V1') } | ConvertTo-Json -Compress -Depth 8
