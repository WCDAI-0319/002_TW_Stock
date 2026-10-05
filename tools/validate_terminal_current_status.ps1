param(
    [Parameter(Mandatory=$true)][string]$Token,
    [string]$RepoPath
)
if (-not $RepoPath) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path }
$s=Get-Content (Join-Path $RepoPath 'CENTRAL\CURRENT_STATUS.md') -Raw
$next=($s -split '## Next Gate',2)[1]
if(!$Token -or $s -notmatch [regex]::Escape($Token) -or $next -notmatch [regex]::Escape($Token)){throw 'current status sync failed'}
$pointerPath = Join-Path $RepoPath 'CENTRAL/ACTIVE_JOB_CONTRACT.json'
if (Test-Path -LiteralPath $pointerPath) {
    $pointer = Get-Content -LiteralPath $pointerPath -Raw | ConvertFrom-Json
    if ($pointer.current_task.intent_schema -ceq 'EXECUTION_INTENT_V1') {
        $authority = Get-Content -LiteralPath (Join-Path $RepoPath 'CENTRAL/MAINLINE_AUTHORIZATION.json') -Raw | ConvertFrom-Json
        if ($pointer.status -cnotin @('COMPLETE','BLOCKED','FAILED') -or $pointer.current_task.status -cne $pointer.status -or
            $pointer.current_task.task_id -cne $pointer.task_id -or $pointer.current_task.mainline_job -cne $pointer.mainline_job -or
            $pointer.current_task.dispatch_base_commit -cne $pointer.base_commit -or $pointer.current_task.input_blob -cnotmatch '^[a-f0-9]{40}$' -or
            $null -ne $authority.active_task_id -or $authority.mainline_job -cne $pointer.mainline_job) { throw 'current status terminal ownership sync failed' }
        foreach ($line in @("Task: $($pointer.task_id)", "Task Status: $($pointer.status)", "Job: $($pointer.mainline_job)", "Job Complete: false")) {
            if (@($s -split '\r?\n' | Where-Object { $_ -ceq $line }).Count -ne 1) { throw "current status terminal truth missing: $line" }
        }
    }
}
'PASS'
