param()

$ErrorActionPreference = 'Stop'
$tool = Join-Path $PSScriptRoot 'set_executor_status.ps1'
$ackTool = Join-Path $PSScriptRoot 'ack_dispatch.ps1'
$testRoot = Join-Path $env:TEMP ("tw-stock-executor-lifecycle-" + [guid]::NewGuid().ToString('N'))
$remote = Join-Path $testRoot 'remote.git'
$work = Join-Path $testRoot 'work'
$taskId = 'TEST-EXECUTOR-LIFECYCLE'
$originalLocation = Get-Location

function Require([bool]$Condition, [string]$Message) {
    if (-not $Condition) { throw $Message }
}

try {
    New-Item -ItemType Directory -Force -Path $testRoot | Out-Null
    git init --bare --initial-branch=main $remote | Out-Null
    git clone $remote $work | Out-Null
    git -C $work config user.email 'executor-test@example.invalid'
    git -C $work config user.name 'executor lifecycle test'
    New-Item -ItemType Directory -Force -Path (Join-Path $work 'CENTRAL') | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $work 'CENTRAL/CODEX_INPUT.md'), "status: READY`ntask_id: $taskId`n", (New-Object System.Text.UTF8Encoding($false)))
    [System.IO.File]::WriteAllText((Join-Path $work 'CENTRAL/CODEX_JOB_STATE.md'), "status: RUNNING`ntask_id: $taskId`nexecutor_status: ACTIVE`n", (New-Object System.Text.UTF8Encoding($false)))
    git -C $work add CENTRAL
    git -C $work commit -m 'fixture main' | Out-Null
    git -C $work push -u origin main | Out-Null
    git -C $work checkout -b gpt-dispatch | Out-Null
    git -C $work commit --allow-empty -m 'fixture dispatch' | Out-Null
    git -C $work push -u origin gpt-dispatch | Out-Null
    $mainBefore = (git -C $work rev-parse origin/main).Trim()
    $blob = (git -C $work rev-parse 'origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md').Trim()

    $missingReasonRejected = $false
    try { & $tool -Action PENDING -TaskId $taskId -InputBlob $blob -RepoPath $work } catch { $missingReasonRejected = $true }
    Require $missingReasonRejected 'PENDING without an exact reason must fail.'

    & $tool -Action PENDING -TaskId $taskId -InputBlob $blob -Reason 'need exact user decision' -RepoPath $work
    $state = [string](git -C $work show 'origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
    Require ($state -match 'executor_status: PENDING') 'PENDING transition failed.'
    Require ($state -match 'executor_note: need exact user decision') 'PENDING note was not persisted.'

    & $tool -Action CONTINUE -TaskId $taskId -InputBlob $blob -RepoPath $work
    $state = [string](git -C $work show 'origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
    Require ($state -match 'executor_status: ACTIVE') 'CONTINUE must resume the same RUNNING task as ACTIVE.'
    Require ($state -match 'executor_note: executor resumed and continues in the current control flow') 'CONTINUE did not document active execution.'

    $missingDetachedReasonRejected = $false
    try { & $tool -Action PENDING -TaskId $taskId -InputBlob $blob -RepoPath $work } catch { $missingDetachedReasonRejected = $true }
    Require $missingDetachedReasonRejected 'PENDING without an exact reason must fail after resume.'

    & $tool -Action PENDING -TaskId $taskId -InputBlob $blob -Reason 'detached flow reached a user decision' -RepoPath $work
    $state = [string](git -C $work show 'origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
    Require ($state -match 'executor_status: PENDING') 'INTERRUPTED -> PENDING transition failed.'

    & $tool -Action CONTINUE -TaskId $taskId -InputBlob $blob -RepoPath $work
    $state = [string](git -C $work show 'origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
    Require ($state -match 'executor_status: ACTIVE') 'CONTINUE from PENDING must resume the same RUNNING task as ACTIVE.'

    & $tool -Action INTERRUPT -TaskId $taskId -InputBlob $blob -Reason 'resumable session boundary' -RepoPath $work
    $state = [string](git -C $work show 'origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
    Require ($state -match 'status: RUNNING') 'Activity transition changed dispatch lifecycle.'
    Require ($state -match 'executor_status: INTERRUPTED') 'INTERRUPT transition failed.'
    Require ($state -match "executor_checkpoint: $mainBefore") 'INTERRUPT did not persist remote main checkpoint.'
    Require ((git -C $work rev-parse origin/main).Trim() -eq $mainBefore) 'Activity transition changed main.'

    git -C $work checkout main | Out-Null
    [System.IO.File]::WriteAllText((Join-Path $work 'evidence.md'), "$taskId COMPLETE", (New-Object System.Text.UTF8Encoding($false)))
    git -C $work add evidence.md
    git -C $work commit -m 'fixture terminal evidence' | Out-Null
    git -C $work push origin main | Out-Null
    & $ackTool -TaskId $taskId -Status COMPLETE -InputBlob $blob -RepoPath $work -TestMode
    $state = [string](git -C $work show 'origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
    Require ($state -match 'status: COMPLETE') 'Terminal ACK did not complete the dispatch state.'
    Require ($state -notmatch 'executor_note:') 'Terminal ACK did not clear the yield note.'
    Require ($state -notmatch 'executor_checkpoint:') 'Terminal ACK did not clear the yield checkpoint.'
    'PASS: executor lifecycle transitions preserve the RUNNING lock/main until terminal ACK and clear yield notes.'
} finally {
    Set-Location -LiteralPath $originalLocation
    if (Test-Path -LiteralPath $testRoot) { Remove-Item -LiteralPath $testRoot -Recurse -Force }
}
