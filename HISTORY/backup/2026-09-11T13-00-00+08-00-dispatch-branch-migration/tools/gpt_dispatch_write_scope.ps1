param(
    [string]$RepoPath,
    [Parameter(Mandatory = $true)][string]$BaseCommit,
    [string]$Head = "HEAD"
)

if ([string]::IsNullOrWhiteSpace($RepoPath)) { $RepoPath = (Get-Location).Path }
Set-Location -LiteralPath $RepoPath

function Write-GuardResult([string]$Status, [string[]]$ChangedPaths = @(), [string[]]$ForbiddenPaths = @(), [string]$Reason = "") {
    [pscustomobject]@{
        status = $Status
        base_commit = $BaseCommit
        head_commit = $Head
        changed_paths = @($ChangedPaths)
        forbidden_paths = @($ForbiddenPaths)
        reason = $Reason
    } | ConvertTo-Json -Compress
}

if (-not (Test-Path -LiteralPath ".git")) {
    Write-GuardResult "INVALID_BASE" -Reason "not a git repository"
    exit 1
}
$base = (git rev-parse --verify "$BaseCommit^{commit}" 2>$null).Trim()
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($base)) {
    Write-GuardResult "INVALID_BASE" -Reason "dispatch base does not resolve to a commit"
    exit 1
}
$headCommit = (git rev-parse --verify "$Head^{commit}" 2>$null).Trim()
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($headCommit)) {
    Write-GuardResult "INVALID_BASE" -Reason "head does not resolve to a commit"
    exit 1
}
git merge-base --is-ancestor $base $headCommit 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-GuardResult "INVALID_BASE" -Reason "dispatch base is not an ancestor of head"
    exit 1
}

$changed = @(git diff --name-only "$base..$headCommit" | ForEach-Object { $_.Trim() -replace '\\','/' } | Where-Object { $_ })
$allowedControl = @("CENTRAL/CODEX_INPUT.md", "CENTRAL/CODEX_JOB_STATE.md")
$forbidden = @($changed | Where-Object { $_ -notin $allowedControl -and -not $_.StartsWith("DATA/Download/") -and -not $_.StartsWith("TEMPORARY/") })
if ($forbidden.Count) {
    Write-GuardResult "FAIL" $changed $forbidden "GPT dispatch range includes forbidden paths"
    exit 1
}
Write-GuardResult "PASS" $changed @() "dispatch range is within the allowed write scope"
