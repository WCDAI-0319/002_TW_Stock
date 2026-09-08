param(
    [switch]$Once,
    [switch]$DryRun,
    [switch]$SyncOnly,
    [string]$RepoPath,
    [string]$Branch = "main"
)

# ============================================================
# Repo / Remote configuration
# ============================================================

if ([string]::IsNullOrWhiteSpace($RepoPath)) {
    # watcher 位於 <repo>\tools\watch_codex_input.ps1
    # 預設 repo root = script 上一層
    $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
}

$RemoteName = "origin"
$BranchName = if ([string]::IsNullOrWhiteSpace($Branch)) { "main" } else { $Branch }

# 不再寫死 GitHub repo。
# 啟動後由 git remote origin 自動解析。
$TargetRepo = $null

$InboxPaths = @(
    "CENTRAL/CODEX_INPUT.md",
    "CENTRAL/CODEX_INPUT_CONFIRM.md",
    "CENTRAL/CODEX_INPUT_AUTO.md"
)

$PollSeconds = 30
$PreviewLineLimit = 120
$StateDirName = ".codex-watcher"

$GitCommand = $null
$CodexCommand = "codex"
$CodexArguments = @("exec")


# ============================================================
# Utility
# ============================================================

function Get-IsoTimestamp {
    return (Get-Date).ToString("yyyy-MM-ddTHH:mm:ssK")
}

function Write-WatcherLog {
    param([string]$Message)

    $stamp = Get-IsoTimestamp
    $line = "[$stamp] $Message"

    Write-Host $line

    if ($script:LogDir) {
        $logFile = Join-Path $script:LogDir (
            "watcher-" + (Get-Date).ToString("yyyyMMdd") + ".log"
        )

        Add-Content `
            -LiteralPath $logFile `
            -Value $line `
            -Encoding UTF8
    }
}


# ============================================================
# Git / Codex resolution
# ============================================================

function Resolve-GitCommand {
    $pathGit = Get-Command "git" -ErrorAction SilentlyContinue

    if ($pathGit) {
        return $pathGit.Source
    }

    $candidates = @(
        "C:\Program Files\Git\cmd\git.exe",
        "C:\Program Files\Git\bin\git.exe",
        "C:\Program Files (x86)\Git\cmd\git.exe",
        "C:\Program Files (x86)\Git\bin\git.exe",
        "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\git\cmd\git.exe"
    )

    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate)) {
            return $candidate
        }
    }

    throw "Git command not found. Install Git for Windows or add git.exe to PATH."
}

function Resolve-CodexCommand {
    $pathCodex = Get-Command $CodexCommand -ErrorAction SilentlyContinue

    if ($pathCodex) {
        return $pathCodex.Source
    }

    $installRoots = @()

    if ($env:LOCALAPPDATA) {
        $installRoots += (
            Join-Path $env:LOCALAPPDATA "OpenAI\Codex\bin"
        )
    }

    if ($env:USERPROFILE) {
        $installRoots += (
            Join-Path $env:USERPROFILE "AppData\Local\OpenAI\Codex\bin"
        )
    }

    foreach ($root in $installRoots) {
        if (-not (Test-Path -LiteralPath $root)) {
            continue
        }

        $versionDirs = Get-ChildItem `
            -LiteralPath $root `
            -Directory `
            -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending

        foreach ($dir in $versionDirs) {
            $candidate = Join-Path $dir.FullName "codex.exe"

            if (Test-Path -LiteralPath $candidate) {
                return $candidate
            }
        }
    }

    throw "Codex command not found. Open Codex desktop app once or add codex.exe to PATH."
}

function Invoke-Git {
    param(
        [string[]]$Arguments,
        [switch]$AllowFailure
    )

    if (-not $script:GitCommand) {
        $script:GitCommand = Resolve-GitCommand
    }

    $output = & $script:GitCommand @Arguments 2>&1
    $exitCode = $LASTEXITCODE

    if ($exitCode -ne 0 -and -not $AllowFailure) {
        throw "$script:GitCommand $($Arguments -join ' ') failed: $($output -join [Environment]::NewLine)"
    }

    return [pscustomobject]@{
        ExitCode = $exitCode
        Output   = @($output)
    }
}

function Resolve-TargetRepo {
    $result = Invoke-Git `
        -Arguments @("remote", "get-url", $RemoteName)

    $url = (
        ($result.Output | Select-Object -First 1) -as [string]
    ).Trim()

    if ([string]::IsNullOrWhiteSpace($url)) {
        throw "Unable to resolve git remote '$RemoteName'"
    }

    # Remove optional trailing .git
    $cleanUrl = $url -replace '\.git$', ''

    # Supports:
    # https://github.com/OWNER/REPO
    # https://github.com/OWNER/REPO.git
    # git@github.com:OWNER/REPO.git
    if ($cleanUrl -match 'github\.com[:/](?<owner>[^/]+)/(?<repo>[^/]+)$') {
        return "$($matches['owner'])/$($matches['repo'])"
    }

    throw "Unable to derive target_repo from origin URL: $url"
}


# ============================================================
# Watcher state
# ============================================================

function Should-ProcessRemoteBlob {
    param(
        $InboxState,
        [string]$RemoteBlob
    )

    if ($InboxState.last_seen_blob -ne $RemoteBlob) {
        return $true
    }

    if (
        $InboxState.last_action -eq "blocked" -and
        $InboxState.last_error -match "Codex command not found"
    ) {
        return $true
    }

    return $false
}

function Read-State {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        return [pscustomobject]@{
            version = 1
            inboxes = [pscustomobject]@{}
        }
    }

    try {
        return (
            Get-Content `
                -LiteralPath $Path `
                -Raw `
                -Encoding UTF8 |
            ConvertFrom-Json
        )
    }
    catch {
        throw "Unable to parse watcher state file: $Path"
    }
}

function Get-InboxState {
    param(
        $State,
        [string]$InboxPath
    )

    if (-not $State.inboxes) {
        $State |
            Add-Member `
                -NotePropertyName inboxes `
                -NotePropertyValue ([pscustomobject]@{}) `
                -Force
    }

    $prop = $State.inboxes.PSObject.Properties[$InboxPath]

    if ($prop) {
        return $prop.Value
    }

    return [pscustomobject]@{}
}

function Set-InboxState {
    param(
        $State,
        [string]$InboxPath,
        [hashtable]$Values
    )

    if (-not $State.inboxes) {
        $State |
            Add-Member `
                -NotePropertyName inboxes `
                -NotePropertyValue ([pscustomobject]@{}) `
                -Force
    }

    $existing = Get-InboxState `
        -State $State `
        -InboxPath $InboxPath

    foreach ($key in $Values.Keys) {
        $existing |
            Add-Member `
                -NotePropertyName $key `
                -NotePropertyValue $Values[$key] `
                -Force
    }

    if ($State.inboxes.PSObject.Properties[$InboxPath]) {
        $State.inboxes.PSObject.Properties[$InboxPath].Value = $existing
    }
    else {
        $State.inboxes |
            Add-Member `
                -NotePropertyName $InboxPath `
                -NotePropertyValue $existing
    }
}

function Save-State {
    param(
        $State,
        [string]$Path
    )

    $State |
        ConvertTo-Json -Depth 8 |
        Set-Content `
            -LiteralPath $Path `
            -Encoding UTF8
}


# ============================================================
# Remote / Git state
# ============================================================

function Get-RemoteBlobHash {
    param([string]$InboxPath)

    $spec = "$RemoteName/$BranchName`:$InboxPath"

    $result = Invoke-Git `
        -Arguments @("rev-parse", $spec) `
        -AllowFailure

    if ($result.ExitCode -ne 0) {
        return $null
    }

    return (
        (($result.Output | Select-Object -First 1) -as [string]).Trim()
    )
}

function Get-DirtyLines {
    $result = Invoke-Git `
        -Arguments @("status", "--porcelain")

    $dirty = @()

    foreach ($line in $result.Output) {
        $text = ($line -as [string])

        if ([string]::IsNullOrWhiteSpace($text)) {
            continue
        }

        $path = $text.Substring(
            [Math]::Min(3, $text.Length)
        ).Trim()

        $normalized = $path -replace "\\", "/"

        if ($normalized.StartsWith("$StateDirName/")) {
            continue
        }

        $dirty += $text
    }

    return $dirty
}


# ============================================================
# Inbox parsing / validation
# ============================================================

function Parse-InboxMetadata {
    param([string[]]$Lines)

    $metadata = @{}

    foreach ($line in $Lines) {
        if ($line -match "^\s*#") {
            break
        }

        if ([string]::IsNullOrWhiteSpace($line)) {
            continue
        }

        if ($line -match "^\s*([A-Za-z0-9_]+)\s*:\s*(.*?)\s*$") {
            $metadata[$matches[1]] = $matches[2].Trim()
        }
    }

    return $metadata
}

function Get-Meta {
    param(
        [hashtable]$Metadata,
        [string]$Key
    )

    if ($Metadata.ContainsKey($Key)) {
        return $Metadata[$Key]
    }

    return $null
}

function Validate-Inbox {
    param(
        [string]$InboxPath,
        [hashtable]$Metadata
    )

    $errors = @()

    $status = Get-Meta `
        -Metadata $Metadata `
        -Key "status"

    $mode = Get-Meta `
        -Metadata $Metadata `
        -Key "watcher_execution"

    $taskId = Get-Meta `
        -Metadata $Metadata `
        -Key "task_id"

    $repo = Get-Meta `
        -Metadata $Metadata `
        -Key "target_repo"

    $branch = Get-Meta `
        -Metadata $Metadata `
        -Key "target_branch"

    $autoAuthorized = Get-Meta `
        -Metadata $Metadata `
        -Key "auto_authorized_by_user"

    if ([string]::IsNullOrWhiteSpace($status)) {
        $errors += "missing status"
    }

    if ([string]::IsNullOrWhiteSpace($mode)) {
        $errors += "missing watcher_execution"
    }

    if ($repo -ne $TargetRepo) {
        $errors += "target_repo mismatch"
    }

    if ($branch -ne $BranchName) {
        $errors += "target_branch mismatch"
    }

    if ($InboxPath -eq "CENTRAL/CODEX_INPUT.md") {
        if ($mode -ne "MANUAL") {
            $errors += "single inbox path requires watcher_execution MANUAL"
        }
    }
    elseif ($InboxPath -eq "CENTRAL/CODEX_INPUT_CONFIRM.md") {
        if ($mode -ne "CONFIRM") {
            $errors += "confirm path requires watcher_execution CONFIRM"
        }
    }
    elseif ($InboxPath -eq "CENTRAL/CODEX_INPUT_AUTO.md") {
        if ($mode -ne "AUTO") {
            $errors += "auto path requires watcher_execution AUTO"
        }

        if (
            $status -eq "READY" -and
            $autoAuthorized -ne "true"
        ) {
            $errors += "auto READY task requires auto_authorized_by_user true"
        }
    }
    else {
        $errors += "unknown inbox path"
    }

    $nonExecutable = @(
        "IDLE",
        "DONE",
        "BLOCKED",
        "SUPERSEDED"
    )

    if ($nonExecutable -contains $status) {
        return [pscustomobject]@{
            IsValid      = ($errors.Count -eq 0)
            IsExecutable = $false
            Errors       = $errors
            Status       = $status
            Mode         = $mode
            TaskId       = $taskId
        }
    }

    if ($status -ne "READY") {
        $errors += "status is not READY or known non-executable value"
    }

    if (
        [string]::IsNullOrWhiteSpace($taskId) -or
        $taskId -eq "IDLE"
    ) {
        $errors += "READY task requires non-IDLE task_id"
    }

    return [pscustomobject]@{
        IsValid      = ($errors.Count -eq 0)
        IsExecutable = (
            $errors.Count -eq 0 -and
            $status -eq "READY"
        )
        Errors       = $errors
        Status       = $status
        Mode         = $mode
        TaskId       = $taskId
    }
}

function Validate-ManualDispatchTransaction {
    param(
        [hashtable]$InboxMetadata,
        [hashtable]$JobStateMetadata,
        [string]$InboxBlobHash,
        [string]$InboxPath = "CENTRAL/CODEX_INPUT.md"
    )

    $errors = @()

    $inboxTaskId = Get-Meta `
        -Metadata $InboxMetadata `
        -Key "task_id"

    $inboxStatus = Get-Meta `
        -Metadata $InboxMetadata `
        -Key "status"

    $inboxMode = Get-Meta `
        -Metadata $InboxMetadata `
        -Key "watcher_execution"

    $inboxRepo = Get-Meta `
        -Metadata $InboxMetadata `
        -Key "target_repo"

    $inboxBranch = Get-Meta `
        -Metadata $InboxMetadata `
        -Key "target_branch"

    $jobTaskId = Get-Meta `
        -Metadata $JobStateMetadata `
        -Key "task_id"

    $jobStatus = Get-Meta `
        -Metadata $JobStateMetadata `
        -Key "status"

    $jobInputPath = Get-Meta `
        -Metadata $JobStateMetadata `
        -Key "input_path"

    $jobInputHash = Get-Meta `
        -Metadata $JobStateMetadata `
        -Key "input_hash_or_blob"

    $jobRepo = Get-Meta `
        -Metadata $JobStateMetadata `
        -Key "target_repo"

    $jobBranch = Get-Meta `
        -Metadata $JobStateMetadata `
        -Key "target_branch"

    if ($jobStatus -eq "RUNNING") {
        $errors += "RUNNING blocks manual dispatch overwrite"
    }

    if ($inboxStatus -ne "READY") {
        $errors += "manual dispatch inbox status must be READY"
    }

    if ($inboxMode -ne "MANUAL") {
        $errors += "manual dispatch inbox watcher_execution must be MANUAL"
    }

    if ($jobStatus -ne "READY") {
        $errors += "manual dispatch job state status must be READY"
    }

    if (
        [string]::IsNullOrWhiteSpace($inboxTaskId) -or
        $inboxTaskId -eq "IDLE"
    ) {
        $errors += "manual dispatch inbox requires non-IDLE task_id"
    }

    if ($inboxTaskId -ne $jobTaskId) {
        $errors += "task_id mismatch"
    }

    if ($jobInputPath -ne $InboxPath) {
        $errors += "input_path mismatch"
    }

    if ([string]::IsNullOrWhiteSpace($InboxBlobHash)) {
        $errors += "missing inbox blob hash"
    }
    elseif ($jobInputHash -ne $InboxBlobHash) {
        $errors += "input_hash_or_blob mismatch"
    }

    if ($inboxRepo -ne $TargetRepo) {
        $errors += "target_repo mismatch"
    }

    if ($inboxBranch -ne $BranchName) {
        $errors += "target_branch mismatch"
    }

    if (
        -not [string]::IsNullOrWhiteSpace($jobRepo) -and
        $jobRepo -ne $inboxRepo
    ) {
        $errors += "job target_repo mismatch"
    }

    if (
        -not [string]::IsNullOrWhiteSpace($jobBranch) -and
        $jobBranch -ne $inboxBranch
    ) {
        $errors += "job target_branch mismatch"
    }

    return [pscustomobject]@{
        IsValid       = ($errors.Count -eq 0)
        Errors        = $errors
        TaskId        = $inboxTaskId
        InboxBlobHash = $InboxBlobHash
        JobStatus     = $jobStatus
    }
}


# ============================================================
# Preview / Codex execution
# ============================================================

function Show-Preview {
    param(
        [string]$InboxPath,
        [string[]]$Lines,
        [hashtable]$Metadata
    )

    Write-WatcherLog "Preview for $InboxPath"

    Write-WatcherLog (
        "task_id=$(Get-Meta -Metadata $Metadata -Key 'task_id'); " +
        "status=$(Get-Meta -Metadata $Metadata -Key 'status'); " +
        "mode=$(Get-Meta -Metadata $Metadata -Key 'watcher_execution')"
    )

    $preview = $Lines |
        Select-Object -First $PreviewLineLimit

    foreach ($line in $preview) {
        Write-Host $line
    }

    if ($Lines.Count -gt $PreviewLineLimit) {
        Write-Host "... preview truncated at $PreviewLineLimit lines ..."
    }
}

function Invoke-CodexForInbox {
    param([string]$InboxPath)

    $codexPath = Resolve-CodexCommand

    $prompt = @"
Read $InboxPath and execute it exactly.

Do not paste the inbox contents back into chat.
Follow the Execution Rules and Safety Constraints inside the inbox file.
Keep final response under 300 words unless blocked.
"@

    $timestamp = (Get-Date).ToString("yyyyMMdd-HHmmss")
    $safeName = ($InboxPath -replace "[\\/:\s]", "_")

    $codexLog = Join-Path `
        $script:LogDir `
        "codex-$timestamp-$safeName.log"

    if ($DryRun) {
        Write-WatcherLog (
            "DRY RUN: would launch $codexPath " +
            "$($CodexArguments -join ' ') for $InboxPath"
        )

        return [pscustomobject]@{
            ExitCode = 0
            LogPath  = $codexLog
            DryRun   = $true
        }
    }

    Write-WatcherLog (
        "Launching Codex for $InboxPath; output log: $codexLog"
    )

    & $codexPath @CodexArguments $prompt *> $codexLog

    $exitCode = $LASTEXITCODE

    return [pscustomobject]@{
        ExitCode = $exitCode
        LogPath  = $codexLog
        DryRun   = $false
    }
}

function Sync-InboxOnly {
    param(
        [string]$InboxPath,
        [string]$RemoteBlob,
        $State,
        [string]$StateFile,
        $Validation
    )

    $action = if ($DryRun) {
        "sync_dry_run"
    }
    else {
        "synced"
    }

    Write-WatcherLog (
        "SYNC ONLY: $action $InboxPath " +
        "task_id=$($Validation.TaskId); " +
        "open Codex manually and type: do job"
    )

    Set-InboxState `
        -State $State `
        -InboxPath $InboxPath `
        -Values @{
            last_seen_blob      = $RemoteBlob
            last_task_id        = $Validation.TaskId
            last_synced_task_id = $Validation.TaskId
            last_sync_timestamp = Get-IsoTimestamp
            last_action         = $action
        }

    Save-State `
        -State $State `
        -Path $StateFile
}


# ============================================================
# Inbox processing
# ============================================================

function Process-Inbox {
    param(
        [string]$InboxPath,
        [string]$RemoteBlob,
        $State,
        [string]$StateFile
    )

    $dirty = Get-DirtyLines

    if ($dirty.Count -gt 0) {
        Write-WatcherLog (
            "BLOCKED $InboxPath because working tree has " +
            "local changes outside $StateDirName"
        )

        Set-InboxState `
            -State $State `
            -InboxPath $InboxPath `
            -Values @{
                last_blocked_blob = $RemoteBlob
                last_action       = "blocked"
                last_error        = "dirty working tree"
                last_timestamp    = Get-IsoTimestamp
            }

        Save-State `
            -State $State `
            -Path $StateFile

        return
    }

    if (-not $DryRun) {
        Invoke-Git `
            -Arguments @(
                "pull",
                "--ff-only",
                $RemoteName,
                $BranchName
            ) |
            Out-Null
    }
    else {
        Write-WatcherLog (
            "DRY RUN: would pull --ff-only " +
            "$RemoteName $BranchName"
        )
    }

    if (-not (Test-Path -LiteralPath $InboxPath)) {
        throw "Pulled inbox path does not exist locally: $InboxPath"
    }

    $lines = Get-Content `
        -LiteralPath $InboxPath `
        -Encoding UTF8

    $metadata = Parse-InboxMetadata `
        -Lines $lines

    $validation = Validate-Inbox `
        -InboxPath $InboxPath `
        -Metadata $metadata

    if (-not $validation.IsValid) {
        Write-WatcherLog (
            "BLOCKED $InboxPath validation failed: " +
            "$($validation.Errors -join '; ')"
        )

        Set-InboxState `
            -State $State `
            -InboxPath $InboxPath `
            -Values @{
                last_seen_blob = $RemoteBlob
                last_task_id   = $validation.TaskId
                last_action    = "blocked"
                last_error     = (
                    $validation.Errors -join "; "
                )
                last_timestamp = Get-IsoTimestamp
            }

        Save-State `
            -State $State `
            -Path $StateFile

        return
    }

    if (-not $validation.IsExecutable) {
        Write-WatcherLog (
            "SKIPPED $InboxPath status=$($validation.Status)"
        )

        Set-InboxState `
            -State $State `
            -InboxPath $InboxPath `
            -Values @{
                last_seen_blob = $RemoteBlob
                last_task_id   = $validation.TaskId
                last_action    = "skipped"
                last_timestamp = Get-IsoTimestamp
            }

        Save-State `
            -State $State `
            -Path $StateFile

        return
    }

    Show-Preview `
        -InboxPath $InboxPath `
        -Lines $lines `
        -Metadata $metadata

    if (
        $SyncOnly -or
        $InboxPath -eq "CENTRAL/CODEX_INPUT.md"
    ) {
        Sync-InboxOnly `
            -InboxPath $InboxPath `
            -RemoteBlob $RemoteBlob `
            -State $State `
            -StateFile $StateFile `
            -Validation $validation

        return
    }

    if ($validation.Mode -eq "CONFIRM") {
        Write-WatcherLog (
            "CONFIRM waiting for local YES for $InboxPath " +
            "task_id=$($validation.TaskId)"
        )

        $answer = Read-Host "Type exact YES to launch Codex"

        if ($answer -ne "YES") {
            Write-WatcherLog (
                "SKIPPED $InboxPath because local confirmation was not YES"
            )

            Set-InboxState `
                -State $State `
                -InboxPath $InboxPath `
                -Values @{
                    last_seen_blob = $RemoteBlob
                    last_task_id   = $validation.TaskId
                    last_action    = "skipped"
                    last_timestamp = Get-IsoTimestamp
                }

            Save-State `
                -State $State `
                -Path $StateFile

            return
        }
    }
    else {
        Write-WatcherLog (
            "AUTO validated for $InboxPath; launching without local YES"
        )
    }

    try {
        $launch = Invoke-CodexForInbox `
            -InboxPath $InboxPath
    }
    catch {
        Write-WatcherLog (
            "BLOCKED $InboxPath launch failed: $($_.Exception.Message)"
        )

        Set-InboxState `
            -State $State `
            -InboxPath $InboxPath `
            -Values @{
                last_seen_blob = $RemoteBlob
                last_task_id   = $validation.TaskId
                last_action    = "blocked"
                last_error     = $_.Exception.Message
                last_timestamp = Get-IsoTimestamp
            }

        Save-State `
            -State $State `
            -Path $StateFile

        return
    }

    Set-InboxState `
        -State $State `
        -InboxPath $InboxPath `
        -Values @{
            last_seen_blob          = $RemoteBlob
            last_executed_task_id   = $validation.TaskId
            last_execution_timestamp = Get-IsoTimestamp
            last_exit_code          = $launch.ExitCode
            last_action             = if ($launch.DryRun) {
                "dry_run"
            }
            else {
                "completed"
            }
            last_log_path           = $launch.LogPath
        }

    Save-State `
        -State $State `
        -Path $StateFile

    Write-WatcherLog (
        "Completed $InboxPath " +
        "task_id=$($validation.TaskId) " +
        "exit_code=$($launch.ExitCode)"
    )
}


# ============================================================
# Initialization
# ============================================================

Set-Location -LiteralPath $RepoPath

if (-not (Test-Path -LiteralPath ".git")) {
    throw "Not a git repository: $RepoPath"
}

$script:GitCommand = Resolve-GitCommand

# Dynamically derive GitHub owner/repo from origin.
$TargetRepo = Resolve-TargetRepo

$currentBranch = (
    Invoke-Git `
        -Arguments @(
            "branch",
            "--show-current"
        )
).Output[0].Trim()

if ($currentBranch -ne $BranchName) {
    throw (
        "Current branch $currentBranch does not match " +
        "configured branch $BranchName"
    )
}

$script:StateDir = Join-Path `
    $RepoPath `
    $StateDirName

$script:LogDir = Join-Path `
    $script:StateDir `
    "logs"

New-Item `
    -ItemType Directory `
    -Force `
    -Path $script:LogDir |
    Out-Null

$stateFile = Join-Path `
    $script:StateDir `
    "state.json"

Write-WatcherLog (
    "Starting watcher " +
    "repo=$RepoPath " +
    "target_repo=$TargetRepo " +
    "branch=$BranchName " +
    "dry_run=$DryRun"
)


# ============================================================
# Main watcher loop
# ============================================================

do {
    $state = Read-State `
        -Path $stateFile

    $fetch = Invoke-Git `
        -Arguments @(
            "fetch",
            $RemoteName,
            $BranchName
        ) `
        -AllowFailure

    if ($fetch.ExitCode -ne 0) {
        Write-WatcherLog (
            "FETCH BLOCKED: $($fetch.Output -join ' ')"
        )

        if ($Once) {
            break
        }

        Start-Sleep `
            -Seconds $PollSeconds

        continue
    }

    foreach ($inboxPath in $InboxPaths) {
        $remoteBlob = Get-RemoteBlobHash `
            -InboxPath $inboxPath

        if ([string]::IsNullOrWhiteSpace($remoteBlob)) {
            Write-WatcherLog (
                "BLOCKED $inboxPath because remote blob is missing"
            )

            continue
        }

        $inboxState = Get-InboxState `
            -State $state `
            -InboxPath $inboxPath

        if (
            -not (
                Should-ProcessRemoteBlob `
                    -InboxState $inboxState `
                    -RemoteBlob $remoteBlob
            )
        ) {
            continue
        }

        Write-WatcherLog (
            "Detected remote inbox change " +
            "path=$inboxPath blob=$remoteBlob"
        )

        Process-Inbox `
            -InboxPath $inboxPath `
            -RemoteBlob $remoteBlob `
            -State $state `
            -StateFile $stateFile
    }

    if ($Once) {
        break
    }

    Start-Sleep `
        -Seconds $PollSeconds

} while ($true)