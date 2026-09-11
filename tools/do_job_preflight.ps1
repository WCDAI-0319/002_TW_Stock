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
    [pscustomobject]@{ decision = "STOP"; reason = $Reason; current_main_head = $head; dispatch_base_commit = $script:dispatchBase; changed_paths = @($Paths) } | ConvertTo-Json -Compress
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

if (-not (Test-Path .git)) { Stop-Preflight "not a git repository" }
$dirty = @(git status --porcelain | Where-Object {
    if (-not $_) { return $false }
    $path = ($_.Substring([Math]::Min(3, $_.Length)).Trim() -replace '\\','/')
    -not $path.StartsWith('.codex-watcher/')
})
if ($dirty.Count -and -not $TestMode) { Stop-Preflight "working tree dirty before pull" $dirty }
$currentBranch = (git branch --show-current).Trim()
if ($currentBranch -ne $Branch) { Stop-Preflight "branch mismatch: expected $Branch, got $currentBranch" }
if ([string]::IsNullOrWhiteSpace($BeforeHead)) { $BeforeHead = (git rev-parse HEAD).Trim() }
if (-not $SkipPull) {
    git pull --ff-only origin $Branch
    if ($LASTEXITCODE -ne 0) { Stop-Preflight "git pull --ff-only failed" }
}
$afterHead = (git rev-parse HEAD).Trim()
git fetch origin $DispatchBranch
if ($LASTEXITCODE -ne 0) { Stop-Preflight "git fetch dispatch branch failed" }
$dispatchHead = (git rev-parse "origin/$DispatchBranch").Trim()
$remoteInboxBlob = (git rev-parse "origin/$DispatchBranch`:$InboxPath" 2>$null).Trim()
if ($LASTEXITCODE -ne 0) { Stop-Preflight "dispatch input missing on remote branch" $ChangedPaths }
$remoteStateBlob = (git rev-parse "origin/$DispatchBranch`:$StatePath" 2>$null).Trim()
if ($LASTEXITCODE -ne 0) { Stop-Preflight "dispatch state missing on remote branch" $ChangedPaths }
$runtimeRoot = Join-Path $RepoPath ".codex-watcher/dispatch/bootstrap"
New-Item -ItemType Directory -Force -Path $runtimeRoot | Out-Null
$runtimeInbox = Join-Path $runtimeRoot "CODEX_INPUT.md"
$runtimeState = Join-Path $runtimeRoot "CODEX_JOB_STATE.md"
git show "origin/$DispatchBranch`:$InboxPath" | Set-Content -LiteralPath $runtimeInbox -Encoding UTF8
git show "origin/$DispatchBranch`:$StatePath" | Set-Content -LiteralPath $runtimeState -Encoding UTF8
$inbox = Get-Metadata $runtimeInbox
$state = Get-Metadata $runtimeState
$authorization = Get-Content -LiteralPath $authorizationPath -Raw | ConvertFrom-Json
$blob = $remoteInboxBlob
$inputBytes = (Get-Item -LiteralPath $runtimeInbox).Length
$stateBytes = (Get-Item -LiteralPath $runtimeState).Length
if ($inputBytes -gt 2500) { Stop-Preflight "CODEX_INPUT.md exceeds 2500-byte dispatch payload limit" $ChangedPaths }
if ($stateBytes -gt 1200) { Stop-Preflight "CODEX_JOB_STATE.md exceeds 1200-byte dispatch payload limit" $ChangedPaths }
$ingressPath = $inbox.ingress
if (-not [string]::IsNullOrWhiteSpace($ingressPath)) {
    $runtimeIngress = Join-Path $runtimeRoot $ingressPath
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $runtimeIngress) | Out-Null
    git show "origin/$DispatchBranch`:$ingressPath" | Set-Content -LiteralPath $runtimeIngress -Encoding UTF8
    if ($LASTEXITCODE -ne 0) { Stop-Preflight "declared ingress handoff is missing" $ChangedPaths }
    $handoffBytes = (Get-Item -LiteralPath $runtimeIngress).Length
    $hasPayloadException = @(Select-String -LiteralPath $runtimeIngress -Pattern '^payload_exception_reason:\s*\S' -Encoding UTF8).Count -gt 0
    if ($handoffBytes -gt 5000 -and -not $hasPayloadException) { Stop-Preflight "declared handoff exceeds 5000-byte payload limit without payload_exception_reason" $ChangedPaths }
}
if ($inbox.status -ne "READY" -or $state.status -ne "READY") { Stop-Preflight "dispatch is not READY" $ChangedPaths }
if (Test-Path $knownBlockersPath) { $known = Get-Content $knownBlockersPath -Raw | ConvertFrom-Json; if (@($known.blockers | Where-Object {$_.task_id -eq $inbox.task_id -and $_.status -eq 'HOLD'}).Count) { Stop-Preflight "known blocker HOLD for task; resolve registry row before re-arm" $ChangedPaths } }
if ($inbox.mainline_job -ne $authorization.mainline_job -or [bool]::Parse($inbox.uses_2026_outcomes) -ne $authorization.uses_2026_outcomes) { Stop-Preflight "dispatch job or 2026 authorization mismatch" $ChangedPaths }
if ($inbox.task_id -ne $state.task_id -or $state.input_path -ne $InboxPath -or $state.input_hash_or_blob -ne $blob) { Stop-Preflight "dispatch/state mismatch" $ChangedPaths }
$feasibilityRef = $inbox.feasibility_ref
if ($inbox.feasibility_status -ne "FEASIBLE" -or [string]::IsNullOrWhiteSpace($feasibilityRef)) { Stop-Preflight "READY requires FEASIBLE feasibility proof" $ChangedPaths }
$runtimeFeasibility = Join-Path $runtimeRoot "FEASIBILITY.md"
git show "origin/$DispatchBranch`:$feasibilityRef" | Set-Content -LiteralPath $runtimeFeasibility -Encoding UTF8
if ($LASTEXITCODE -ne 0) { Stop-Preflight "feasibility proof is missing" $ChangedPaths }
$feasibility = Get-Metadata $runtimeFeasibility
if ($feasibility.status -ne "FEASIBLE" -or $feasibility.task_id -ne $inbox.task_id -or $feasibility.evaluated_main_commit -ne $afterHead) { Stop-Preflight "feasibility proof is non-FEASIBLE or bound to another main commit" $ChangedPaths }
$skillReferences = @($inbox.use_skills -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })
foreach ($skillPath in $skillReferences) {
    if (-not (Test-Path -LiteralPath $skillPath -PathType Leaf)) { Stop-Preflight "referenced skill not found: $skillPath" $ChangedPaths }
}

$dispatchBase = $state.dispatch_base_commit
$script:dispatchBase = $dispatchBase
if ([string]::IsNullOrWhiteSpace($dispatchBase) -or $dispatchBase -ne $afterHead) { Stop-Preflight "dispatch_base_commit must match current main HEAD" $ChangedPaths }
$scopeGuard = Join-Path $PSScriptRoot "gpt_dispatch_write_scope.ps1"
$scopeResult = & $scopeGuard -RepoPath $RepoPath -BaseCommit $dispatchBase -DispatchParentCommit $feasibility.dispatch_parent_commit -Head $dispatchHead
if ($LASTEXITCODE -ne 0) { Stop-Preflight "GPT dispatch write-scope guard failed: $scopeResult" $ChangedPaths }
$scopePayload = $scopeResult | ConvertFrom-Json
if (-not $ChangedPaths) { $ChangedPaths = @($scopePayload.changed_paths) }

$classA = @($InboxPath, $StatePath)
$unknown = @($ChangedPaths | Where-Object { $_ -notin $classA -and -not $_.StartsWith("DATA/Download/") -and -not $_.StartsWith("TEMPORARY/") })
if ($unknown.Count) { Stop-Preflight "Class C changed paths require explicit confirmation" $unknown }
$hasIngress = @($ChangedPaths | Where-Object { $_.StartsWith("DATA/Download/") }).Count -gt 0
$classification = if ($hasIngress) { "B_DISPATCH_PLUS_INGRESS" } else { "A_DISPATCH_ONLY" }
[pscustomobject]@{ decision = "EXECUTE"; classification = $classification; task_id = $inbox.task_id; main_head = $afterHead; dispatch_head = $dispatchHead; ingress_runtime_path = $runtimeIngress; changed_paths = @($ChangedPaths) } | ConvertTo-Json -Compress
