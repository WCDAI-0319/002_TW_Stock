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
        $jobComplete = 'false'
        if ($pointer.mainline_job -ceq 'JOB4_5' -and $pointer.job_status -ceq 'COMPLETE') {
            if ($pointer.mainline_job -cne 'JOB4_5' -or $pointer.status -cne 'COMPLETE' -or $pointer.job_status -cne 'COMPLETE' -or
                $authority.job4_5_complete -isnot [bool] -or $authority.job4_5_complete -ne $true -or
                $authority.job5_authorized -isnot [bool] -or $authority.job5_authorized -ne $false -or
                $authority.uses_2026_outcomes -isnot [bool] -or $authority.uses_2026_outcomes -ne $false -or
                -not $pointer.terminal_manifest) { throw 'current status research completion authority mismatch' }
            $manifestPath = Join-Path $RepoPath $pointer.terminal_manifest
            $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
            if ($manifest.task_id -cne $pointer.task_id -or $manifest.status -cne 'COMPLETE' -or
                $manifest.authorized_input_blob -cne $pointer.current_task.input_blob -or $manifest.base_commit -cne $pointer.base_commit -or
                $manifest.frozen_v62.accepted_done -ne 42 -or $manifest.scientific_execution_count -ne 4) { throw 'current status research completion evidence mismatch' }
            & (Get-Command python -ErrorAction Stop).Source -B (Join-Path $PSScriptRoot 'execution_planner.py') verify-closure-compatibility --repo $RepoPath --manifest $manifestPath | Out-Null
            if ($LASTEXITCODE -ne 0) { throw 'current status research completion exact compatibility authority failed' }
            $jobComplete = 'true'
        }
        foreach ($line in @("Task: $($pointer.task_id)", "Task Status: $($pointer.status)", "Job: $($pointer.mainline_job)", "Job Complete: $jobComplete")) {
            if (@($s -split '\r?\n' | Where-Object { $_ -ceq $line }).Count -ne 1) { throw "current status terminal truth missing: $line" }
        }
    }
}
'PASS'
