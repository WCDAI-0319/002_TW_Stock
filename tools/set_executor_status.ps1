param(
    [Parameter(Mandatory = $true)][ValidateSet("INTERRUPT", "PENDING", "CONTINUE")][string]$Action,
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][string]$InputBlob,
    [string]$Reason,
    [string]$CheckpointSha,
    [string]$RepoPath
)

if (-not $RepoPath) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path }
Set-Location -LiteralPath $RepoPath
$branch = "gpt-dispatch"
git fetch origin $branch
$remoteBlob = (git rev-parse "origin/$branch`:CENTRAL/CODEX_INPUT.md").Trim()
if ($remoteBlob -ne $InputBlob) { throw "dispatch input blob mismatch" }
$input = git show "origin/$branch`:CENTRAL/CODEX_INPUT.md"
$state = git show "origin/$branch`:CENTRAL/CODEX_JOB_STATE.md"
if (($input | Select-String "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1) { throw "dispatch task mismatch" }
if (($input | Select-String '^status:\s*READY$').Count -ne 1 -or ($state | Select-String '^status:\s*RUNNING$').Count -ne 1) { throw "dispatch is not an active RUNNING task" }
$current = @($state | Select-String '^executor_status:\s*(ACTIVE|INTERRUPTED|PENDING)$')
$currentValue = if ($current.Count -eq 1) { $current[0].Matches[0].Groups[1].Value } else { "ACTIVE" }
if ($Action -eq "PENDING" -and $currentValue -notin @("ACTIVE", "INTERRUPTED")) { throw "executor is not at a user-decision boundary" }
if ($Action -eq "INTERRUPT" -and $currentValue -notin @("ACTIVE","INTERRUPTED")) { throw "executor is not interruptible" }
if ($Action -eq "CONTINUE" -and $currentValue -notin @("PENDING","INTERRUPTED")) { throw "executor is not resumable" }
if ($Action -in @("PENDING", "INTERRUPT") -and [string]::IsNullOrWhiteSpace($Reason)) { throw "$Action requires an exact yield reason" }
if ($Action -eq "INTERRUPT") {
    git fetch origin main
    $remoteMain = (git rev-parse origin/main).Trim()
    if ([string]::IsNullOrWhiteSpace($CheckpointSha)) { $CheckpointSha = $remoteMain }
    if ($CheckpointSha -ne $remoteMain) { throw "INTERRUPT checkpoint must equal latest origin/main SHA" }
}
if ($Action -eq "CONTINUE") {
    git fetch origin main
    $CheckpointSha = (git rev-parse origin/main).Trim()
}
$next = switch ($Action) {
    "PENDING" { "PENDING" }
    "CONTINUE" { "ACTIVE" }
    "INTERRUPT" { "INTERRUPTED" }
}
$note = if ($Action -eq "CONTINUE") { "executor resumed and continues in the current control flow" } else { ($Reason -replace '[\r\n]+', ' ').Trim() }
$workRoot = Join-Path ([System.IO.Path]::GetTempPath()) "tw-stock-dispatch-worktrees"
New-Item -ItemType Directory -Force -Path $workRoot | Out-Null
$work = Join-Path $workRoot ([guid]::NewGuid().ToString("N").Substring(0, 8))
git worktree add --detach $work "origin/$branch" | Out-Null
try {
    $statePath = Join-Path $work "CENTRAL/CODEX_JOB_STATE.md"
    $lines = @(Get-Content $statePath | Where-Object { $_ -notmatch '^executor_status:\s*' -and $_ -notmatch '^executor_note:\s*' -and $_ -notmatch '^executor_checkpoint:\s*' })
    $updated = @()
    foreach ($line in $lines) {
        $updated += $line
        if ($line -match '^status:\s*RUNNING$') {
            $updated += "executor_status: $next"
            if ($note) { $updated += "executor_note: $note" }
            if ($Action -in @("INTERRUPT","CONTINUE")) { $updated += "executor_checkpoint: $CheckpointSha" }
        }
    }
    [System.IO.File]::WriteAllLines($statePath, [string[]]$updated, (New-Object System.Text.UTF8Encoding($false)))
    git -C $work add CENTRAL/CODEX_JOB_STATE.md
    git -C $work commit -m "set executor $TaskId $next" | Out-Null
    git -C $work push origin "HEAD:refs/heads/$branch"
} finally {
    git worktree remove --force $work 2>$null
}
