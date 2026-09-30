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
    [pscustomobject]@{ decision = "STOP"; reason = $Reason; current_main_head = $head; dispatch_base_commit = $script:dispatchBase; remote_task_id = $script:remoteTaskId; remote_dispatch_status = $script:remoteDispatchStatus; changed_paths = @($Paths); managed_temporary = $script:managedTemporaryDiagnostic } | ConvertTo-Json -Compress -Depth 4
    exit 2
}

function Get-Metadata([string]$Path) {
    $result = @{}
    foreach ($line in Get-Content -LiteralPath $Path -Encoding UTF8) {
        if ($line -match '^\s*#') { break }
        if ($line -match '^\s*([A-Za-z0-9_]+)\s*:\s*(.*?)\s*$') { $result[$matches[1]] = $matches[2].Trim() }
    }
    $result
}

function Copy-RemoteText([string]$ObjectPath, [string]$Destination) {
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Destination) | Out-Null
    git show "origin/$DispatchBranch`:$ObjectPath" | Set-Content -LiteralPath $Destination -Encoding UTF8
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

function Publish-RunningLock([string]$TaskId, [string]$InputBlob, [string]$MainBase, [string]$ExpectedStateBlob, [string]$ExecutionScope = 'TASK', [string]$SkillRouteClass = '', [string]$ResolvedSkillChain = '', [string]$ArchitectureReviewTriggers = '', [string]$GovernanceStageBundle = '') {
    git fetch origin $DispatchBranch
    $currentInput = (git rev-parse "origin/$DispatchBranch`:$InboxPath" 2>$null).Trim()
    $currentState = (git rev-parse "origin/$DispatchBranch`:$StatePath" 2>$null).Trim()
    if ($currentInput -ne $InputBlob -or $currentState -ne $ExpectedStateBlob) { throw "dispatch changed while acquiring RUNNING lock" }
    $workRoot = Join-Path ([System.IO.Path]::GetTempPath()) "tw-stock-preflight-worktrees"
    New-Item -ItemType Directory -Force -Path $workRoot | Out-Null
    $work = Join-Path $workRoot ([guid]::NewGuid().ToString("N").Substring(0, 8))
    git worktree add --detach $work "origin/$DispatchBranch" | Out-Null
    try {
        $statePath = Join-Path $work $StatePath
        $lines = @(Get-Content -LiteralPath $statePath | Where-Object { $_ -notmatch '^status:\s*' -and $_ -notmatch '^executor_status:\s*' -and $_ -notmatch '^executor_note:\s*' -and $_ -notmatch '^running_main_base:\s*' -and $_ -notmatch '^running_input_blob:\s*' -and $_ -notmatch '^execution_scope:\s*' -and $_ -notmatch '^skill_route_class:\s*' -and $_ -notmatch '^resolved_skill_chain:\s*' -and $_ -notmatch '^architecture_review_triggers:\s*' -and $_ -notmatch '^governance_stage_bundle:\s*' })
        $routerLines = @()
        if ($SkillRouteClass) { $routerLines += "skill_route_class: $SkillRouteClass" }
        if ($ResolvedSkillChain) { $routerLines += "resolved_skill_chain: $ResolvedSkillChain" }
        if ($ArchitectureReviewTriggers) { $routerLines += "architecture_review_triggers: $ArchitectureReviewTriggers" }
        if ($GovernanceStageBundle) { $routerLines += "governance_stage_bundle: $GovernanceStageBundle" }
        $updated = @("status: RUNNING") + $lines + $routerLines + @("execution_scope: $ExecutionScope", "executor_status: ACTIVE", "executor_note: RUNNING lock acquired; executor continues in the current control flow", "running_main_base: $MainBase", "running_input_blob: $InputBlob")
        [System.IO.File]::WriteAllLines($statePath, [string[]]$updated, (New-Object System.Text.UTF8Encoding($false)))
        git -C $work add $StatePath
        git -C $work commit -m "lock dispatch $TaskId RUNNING" | Out-Null
        git -C $work push origin "HEAD:refs/heads/$DispatchBranch" | Out-Null
    } finally {
        git worktree remove --force $work 2>$null
    }
}

if (-not (Test-Path .git)) { Stop-Preflight "not a git repository" }
$currentBranch = (git branch --show-current).Trim()
if ($currentBranch -ne $Branch) { Stop-Preflight "branch mismatch: expected $Branch, got $currentBranch" }
if ([string]::IsNullOrWhiteSpace($BeforeHead)) { $BeforeHead = (git rev-parse HEAD).Trim() }
git fetch origin $DispatchBranch
if ($LASTEXITCODE -ne 0) { Stop-Preflight "git fetch dispatch branch failed" }
$dispatchHead = (git rev-parse "origin/$DispatchBranch").Trim()
$remoteInboxBlob = (git rev-parse "origin/$DispatchBranch`:$InboxPath" 2>$null).Trim()
$remoteStateBlob = (git rev-parse "origin/$DispatchBranch`:$StatePath" 2>$null).Trim()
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

$dirty = @(git status --porcelain --untracked-files=all | Where-Object {
    if (-not $_) { return $false }
    $path = ($_.Substring([Math]::Min(3, $_.Length)).Trim() -replace '\\','/')
    -not $path.StartsWith('tools/.runtime/codex/')
})
$blockingDirty = @($dirty | Where-Object {
    $path = ($_.Substring([Math]::Min(3, $_.Length)).Trim() -replace '\\','/')
    -not ($path.StartsWith('TEMPORARY/') -and (Test-ManagedTemporaryRoot $path))
})
if ($blockingDirty.Count -and -not $TestMode) { Stop-Preflight "working tree dirty before task start" $blockingDirty }
if (-not $SkipPull) { git pull --ff-only origin $Branch; if ($LASTEXITCODE -ne 0) { Stop-Preflight "git pull --ff-only failed" } }
$afterHead = (git rev-parse HEAD).Trim()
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
if ($inbox.task_id -ne $state.task_id -or $state.input_path -ne $InboxPath -or $state.input_hash_or_blob -ne $remoteInboxBlob) { Stop-Preflight "dispatch/state mismatch" $ChangedPaths }
$executionScope = if ([string]::IsNullOrWhiteSpace($inbox.execution_scope)) { 'TASK' } else { $inbox.execution_scope.ToUpperInvariant() }
if ($executionScope -notin @('TASK', 'ROADMAP_JOB')) { Stop-Preflight "unsupported execution_scope: $executionScope" $ChangedPaths }
if (Test-Path $knownBlockersPath) {
    $known = Get-Content $knownBlockersPath -Raw | ConvertFrom-Json
    if (@($known.blockers | Where-Object {$_.task_id -eq $inbox.task_id -and $_.status -eq 'HOLD'}).Count) { Stop-Preflight "known blocker HOLD for task; resolve registry row before re-arm" $ChangedPaths }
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
    foreach ($field in @('authority_mode', 'reopen_job', 'mainline_job', 'ingress', 'job_contract', 'execution_scope', 'uses_2026_outcomes', 'dispatch_base_commit')) {
        if ($state[$field] -ne $inbox[$field]) {
            Stop-Preflight "GOVERNANCE_REOPEN metadata is not bound identically to the READY pair: $field" $ChangedPaths
        }
    }
    if ($executionScope -ne 'ROADMAP_JOB' -or $inbox.job_contract -ne 'CENTRAL/ACTIVE_JOB_CONTRACT.json') {
        Stop-Preflight 'GOVERNANCE_REOPEN requires ROADMAP_JOB and the canonical terminal Job Contract' $ChangedPaths
    }
    if ([string]::IsNullOrWhiteSpace($ingressPath) -or
        $ingressMetadata.status -ne 'USER_AUTHORIZED_REOPEN' -or
        $ingressMetadata.task_id -ne $inbox.task_id -or
        $ingressMetadata.authority_mode -ne 'GOVERNANCE_REOPEN' -or
        $ingressMetadata.reopen_job -ne $inbox.reopen_job -or
        $ingressMetadata.mainline_job -ne $inbox.mainline_job -or
        $ingressMetadata.execution_scope -ne 'ROADMAP_JOB' -or
        (Convert-ToBooleanOrStop $ingressMetadata.uses_2026_outcomes 'ingress uses_2026_outcomes' $ChangedPaths) -ne $dispatchUses2026) {
        Stop-Preflight 'GOVERNANCE_REOPEN user authorization ingress is missing, incorrect, or not task-bound' $ChangedPaths
    }
    if ($contract.status -notin @('COMPLETE', 'BLOCKED', 'FAILED')) {
        Stop-Preflight 'GOVERNANCE_REOPEN requires a terminal, non-ACTIVE Job Contract' $ChangedPaths
    }
    if (-not [string]::IsNullOrWhiteSpace([string]$authorization.active_task_id)) {
        Stop-Preflight 'GOVERNANCE_REOPEN found a conflicting active task' $ChangedPaths
    }
    $reopenJob = Convert-ToCanonicalJobId $inbox.reopen_job
    if (-not $reopenJob -or $reopenJob -ne (Convert-ToCanonicalJobId $contract.mainline_job) -or
        $reopenJob -ne (Convert-ToCanonicalJobId $authorization.mainline_job) -or
        $reopenJob -ne (Convert-ToCanonicalJobId $inbox.mainline_job)) {
        Stop-Preflight 'GOVERNANCE_REOPEN reopen_job must match current authorization, terminal Contract, and dispatch' $ChangedPaths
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
try { Publish-RunningLock $inbox.task_id $remoteInboxBlob $dispatchBase $remoteStateBlob $executionScope $routeClass $resolvedChain $reviewTriggers $governanceStages } catch { Stop-Preflight "RUNNING lock publish failed: $($_.Exception.Message)" $ChangedPaths }
git fetch origin $DispatchBranch
$runningHead = (git rev-parse "origin/$DispatchBranch").Trim()
$hasIngress = @($ChangedPaths | Where-Object { $_ -and $_.StartsWith("DATA/Download/") }).Count -gt 0
$classification = if ($hasIngress) { "DISPATCH_PLUS_INGRESS" } else { "DISPATCH_ONLY" }
[pscustomobject]@{ decision = "EXECUTE"; classification = $classification; task_id = $inbox.task_id; initial_main_head = $BeforeHead; main_head = $afterHead; dispatch_head = $runningHead; input_blob = $remoteInboxBlob; ingress_runtime_path = $runtimeIngress; changed_paths = @($ChangedPaths) } | ConvertTo-Json -Compress
