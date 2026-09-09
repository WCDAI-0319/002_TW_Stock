param(
    [switch]$Once,
    [switch]$DryRun,
    [switch]$SyncOnly,
    [string]$RepoPath,
    [string]$Branch = "main"
)

if ([string]::IsNullOrWhiteSpace($RepoPath)) {
    $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
}

$RemoteName = "origin"
$BranchName = if ([string]::IsNullOrWhiteSpace($Branch)) { "main" } else { $Branch }
$TargetRepo = $null
$InboxPath = "CENTRAL/CODEX_INPUT.md"
$JobStatePath = "CENTRAL/CODEX_JOB_STATE.md"
$PollSeconds = 30
$PreviewLineLimit = 120
$StateDirName = ".codex-watcher"
$GitCommand = $null
$CodexCommand = "codex"
$CodexArguments = @("exec")

function Get-IsoTimestamp {
    return (Get-Date).ToString("yyyy-MM-ddTHH:mm:ssK")
}

function Write-WatcherLog {
    param([string]$Message)

    $line = "[$(Get-IsoTimestamp)] $Message"
    Write-Host $line

    if ($script:LogDir) {
        $logFile = Join-Path $script:LogDir ("watcher-" + (Get-Date).ToString("yyyyMMdd") + ".log")
        Add-Content -LiteralPath $logFile -Value $line -Encoding UTF8
    }
}

function Resolve-GitCommand {
    $pathGit = Get-Command "git" -ErrorAction SilentlyContinue
    if ($pathGit) { return $pathGit.Source }

    $candidates = @(
        "C:\Program Files\Git\cmd\git.exe",
        "C:\Program Files\Git\bin\git.exe",
        "C:\Program Files (x86)\Git\cmd\git.exe",
        "C:\Program Files (x86)\Git\bin\git.exe",
        "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\git\cmd\git.exe"
    )

    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate)) { return $candidate }
    }

    throw "Git command not found. Install Git for Windows or add git.exe to PATH."
}

function Resolve-CodexCommand {
    $pathCodex = Get-Command $CodexCommand -ErrorAction SilentlyContinue
    if ($pathCodex) { return $pathCodex.Source }

    $installRoots = @()
    if ($env:LOCALAPPDATA) {
        $installRoots += (Join-Path $env:LOCALAPPDATA "OpenAI\Codex\bin")
    }
    if ($env:USERPROFILE) {
        $installRoots += (Join-Path $env:USERPROFILE "AppData\Local\OpenAI\Codex\bin")
    }

    foreach ($root in $installRoots) {
        if (-not (Test-Path -LiteralPath $root)) { continue }
        $versionDirs = Get-ChildItem -LiteralPath $root -Directory -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending
        foreach ($dir in $versionDirs) {
            $candidate = Join-Path $dir.FullName "codex.exe"
            if (Test-Path -LiteralPath $candidate) { return $candidate }
        }
    }

    throw "Codex command not found. Open Codex desktop app once or add codex.exe to PATH."
}

function Invoke-Git {
    param(
        [string[]]$Arguments,
        [switch]$AllowFailure
    )

    if (-not $script:GitCommand) { $script:GitCommand = Resolve-GitCommand }

    $output = & $script:GitCommand @Arguments 2>&1
    $exitCode = $LASTEXITCODE

    if ($exitCode -ne 0 -and -not $AllowFailure) {
        throw "$script:GitCommand $($Arguments -join ' ') failed: $($output -join [Environment]::NewLine)"
    }

    return [pscustomobject]@{
        ExitCode = $exitCode
        Output = @($output)
    }
}

function Resolve-TargetRepo {
    $result = Invoke-Git -Arguments @("remote", "get-url", $RemoteName)
    $url = (($result.Output | Select-Object -First 1) -as [string]).Trim()
    if ([string]::IsNullOrWhiteSpace($url)) { throw "Unable to resolve git remote '$RemoteName'" }

    $cleanUrl = $url -replace '\.git$', ''
    if ($cleanUrl -match 'github\.com[:/](?<owner>[^/]+)/(?<repo>[^/]+)$') {
        return "$($matches['owner'])/$($matches['repo'])"
    }

    throw "Unable to derive target_repo from origin URL: $url"
}

function Read-State {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        return [pscustomobject]@{ version = 2; inbox = [pscustomobject]@{} }
    }

    try {
        $state = Get-Content -LiteralPath $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        if (-not $state.inbox) {
            $state | Add-Member -NotePropertyName inbox -NotePropertyValue ([pscustomobject]@{}) -Force
        }
        return $state
    }
    catch {
        throw "Unable to parse watcher state file: $Path"
    }
}

function Save-State {
    param($State, [string]$Path)
    $State | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $Path -Encoding UTF8
}

function Set-StateValues {
    param($State, [hashtable]$Values)

    if (-not $State.inbox) {
        $State | Add-Member -NotePropertyName inbox -NotePropertyValue ([pscustomobject]@{}) -Force
    }

    foreach ($key in $Values.Keys) {
        $State.inbox | Add-Member -NotePropertyName $key -NotePropertyValue $Values[$key] -Force
    }
}

function Should-ProcessRemoteBlob {
    param($InboxState, [string]$RemoteBlob)

    if ($InboxState.last_seen_blob -ne $RemoteBlob) { return $true }
    if ($InboxState.last_action -eq "blocked" -and $InboxState.last_error -match "Codex command not found") {
        return $true
    }
    return $false
}

function Get-RemoteBlobHash {
    $spec = "$RemoteName/$BranchName`:$InboxPath"
    $result = Invoke-Git -Arguments @("rev-parse", $spec) -AllowFailure
    if ($result.ExitCode -ne 0) { return $null }
    return ((($result.Output | Select-Object -First 1) -as [string]).Trim())
}

function Get-DirtyLines {
    $result = Invoke-Git -Arguments @("status", "--porcelain")
    $dirty = @()

    foreach ($line in $result.Output) {
        $text = ($line -as [string])
        if ([string]::IsNullOrWhiteSpace($text)) { continue }
        $path = $text.Substring([Math]::Min(3, $text.Length)).Trim() -replace "\\", "/"
        if ($path.StartsWith("$StateDirName/")) { continue }
        $dirty += $text
    }

    return $dirty
}

function Parse-Metadata {
    param([string[]]$Lines)

    $metadata = @{}
    foreach ($line in $Lines) {
        if ($line -match "^\s*#") { break }
        if ([string]::IsNullOrWhiteSpace($line)) { continue }
        if ($line -match "^\s*([A-Za-z0-9_]+)\s*:\s*(.*?)\s*$") {
            $metadata[$matches[1]] = $matches[2].Trim()
        }
    }
    return $metadata
}

function Get-Meta {
    param([hashtable]$Metadata, [string]$Key)
    if ($Metadata.ContainsKey($Key)) { return $Metadata[$Key] }
    return $null
}

function Validate-Inbox {
    param([hashtable]$Metadata)

    $errors = @()
    $status = Get-Meta $Metadata "status"
    $mode = Get-Meta $Metadata "watcher_execution"
    $taskId = Get-Meta $Metadata "task_id"
    $repo = Get-Meta $Metadata "target_repo"
    $branch = Get-Meta $Metadata "target_branch"

    if ([string]::IsNullOrWhiteSpace($status)) { $errors += "missing status" }
    if ($mode -ne "MANUAL") { $errors += "watcher_execution must be MANUAL" }
    if ($repo -ne $TargetRepo) { $errors += "target_repo mismatch" }
    if ($branch -ne $BranchName) { $errors += "target_branch mismatch" }

    $nonExecutable = @("IDLE", "DONE", "BLOCKED", "SUPERSEDED")
    if ($nonExecutable -contains $status) {
        return [pscustomobject]@{
            IsValid = ($errors.Count -eq 0)
            IsExecutable = $false
            Errors = $errors
            Status = $status
            TaskId = $taskId
        }
    }

    if ($status -ne "READY") { $errors += "status must be READY or a known non-executable state" }
    if ([string]::IsNullOrWhiteSpace($taskId) -or $taskId -eq "IDLE") {
        $errors += "READY requires non-IDLE task_id"
    }

    return [pscustomobject]@{
        IsValid = ($errors.Count -eq 0)
        IsExecutable = ($errors.Count -eq 0 -and $status -eq "READY")
        Errors = $errors
        Status = $status
        TaskId = $taskId
    }
}

function Validate-Transaction {
    param(
        [hashtable]$InboxMetadata,
        [hashtable]$JobMetadata,
        [string]$InboxBlobHash
    )

    $errors = @()
    $inboxTaskId = Get-Meta $InboxMetadata "task_id"
    $jobTaskId = Get-Meta $JobMetadata "task_id"
    $jobStatus = Get-Meta $JobMetadata "status"
    $jobInputPath = Get-Meta $JobMetadata "input_path"
    $jobInputHash = Get-Meta $JobMetadata "input_hash_or_blob"
    $jobRepo = Get-Meta $JobMetadata "target_repo"
    $jobBranch = Get-Meta $JobMetadata "target_branch"

    if ($jobStatus -ne "READY") { $errors += "job state status must be READY" }
    if ($jobTaskId -ne $inboxTaskId) { $errors += "task_id mismatch" }
    if ($jobInputPath -ne $InboxPath) { $errors += "input_path mismatch" }
    if ([string]::IsNullOrWhiteSpace($InboxBlobHash)) { $errors += "missing inbox blob hash" }
    elseif ($jobInputHash -ne $InboxBlobHash) { $errors += "input_hash_or_blob mismatch" }
    if ($jobRepo -ne $TargetRepo) { $errors += "job target_repo mismatch" }
    if ($jobBranch -ne $BranchName) { $errors += "job target_branch mismatch" }

    return [pscustomobject]@{
        IsValid = ($errors.Count -eq 0)
        Errors = $errors
        TaskId = $inboxTaskId
    }
}

function Show-Preview {
    param([string[]]$Lines, [hashtable]$Metadata)

    Write-WatcherLog "Preview for $InboxPath"
    Write-WatcherLog "task_id=$(Get-Meta $Metadata 'task_id'); status=$(Get-Meta $Metadata 'status'); mode=MANUAL"

    $preview = $Lines | Select-Object -First $PreviewLineLimit
    foreach ($line in $preview) { Write-Host $line }
    if ($Lines.Count -gt $PreviewLineLimit) {
        Write-Host "... preview truncated at $PreviewLineLimit lines ..."
    }
}

function Invoke-CodexForInbox {
    $codexPath = Resolve-CodexCommand
    $prompt = @"
Read $InboxPath and execute it exactly.

Do not paste the inbox contents back into chat.
Follow the Execution Rules and Safety Constraints inside the inbox file.
Keep final response under 300 words unless blocked.
"@

    $timestamp = (Get-Date).ToString("yyyyMMdd-HHmmss")
    $logPath = Join-Path $script:LogDir "codex-$timestamp-CENTRAL_CODEX_INPUT.md.log"

    if ($DryRun) {
        Write-WatcherLog "DRY RUN: would launch $codexPath $($CodexArguments -join ' ') for $InboxPath"
        return [pscustomobject]@{ ExitCode = 0; LogPath = $logPath; DryRun = $true }
    }

    Write-WatcherLog "Launching Codex for $InboxPath; output log: $logPath"
    & $codexPath @CodexArguments $prompt *> $logPath
    return [pscustomobject]@{ ExitCode = $LASTEXITCODE; LogPath = $logPath; DryRun = $false }
}

function Process-Inbox {
    param($State, [string]$StateFile)

    Invoke-Git -Arguments @("fetch", $RemoteName, $BranchName) | Out-Null
    $remoteBlob = Get-RemoteBlobHash
    if ([string]::IsNullOrWhiteSpace($remoteBlob)) {
        throw "Unable to resolve remote blob for $InboxPath"
    }

    if (-not (Should-ProcessRemoteBlob $State.inbox $remoteBlob)) { return }

    $dirty = Get-DirtyLines
    if ($dirty.Count -gt 0) {
        $message = "Working tree is dirty; refusing to sync or execute: $($dirty -join '; ')"
        Write-WatcherLog $message
        Set-StateValues $State @{ last_seen_blob = $remoteBlob; last_action = "blocked"; last_error = $message; last_timestamp = Get-IsoTimestamp }
        Save-State $State $StateFile
        return
    }

    $pull = Invoke-Git -Arguments @("pull", "--ff-only", $RemoteName, $BranchName) -AllowFailure
    if ($pull.ExitCode -ne 0) {
        $message = "git pull --ff-only failed: $($pull.Output -join [Environment]::NewLine)"
        Write-WatcherLog $message
        Set-StateValues $State @{ last_seen_blob = $remoteBlob; last_action = "blocked"; last_error = $message; last_timestamp = Get-IsoTimestamp }
        Save-State $State $StateFile
        return
    }

    $lines = Get-Content -LiteralPath (Join-Path $RepoPath $InboxPath) -Encoding UTF8
    $metadata = Parse-Metadata $lines
    $validation = Validate-Inbox $metadata

    if (-not $validation.IsValid) {
        $message = "Invalid Codex inbox: $($validation.Errors -join '; ')"
        Write-WatcherLog $message
        Set-StateValues $State @{ last_seen_blob = $remoteBlob; last_action = "blocked"; last_error = $message; last_timestamp = Get-IsoTimestamp }
        Save-State $State $StateFile
        return
    }

    if (-not $validation.IsExecutable) {
        Write-WatcherLog "No executable Codex task: status=$($validation.Status)"
        Set-StateValues $State @{ last_seen_blob = $remoteBlob; last_task_id = $validation.TaskId; last_action = "idle"; last_error = $null; last_timestamp = Get-IsoTimestamp }
        Save-State $State $StateFile
        return
    }

    $jobLines = Get-Content -LiteralPath (Join-Path $RepoPath $JobStatePath) -Encoding UTF8
    $jobMetadata = Parse-Metadata $jobLines
    $transaction = Validate-Transaction $metadata $jobMetadata $remoteBlob

    if (-not $transaction.IsValid) {
        $message = "Invalid Codex transaction: $($transaction.Errors -join '; ')"
        Write-WatcherLog $message
        Set-StateValues $State @{ last_seen_blob = $remoteBlob; last_task_id = $validation.TaskId; last_action = "blocked"; last_error = $message; last_timestamp = Get-IsoTimestamp }
        Save-State $State $StateFile
        return
    }

    Show-Preview $lines $metadata

    if ($SyncOnly) {
        Write-WatcherLog "SYNC ONLY: task synced; open Codex manually when ready. task_id=$($validation.TaskId)"
        Set-StateValues $State @{ last_seen_blob = $remoteBlob; last_task_id = $validation.TaskId; last_action = "synced"; last_error = $null; last_timestamp = Get-IsoTimestamp }
        Save-State $State $StateFile
        return
    }

    try {
        $result = Invoke-CodexForInbox
        $action = if ($result.ExitCode -eq 0) { "executed" } else { "failed" }
        $errorText = if ($result.ExitCode -eq 0) { $null } else { "Codex exit code $($result.ExitCode); log=$($result.LogPath)" }
        Set-StateValues $State @{ last_seen_blob = $remoteBlob; last_task_id = $validation.TaskId; last_action = $action; last_error = $errorText; last_timestamp = Get-IsoTimestamp; last_log = $result.LogPath }
        Save-State $State $StateFile
        Write-WatcherLog "Codex finished with exit code $($result.ExitCode)"
    }
    catch {
        $message = $_.Exception.Message
        Write-WatcherLog "Codex execution blocked: $message"
        Set-StateValues $State @{ last_seen_blob = $remoteBlob; last_task_id = $validation.TaskId; last_action = "blocked"; last_error = $message; last_timestamp = Get-IsoTimestamp }
        Save-State $State $StateFile
    }
}

Set-Location -LiteralPath $RepoPath
$script:GitCommand = Resolve-GitCommand
$TargetRepo = Resolve-TargetRepo

$stateDir = Join-Path $RepoPath $StateDirName
$script:LogDir = Join-Path $stateDir "logs"
$stateFile = Join-Path $stateDir "state.json"
New-Item -ItemType Directory -Force -Path $script:LogDir | Out-Null

Write-WatcherLog "Watcher started for $TargetRepo branch=$BranchName inbox=$InboxPath"
if ($SyncOnly) { Write-WatcherLog "Mode: SyncOnly" }
elseif ($DryRun) { Write-WatcherLog "Mode: DryRun" }
else { Write-WatcherLog "Mode: Execute" }

while ($true) {
    try {
        $state = Read-State $stateFile
        Process-Inbox $state $stateFile
    }
    catch {
        Write-WatcherLog "Watcher error: $($_.Exception.Message)"
    }

    if ($Once) { break }
    Start-Sleep -Seconds $PollSeconds
}
