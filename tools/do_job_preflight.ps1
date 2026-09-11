param(
    [string]$RepoPath,
    [string]$Branch = "main",
    [string]$BeforeHead,
    [switch]$SkipPull,
    [string[]]$ChangedPaths,
    [switch]$TestMode
)

$InboxPath = "CENTRAL/CODEX_INPUT.md"
$StatePath = "CENTRAL/CODEX_JOB_STATE.md"

if ([string]::IsNullOrWhiteSpace($RepoPath)) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path }
Set-Location -LiteralPath $RepoPath

function Stop-Preflight([string]$Reason, [string[]]$Paths = @()) {
    [pscustomobject]@{ decision = "STOP"; reason = $Reason; changed_paths = @($Paths) } | ConvertTo-Json -Compress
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
    -not $path.StartsWith('.codex-watcher/') -and -not $path.StartsWith('TEMPORARY/')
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
if (-not $ChangedPaths) { $ChangedPaths = @(git diff --name-only "$BeforeHead..$afterHead") }

$inbox = Get-Metadata $InboxPath
$state = Get-Metadata $StatePath
$blob = (git hash-object $InboxPath).Trim()
$inputBytes = (Get-Item -LiteralPath $InboxPath).Length
$stateBytes = (Get-Item -LiteralPath $StatePath).Length
if ($inputBytes -gt 2500) { Stop-Preflight "CODEX_INPUT.md exceeds 2500-byte dispatch payload limit" $ChangedPaths }
if ($stateBytes -gt 1200) { Stop-Preflight "CODEX_JOB_STATE.md exceeds 1200-byte dispatch payload limit" $ChangedPaths }
$ingressPath = $inbox.ingress
if (-not [string]::IsNullOrWhiteSpace($ingressPath)) {
    if (-not (Test-Path -LiteralPath $ingressPath)) { Stop-Preflight "declared ingress handoff is missing" $ChangedPaths }
    $handoffBytes = (Get-Item -LiteralPath $ingressPath).Length
    $hasPayloadException = @(Select-String -LiteralPath $ingressPath -Pattern '^payload_exception_reason:\s*\S' -Encoding UTF8).Count -gt 0
    if ($handoffBytes -gt 5000 -and -not $hasPayloadException) { Stop-Preflight "declared handoff exceeds 5000-byte payload limit without payload_exception_reason" $ChangedPaths }
}
if ($inbox.status -ne "READY" -or $state.status -ne "READY") { Stop-Preflight "dispatch is not READY" $ChangedPaths }
if ($inbox.task_id -ne $state.task_id -or $state.input_path -ne $InboxPath -or $state.input_hash_or_blob -ne $blob) { Stop-Preflight "dispatch/state mismatch" $ChangedPaths }
$skillReferences = @($inbox.use_skills -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })
foreach ($skillPath in $skillReferences) {
    if (-not (Test-Path -LiteralPath $skillPath -PathType Leaf)) { Stop-Preflight "referenced skill not found: $skillPath" $ChangedPaths }
}

$dispatchBase = $state.dispatch_base_commit
if ([string]::IsNullOrWhiteSpace($dispatchBase)) { Stop-Preflight "dispatch_base_commit missing" $ChangedPaths }
$scopeGuard = Join-Path $PSScriptRoot "gpt_dispatch_write_scope.ps1"
$scopeResult = & $scopeGuard -RepoPath $RepoPath -BaseCommit $dispatchBase -Head $afterHead
if ($LASTEXITCODE -ne 0) { Stop-Preflight "GPT dispatch write-scope guard failed: $scopeResult" $ChangedPaths }

$classA = @($InboxPath, $StatePath)
$unknown = @($ChangedPaths | Where-Object { $_ -notin $classA -and -not $_.StartsWith("DATA/Download/") -and -not $_.StartsWith("TEMPORARY/") })
if ($unknown.Count) { Stop-Preflight "Class C changed paths require explicit confirmation" $unknown }
$hasIngress = @($ChangedPaths | Where-Object { $_.StartsWith("DATA/Download/") }).Count -gt 0
$classification = if ($hasIngress) { "B_DISPATCH_PLUS_INGRESS" } else { "A_DISPATCH_ONLY" }
[pscustomobject]@{ decision = "EXECUTE"; classification = $classification; task_id = $inbox.task_id; before_head = $BeforeHead; after_head = $afterHead; changed_paths = @($ChangedPaths); watcher_required = $false } | ConvertTo-Json -Compress
