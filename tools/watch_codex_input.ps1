param(
    [switch]$Once,
    [switch]$DryRun,
    [string]$RepoPath,
    [string]$Branch = "main",
    [string]$DispatchBranch = "gpt-dispatch"
)

$InboxPath = "CENTRAL/CODEX_INPUT.md"
$JobStatePath = "CENTRAL/CODEX_JOB_STATE.md"
$RemoteName = "origin"
$PollSeconds = 30
$HeartbeatSeconds = 300
$PreviewLineLimit = 120
$StateDirName = ".codex-watcher"

if ([string]::IsNullOrWhiteSpace($RepoPath)) {
    $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
}

function Get-IsoTimestamp {
    (Get-Date).ToString("yyyy-MM-ddTHH:mm:ssK")
}

function Write-WatcherLog {
    param([string]$Message)

    $line = "[$(Get-IsoTimestamp)] $Message"
    Write-Host $line
    Add-Content -LiteralPath $script:LogFile -Value $line -Encoding UTF8
}

function Invoke-Git {
    param([string[]]$Arguments, [switch]$AllowFailure)

    $output = & git @Arguments 2>&1
    if ($LASTEXITCODE -ne 0 -and -not $AllowFailure) {
        throw "git $($Arguments -join ' ') failed: $($output -join [Environment]::NewLine)"
    }

    [pscustomobject]@{ ExitCode = $LASTEXITCODE; Output = @($output) }
}

function Parse-Metadata {
    param([string]$Path)

    $metadata = @{}
    foreach ($line in Get-Content -LiteralPath $Path -Encoding UTF8) {
        if ($line -match '^\s*#') { break }
        if ($line -match '^\s*([A-Za-z0-9_]+)\s*:\s*(.*?)\s*$') {
            $metadata[$matches[1]] = $matches[2].Trim()
        }
    }
    $metadata
}

function Get-MetadataValue {
    param([hashtable]$Metadata, [string]$Name)

    if ($Metadata.ContainsKey($Name)) { return $Metadata[$Name] }
    return $null
}

function Get-TargetRepo {
    $remote = (Invoke-Git -Arguments @("remote", "get-url", $RemoteName)).Output[0].Trim()
    $clean = $remote -replace '\.git$', ''
    if ($clean -match 'github\.com[:/](?<owner>[^/]+)/(?<repo>[^/]+)$') {
        return "$($matches.owner)/$($matches.repo)"
    }
    throw "Unable to derive target_repo from origin URL: $remote"
}

function Get-DirtyLines {
    $lines = (Invoke-Git -Arguments @("status", "--porcelain")).Output
    @($lines | Where-Object {
        $_ -and -not ((($_.ToString().Substring([Math]::Min(3, $_.ToString().Length)).Trim()) -replace '\\', '/').StartsWith("$StateDirName/"))
    })
}

function Read-LocalState {
    if (-not (Test-Path -LiteralPath $script:StateFile)) {
        return [pscustomobject]@{}
    }
    Get-Content -LiteralPath $script:StateFile -Raw -Encoding UTF8 | ConvertFrom-Json
}

function Save-LocalState {
    param([string]$Action, [string]$Blob, [string]$TaskId, [string]$Error = $null)

    [pscustomobject]@{
        last_seen_blob = $Blob
        last_task_id = $TaskId
        last_action = $Action
        last_error = $Error
        last_timestamp = Get-IsoTimestamp
    } | ConvertTo-Json | Set-Content -LiteralPath $script:StateFile -Encoding UTF8
}

function Validate-Inbox {
    param([hashtable]$Inbox, [hashtable]$JobState, [string]$RemoteBlob, [string]$TargetRepo)

    $errors = @()
    $status = Get-MetadataValue $Inbox "status"
    $taskId = Get-MetadataValue $Inbox "task_id"

    if (@("READY", "IDLE", "DONE", "BLOCKED", "SUPERSEDED") -notcontains $status) {
        $errors += "status must be READY, IDLE, DONE, BLOCKED, or SUPERSEDED"
    }
    if ((Get-MetadataValue $Inbox "watcher_execution") -ne "MANUAL") { $errors += "watcher_execution must be MANUAL" }
    if ((Get-MetadataValue $Inbox "target_repo") -ne $TargetRepo) { $errors += "target_repo mismatch" }
    if ((Get-MetadataValue $Inbox "target_branch") -ne $script:BranchName) { $errors += "target_branch mismatch" }

    if ($status -eq "READY") {
        if ([string]::IsNullOrWhiteSpace($taskId) -or $taskId -eq "IDLE") { $errors += "READY requires a non-IDLE task_id" }
        if ((Get-MetadataValue $JobState "status") -ne "READY") { $errors += "job state status must be READY" }
        if ((Get-MetadataValue $JobState "task_id") -ne $taskId) { $errors += "job state task_id mismatch" }
        if ((Get-MetadataValue $JobState "input_path") -ne $InboxPath) { $errors += "job state input_path mismatch" }
        if ((Get-MetadataValue $JobState "input_hash_or_blob") -ne $RemoteBlob) { $errors += "job state input_hash_or_blob mismatch" }
        if ((Get-MetadataValue $Inbox "feasibility_status") -ne "FEASIBLE" -or [string]::IsNullOrWhiteSpace((Get-MetadataValue $Inbox "feasibility_ref"))) { $errors += "READY requires FEASIBLE feasibility proof" }
        $jobRepo = Get-MetadataValue $JobState "target_repo"
        $jobBranch = Get-MetadataValue $JobState "target_branch"
        if ($jobRepo -and $jobRepo -ne (Get-MetadataValue $Inbox "target_repo")) { $errors += "job state target_repo mismatch" }
        if ($jobBranch -and $jobBranch -ne (Get-MetadataValue $Inbox "target_branch")) { $errors += "job state target_branch mismatch" }
    }

    [pscustomobject]@{
        IsValid = ($errors.Count -eq 0)
        IsExecutable = ($status -eq "READY" -and $errors.Count -eq 0)
        Status = $status
        TaskId = $taskId
        Errors = $errors
    }
}

function Process-Inbox {
    $dirty = Get-DirtyLines
    if ($dirty.Count -gt 0) {
        Write-WatcherLog "BLOCKED $InboxPath because the working tree is dirty"
        Save-LocalState -Action "blocked" -Blob $script:RemoteBlob -TaskId $null -Error "dirty working tree"
        return
    }

    $runtime = Join-Path $script:StateDir "dispatch/watcher"
    New-Item -ItemType Directory -Force -Path $runtime | Out-Null
    $runtimeInbox = Join-Path $runtime "CODEX_INPUT.md"
    $runtimeState = Join-Path $runtime "CODEX_JOB_STATE.md"
    git show "$RemoteName/$script:DispatchBranch`:$InboxPath" | Set-Content $runtimeInbox -Encoding UTF8
    git show "$RemoteName/$script:DispatchBranch`:$JobStatePath" | Set-Content $runtimeState -Encoding UTF8
    $inbox = Parse-Metadata $runtimeInbox
    $jobState = Parse-Metadata $runtimeState
    $validation = Validate-Inbox -Inbox $inbox -JobState $jobState -RemoteBlob $script:RemoteBlob -TargetRepo $script:TargetRepo
    Write-WatcherLog "DISPATCH DETECTED task_id=$($validation.TaskId) status=$($validation.Status)"
    Write-WatcherLog "VALIDATION result=$(if ($validation.IsValid) { 'PASS' } else { 'FAIL' }) ready=$($validation.IsExecutable)"

    if (-not $validation.IsValid) {
        $message = $validation.Errors -join "; "
        Write-WatcherLog "BLOCKED $InboxPath validation failed: $message"
        Save-LocalState -Action "blocked" -Blob $script:RemoteBlob -TaskId $validation.TaskId -Error $message
        return
    }

    if (-not $validation.IsExecutable) {
        Write-WatcherLog "SKIPPED $InboxPath status=$($validation.Status)"
        Save-LocalState -Action "skipped" -Blob $script:RemoteBlob -TaskId $validation.TaskId
        return
    }

    Write-WatcherLog "Preview for $InboxPath task_id=$($validation.TaskId)"
    Get-Content -LiteralPath $runtimeInbox -Encoding UTF8 | Select-Object -First $PreviewLineLimit | ForEach-Object { Write-Host $_ }
    Write-WatcherLog "SYNCED $InboxPath task_id=$($validation.TaskId); open Codex and execute the task manually"
    Save-LocalState -Action $(if ($DryRun) { "sync_dry_run" } else { "synced" }) -Blob $script:RemoteBlob -TaskId $validation.TaskId
}

Set-Location -LiteralPath $RepoPath
if (-not (Test-Path -LiteralPath ".git")) { throw "Not a git repository: $RepoPath" }
$script:BranchName = $Branch
$script:DispatchBranch = $DispatchBranch
$script:TargetRepo = Get-TargetRepo
$currentBranch = (Invoke-Git -Arguments @("branch", "--show-current")).Output[0].Trim()
if ($currentBranch -ne $script:BranchName) { throw "Current branch $currentBranch does not match $script:BranchName" }
$stateDir = Join-Path $RepoPath $StateDirName
$script:StateDir = $stateDir
$logDir = Join-Path $stateDir "logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$script:LogFile = Join-Path $logDir ("watcher-" + (Get-Date).ToString("yyyyMMdd") + ".log")
$script:StateFile = Join-Path $stateDir "state.json"
$startupStatus = "REMOTE_PENDING_FETCH"
$script:LastHeartbeat = Get-Date

Write-WatcherLog "Watcher ACTIVE repo=$script:TargetRepo branch=$script:BranchName poll_interval_seconds=$PollSeconds inbox_status=$startupStatus"

do {
    $fetch = Invoke-Git -Arguments @("fetch", $RemoteName, $script:DispatchBranch) -AllowFailure
    if ($fetch.ExitCode -ne 0) {
        Write-WatcherLog "FETCH BLOCKED: $($fetch.Output -join ' ')"
        if ($Once) { break }
        Start-Sleep -Seconds $PollSeconds
        continue
    }

    $script:RemoteBlob = (Invoke-Git -Arguments @("rev-parse", "$RemoteName/$script:DispatchBranch`:$InboxPath")).Output[0].Trim()
    $state = Read-LocalState
    if ($state.last_seen_blob -ne $script:RemoteBlob) {
        Process-Inbox
    }
    if ($Once) { break }
    if (((Get-Date) - $script:LastHeartbeat).TotalSeconds -ge $HeartbeatSeconds) {
        $heartbeatStatus = "REMOTE_DISPATCH"
        Write-WatcherLog "HEARTBEAT watcher active inbox_status=$heartbeatStatus"
        $script:LastHeartbeat = Get-Date
    }
    Start-Sleep -Seconds $PollSeconds
} while ($true)
