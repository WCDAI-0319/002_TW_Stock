param(
    [Parameter(Mandatory = $true)][ValidateSet("INTERRUPT", "PENDING", "CONTINUE")][string]$Action,
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][string]$InputBlob,
    [string]$Reason,
    [string]$CheckpointSha,
    [string]$RepoPath,
    [string]$ExpectedDispatchHead,
    [string]$ExpectedThreadId,
    [string]$ExpectedMainBase,
    [switch]$PassThru
)

if (-not $RepoPath) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path }
Set-Location -LiteralPath $RepoPath
function Invoke-CheckedGit {
    $output = & git @args
    if ($LASTEXITCODE -ne 0) { throw "executor activity native git failed: $($args -join ' ')" }
    $output
}
function Quote-HookLiteral([string]$Value) {
    $single = [string][char]39
    $double = [string][char]34
    $single + $Value.Replace($single, ($single + $double + $single + $double + $single)) + $single
}

function Invoke-ExactActivityPush([string]$Work, [string]$NewHead, [string]$OldHead, [string]$Ref) {
    # Native pre-push receives the advertised remote old OID. Receive-pack
    # atomically checks that same OID when applying the ordinary non-force push.
    if ((Invoke-CheckedGit -C $Work rev-parse "$NewHead^" ).Trim() -ne $OldHead) { throw 'executor activity literal parent mismatch' }
    $originalHook = (Invoke-CheckedGit -C $Work rev-parse --path-format=absolute --git-path hooks/pre-push).Trim()
    $guardRoot = "$Work.push-guard"
    New-Item -ItemType Directory -Path $guardRoot -ErrorAction Stop | Out-Null
    $hook = @(
        '#!/bin/sh',
        ('expected_old=' + (Quote-HookLiteral $OldHead)),
        ('expected_new=' + (Quote-HookLiteral $NewHead)),
        ('expected_ref=' + (Quote-HookLiteral $Ref)),
        ('original_hook=' + (Quote-HookLiteral ($originalHook -replace '\\','/'))),
        ('input_file=' + (Quote-HookLiteral (($guardRoot + '/advertised-input') -replace '\\','/'))),
        'cat > "$input_file" || exit 91',
        'seen=0',
        'while read -r local_ref local_oid remote_ref remote_oid; do',
        '  if [ "$remote_ref" != "$expected_ref" ] || [ "$remote_oid" != "$expected_old" ] || [ "$local_oid" != "$expected_new" ]; then',
        '    echo "executor activity advertised ref/OID changed; no push" >&2; exit 92',
        '  fi',
        '  seen=$((seen+1))',
        'done < "$input_file"',
        '[ "$seen" -eq 1 ] || exit 93',
        'if [ -x "$original_hook" ]; then "$original_hook" "$@" < "$input_file" || exit $?; fi',
        'exit 0'
    ) -join "`n"
    [System.IO.File]::WriteAllText((Join-Path $guardRoot 'pre-push'), $hook + "`n", (New-Object System.Text.UTF8Encoding($false)))
    # Per-command configuration; never replace an existing hook or persistent
    # configuration, bypass verification, use force, or push mutable HEAD.
    Invoke-CheckedGit -C $Work -c "core.hooksPath=$guardRoot" push origin "$NewHead`:$Ref"
}
$branch = "gpt-dispatch"
Invoke-CheckedGit fetch origin $branch
$validatedDispatchHead = (Invoke-CheckedGit rev-parse "origin/$branch").Trim()
if ($ExpectedDispatchHead -or $ExpectedThreadId -or $ExpectedMainBase) {
    if (-not $ExpectedDispatchHead -or -not $ExpectedThreadId -or -not $ExpectedMainBase) { throw 'executor activity expected ownership must be complete' }
    if ($validatedDispatchHead -ne $ExpectedDispatchHead) { throw 'executor activity expected transaction changed' }
}
$remoteBlob = (Invoke-CheckedGit rev-parse "origin/$branch`:CENTRAL/CODEX_INPUT.md").Trim()
if ($remoteBlob -ne $InputBlob) { throw "dispatch input blob mismatch" }
$input = Invoke-CheckedGit show "origin/$branch`:CENTRAL/CODEX_INPUT.md"
$state = Invoke-CheckedGit show "origin/$branch`:CENTRAL/CODEX_JOB_STATE.md"
if (@($state | Select-String "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1 -or
    @($state | Select-String "^running_input_blob:\s*$InputBlob$").Count -ne 1) { throw 'executor activity exact RUNNING task/input mismatch' }
$ownedThread = @($state | Select-String '^executor_thread_id:\s*(.+)$')
if ($ownedThread.Count -ne 1 -or @($input | Where-Object { $_ -eq $ownedThread[0].Line }).Count -ne 1) { throw 'executor activity original thread mismatch' }
if (($input | Select-String "^task_id:\s*$([regex]::Escape($TaskId))$").Count -ne 1) { throw "dispatch task mismatch" }
if (($input | Select-String '^status:\s*READY$').Count -ne 1 -or ($state | Select-String '^status:\s*RUNNING$').Count -ne 1) { throw "dispatch is not an active RUNNING task" }
$ownedBase = @($state | Select-String '^running_main_base:\s*([0-9a-f]{40})$')
if ($ownedBase.Count -ne 1 -or (Invoke-CheckedGit rev-parse "origin/$branch").Trim() -ne $validatedDispatchHead) { throw 'executor activity checked transaction/base changed' }
if ($ExpectedDispatchHead) {
    foreach ($line in @("executor_thread_id: $ExpectedThreadId", "running_main_base: $ExpectedMainBase")) {
        if (@($state | Where-Object { $_ -eq $line }).Count -ne 1) { throw 'executor activity caller ownership mismatch' }
    }
    foreach ($line in @("executor_thread_id: $ExpectedThreadId", "dispatch_base_commit: $ExpectedMainBase")) {
        if (@($input | Where-Object { $_ -eq $line }).Count -ne 1) { throw 'executor activity caller input ownership mismatch' }
    }
}
$current = @($state | Select-String '^executor_status:\s*(ACTIVE|INTERRUPTED|PENDING)$')
$currentValue = if ($current.Count -eq 1) { $current[0].Matches[0].Groups[1].Value } else { "ACTIVE" }
if ($Action -eq "PENDING" -and $currentValue -notin @("ACTIVE", "INTERRUPTED")) { throw "executor is not at a user-decision boundary" }
if ($Action -eq "INTERRUPT" -and $currentValue -notin @("ACTIVE","INTERRUPTED")) { throw "executor is not interruptible" }
if ($Action -eq "CONTINUE" -and $currentValue -notin @("PENDING","INTERRUPTED")) { throw "executor is not resumable" }
if ($Action -in @("PENDING", "INTERRUPT") -and [string]::IsNullOrWhiteSpace($Reason)) { throw "$Action requires an exact yield reason" }
if ($Action -eq "INTERRUPT") {
    Invoke-CheckedGit fetch origin main
    $remoteMain = (Invoke-CheckedGit rev-parse origin/main).Trim()
    if ([string]::IsNullOrWhiteSpace($CheckpointSha)) { $CheckpointSha = $remoteMain }
    if ($CheckpointSha -ne $remoteMain) { throw "INTERRUPT checkpoint must equal latest origin/main SHA" }
}
if ($Action -eq "CONTINUE") {
    Invoke-CheckedGit fetch origin main
    $CheckpointSha = (Invoke-CheckedGit rev-parse origin/main).Trim()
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
Invoke-CheckedGit worktree add --detach $work $validatedDispatchHead | Out-Null
try {
    if ((Invoke-CheckedGit -C $work rev-parse HEAD).Trim() -ne $validatedDispatchHead -or
        (Invoke-CheckedGit -C $work rev-parse 'HEAD:CENTRAL/CODEX_INPUT.md').Trim() -ne $InputBlob) { throw 'executor activity pinned input changed' }
    $statePath = Join-Path $work "CENTRAL/CODEX_JOB_STATE.md"
    $workState = @(Get-Content -LiteralPath $statePath)
    foreach ($line in @('status: RUNNING', "task_id: $TaskId", "running_input_blob: $InputBlob", $ownedThread[0].Line, $ownedBase[0].Line)) {
        if (@($workState | Where-Object { $_ -eq $line }).Count -ne 1) { throw 'executor activity pinned ownership mismatch' }
    }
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
    Invoke-CheckedGit -C $work add CENTRAL/CODEX_JOB_STATE.md
    Invoke-CheckedGit -C $work commit -m "set executor $TaskId $next" | Out-Null
    $expectedActivityHead = (Invoke-CheckedGit -C $work rev-parse HEAD).Trim()
    if ((Invoke-CheckedGit -C $work rev-parse "$expectedActivityHead^" ).Trim() -ne $validatedDispatchHead) { throw 'executor activity parent mismatch' }
    Invoke-ExactActivityPush $work $expectedActivityHead $validatedDispatchHead "refs/heads/$branch"
    Invoke-CheckedGit fetch origin $branch
    if ((Invoke-CheckedGit rev-parse "origin/$branch").Trim() -ne $expectedActivityHead -or
        (Invoke-CheckedGit rev-parse "origin/$branch`:CENTRAL/CODEX_INPUT.md").Trim() -ne $InputBlob) { throw 'executor activity durable transaction/input moved' }
    $durable = @(Invoke-CheckedGit show "origin/$branch`:CENTRAL/CODEX_JOB_STATE.md")
    foreach ($line in @("status: RUNNING", "task_id: $TaskId", "running_input_blob: $InputBlob", "executor_status: $next", $ownedThread[0].Line, $ownedBase[0].Line)) {
        if (@($durable | Where-Object { $_ -eq $line }).Count -ne 1) { throw 'executor activity durable ownership mismatch' }
    }
    Invoke-CheckedGit worktree remove $work | Out-Null
} catch {
    throw "executor activity failed; preserve owned recovery worktree $work : $($_.Exception.Message)"
}
if ($PassThru) {
    [pscustomobject]@{verified=$true; dispatch_head=$expectedActivityHead; executor_status=$next; checkpoint=$CheckpointSha; task_id=$TaskId; input_blob=$InputBlob; base=$ownedBase[0].Matches[0].Groups[1].Value; executor_thread_id=$ownedThread[0].Matches[0].Groups[1].Value}
}
