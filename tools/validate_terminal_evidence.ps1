param(
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][ValidateSet('COMPLETE', 'BLOCKED', 'FAILED')][string]$Status,
    [Parameter(Mandatory = $true)][string]$Evidence,
    [string]$TerminalStatusSyncToken,
    [string]$RepoPath
)

if (-not $RepoPath) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path }
$evidencePath = if ([System.IO.Path]::IsPathRooted($Evidence)) { $Evidence } else { Join-Path $RepoPath $Evidence }
if (-not (Test-Path -LiteralPath $evidencePath -PathType Leaf)) { throw 'NOT_TERMINAL:evidence_missing' }

$text = Get-Content -LiteralPath $evidencePath -Raw
if ($text -notmatch [regex]::Escape($TaskId) -or $text -notmatch [regex]::Escape($Status)) {
    throw 'NOT_TERMINAL:evidence_invalid'
}

if ($TerminalStatusSyncToken) {
    try {
        & (Join-Path $PSScriptRoot 'validate_terminal_current_status.ps1') -Token $TerminalStatusSyncToken -RepoPath $RepoPath
    } catch {
        throw 'NOT_TERMINAL:current_status_sync_failed'
    }
}

$runtimeInput = Join-Path $RepoPath 'tools/.runtime/codex/CODEX_INPUT.md'
$routingPolicyPath = Join-Path $RepoPath 'CENTRAL/SKILL_ROUTING_POLICY.json'
if ((Test-Path -LiteralPath $runtimeInput -PathType Leaf) -and (Test-Path -LiteralPath $routingPolicyPath -PathType Leaf)) {
    $metadata = Get-Content -LiteralPath $runtimeInput
    $taskClassRows = @($metadata | Select-String '^task_class:\s*(.+)$')
    if ($taskClassRows.Count -gt 1) { throw 'NOT_TERMINAL:jev_task_class_ambiguous' }
    if ($taskClassRows.Count -eq 1) {
        $taskClass = $taskClassRows[0].Matches[0].Groups[1].Value.Trim()
        $routingPolicy = Get-Content -LiteralPath $routingPolicyPath -Raw | ConvertFrom-Json
        $requiredClasses = @($routingPolicy.jev_advisory.required_for_terminal_task_classes)
        if ($taskClass -in $requiredClasses) {
            $manifestRows = @($text -split "`r?`n" | Select-String '^jev_checkpoint_manifest:\s*(.+)$')
            if ($manifestRows.Count -ne 1) { throw 'NOT_TERMINAL:jev_checkpoint_manifest_missing' }
            $manifestRelative = $manifestRows[0].Matches[0].Groups[1].Value.Trim()
            if ([System.IO.Path]::IsPathRooted($manifestRelative)) { throw 'NOT_TERMINAL:jev_checkpoint_manifest_outside_repo' }
            $manifestCandidate = Join-Path $RepoPath $manifestRelative
            if (-not (Test-Path -LiteralPath $manifestCandidate -PathType Leaf)) { throw 'NOT_TERMINAL:jev_checkpoint_manifest_missing' }
            $resolvedManifest = (Resolve-Path -LiteralPath $manifestCandidate).Path
            $rootPrefix = $RepoPath.TrimEnd([System.IO.Path]::DirectorySeparatorChar, [System.IO.Path]::AltDirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
            if (-not $resolvedManifest.StartsWith($rootPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
                throw 'NOT_TERMINAL:jev_checkpoint_manifest_outside_repo'
            }
            $python = (Get-Command python -ErrorAction SilentlyContinue).Source
            if (-not $python) {
                $bundled = Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
                if (Test-Path -LiteralPath $bundled -PathType Leaf) { $python = $bundled }
            }
            if (-not $python) { throw 'NOT_TERMINAL:jev_checkpoint_python_unavailable' }
            $schemaArguments = @()
            $activePointerPath = Join-Path $RepoPath 'CENTRAL/ACTIVE_JOB_CONTRACT.json'
            if (Test-Path -LiteralPath $activePointerPath -PathType Leaf) {
                $activePointer = Get-Content -LiteralPath $activePointerPath -Raw | ConvertFrom-Json
                if ($activePointer.schema_version -eq 3 -and $activePointer.task_id -eq $TaskId) {
                    $schemaArguments = @('--require-current-schema')
                }
            }
            $auditOutput = & $python (Join-Path $RepoPath 'tools/jev_checkpoints.py') --validate-policy $routingPolicyPath --audit-manifest $resolvedManifest @schemaArguments 2>&1 | Out-String
            if ($LASTEXITCODE -ne 0) { throw "NOT_TERMINAL:jev_checkpoint_audit_failed:$($auditOutput.Trim())" }
        }
    }
}

$knowledgeRegistry = Join-Path $RepoPath 'CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'
if (Test-Path -LiteralPath $knowledgeRegistry -PathType Leaf) {
    $knowledgePython = (Get-Command python -ErrorAction Stop).Source
    $knowledgeOutput = & $knowledgePython (Join-Path $RepoPath 'tools/research_conclusion_regression_audit.py') --repo $RepoPath 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw "NOT_TERMINAL:research_conclusion_regression:$($knowledgeOutput.Trim())" }
}

$modelPolicy = Join-Path $RepoPath 'CENTRAL/WORKSPACE_POLICY.md'
$modelAudit = Join-Path $RepoPath 'tools/model_version_audit.py'
if ((Test-Path -LiteralPath $modelPolicy -PathType Leaf) -or (Test-Path -LiteralPath $modelAudit -PathType Leaf)) {
    $modelPython = (Get-Command python -ErrorAction Stop).Source
    $modelOutput = & $modelPython $modelAudit --repo $RepoPath --mode cutover --task-id $TaskId --status $Status --evidence $Evidence 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw "NOT_TERMINAL:model_lifecycle_completeness:$($modelOutput.Trim())" }
}

if (Test-Path -LiteralPath (Join-Path $RepoPath '.git')) {
    if (-not (Test-Path -LiteralPath $runtimeInput)) { throw 'NOT_TERMINAL:handoff_runtime_identity_missing' }
    $handoffMetadata = @{}
    foreach ($line in Get-Content -LiteralPath $runtimeInput) {
        if ($line -match '^\s*#') { break }
        if ($line -match '^([A-Za-z0-9_]+):\s*(.+)$') { $handoffMetadata[$matches[1]] = $matches[2].Trim() }
    }
    if (-not $handoffMetadata.execution_checkout -or -not $handoffMetadata.target_repo) { throw 'NOT_TERMINAL:handoff_identity_missing' }
    $handoffPython = (Get-Command python -ErrorAction Stop | Select-Object -First 1).Source
    $handoffInputBlob = (git -C $RepoPath rev-parse origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:handoff_input_read_failed' }
    $handoffArgs = @('--allowed-staged-path', 'CENTRAL/ARCHITECTURE_REVIEW_STATE.json')
    $handoffContract = Get-Content -LiteralPath (Join-Path $RepoPath 'CENTRAL/ACTIVE_JOB_CONTRACT.json') -Raw | ConvertFrom-Json
    if ($handoffContract.task_id -eq $TaskId -and $handoffContract.terminal_manifest) { $handoffArgs += @('--stage-manifest', $handoffContract.terminal_manifest) }
    $handoffOutput = (& $handoffPython (Join-Path $PSScriptRoot 'execution_readiness.py') --repo $RepoPath --checkout $handoffMetadata.execution_checkout --target-repo $handoffMetadata.target_repo --phase handoff --task-id $TaskId --evidence $Evidence --input-blob $handoffInputBlob @handoffArgs 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw "NOT_TERMINAL:handoff_readiness:$handoffOutput" }
}
'PASS'
