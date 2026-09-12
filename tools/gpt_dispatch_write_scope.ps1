param(
    [string]$RepoPath,
    [Parameter(Mandatory = $true)][string]$BaseCommit,
    [string]$DispatchParentCommit,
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
if (-not [string]::IsNullOrWhiteSpace($DispatchParentCommit)) {
    $parent = (git rev-parse --verify "$DispatchParentCommit^{commit}" 2>$null).Trim()
    if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($parent)) { Write-GuardResult "INVALID_BASE" -Reason "dispatch parent does not resolve to a commit"; exit 1 }
    git merge-base --is-ancestor $parent $headCommit
    if ($LASTEXITCODE -ne 0) { Write-GuardResult "INVALID_BASE" -Reason "dispatch parent is not an ancestor of dispatch head"; exit 1 }
    $diffRange = "$parent..$headCommit"
} else {
    # Legacy callers without an explicit dispatch parent must still inspect
    # the complete transaction relative to its declared main base.
    $diffRange = "$base..$headCommit"
}
$changed = @(git diff --name-only $diffRange | ForEach-Object { $_.Trim() -replace '\\','/' } | Where-Object { $_ })
$allowedControl = @("CENTRAL/CODEX_INPUT.md", "CENTRAL/CODEX_JOB_STATE.md")
$forbidden = @($changed | Where-Object { $_ -notin $allowedControl -and -not $_.StartsWith("DATA/Download/") -and -not $_.StartsWith("TEMPORARY/") })
if ($forbidden.Count) {
    Write-GuardResult "FAIL" $changed $forbidden "GPT dispatch range includes forbidden paths"
    exit 1
}
Write-GuardResult "PASS" $changed @() "independent dispatch transaction is within the allowed write scope"
