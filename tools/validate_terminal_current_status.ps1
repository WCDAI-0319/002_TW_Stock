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
        $preplanAbort = $false
        if ($pointer.terminal_manifest) {
            $candidateManifest = Get-Content -LiteralPath (Join-Path $RepoPath $pointer.terminal_manifest) -Raw | ConvertFrom-Json
            if ($candidateManifest.preplan_abort) {
                & (Get-Command python -ErrorAction Stop).Source -B (Join-Path $PSScriptRoot 'job_controller.py') verify-preplan-abort --repo $RepoPath --manifest $pointer.terminal_manifest | Out-Null
                if ($LASTEXITCODE -ne 0) { throw 'current status pre-plan abort integrity mismatch' }
                $preplanAbort = $true
                if ($pointer.job_status -ceq 'COMPLETE') { $jobComplete = 'true' }
            }
        }
        if (-not $preplanAbort -and $pointer.mainline_job -ceq 'JOB4_5' -and $pointer.job_status -ceq 'COMPLETE') {
            if ($pointer.mainline_job -cne 'JOB4_5' -or $pointer.status -cne 'COMPLETE' -or $pointer.job_status -cne 'COMPLETE' -or
                $authority.job4_5_complete -isnot [bool] -or $authority.job4_5_complete -ne $true -or
                $authority.job5_authorized -isnot [bool] -or $authority.job5_authorized -ne $false -or
                $authority.uses_2026_outcomes -isnot [bool] -or $authority.uses_2026_outcomes -ne $false -or
                -not $pointer.terminal_manifest) { throw 'current status research completion authority mismatch' }
            $manifestPath = Join-Path $RepoPath $pointer.terminal_manifest
            $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
            if ($manifest.task_id -cne $pointer.task_id -or $manifest.status -cne 'COMPLETE' -or
                $manifest.authorized_input_blob -cne $pointer.current_task.input_blob -or $manifest.base_commit -cne $pointer.base_commit) { throw 'current status research completion evidence mismatch' }
            $governanceClasses = @('governance_audit','governance_repair','repository_cleanup','architecture_cleanup','architecture_review')
            if ($pointer.current_task.task_class -cin $governanceClasses) {
                # A later governance Task inherits the immutable accepted research;
                # it must prove zero new science rather than claim a second replay.
                if (($manifest.scientific_execution_count -isnot [int] -and $manifest.scientific_execution_count -isnot [long]) -or
                    $manifest.scientific_execution_count -ne 0 -or $manifest.research_execution_occurred -isnot [bool] -or
                    $manifest.research_execution_occurred -ne $false -or $manifest.job45_research_previously_complete -isnot [bool] -or
                    $manifest.job45_research_previously_complete -ne $true -or $manifest.frozen_v62_preservation.accepted_science -ne 42) {
                    throw 'current status governance science preservation mismatch'
                }
                $base = $pointer.base_commit
                if ($base -cnotmatch '^[a-f0-9]{40}$') { throw 'current status governance base commit unavailable' }
                $baseType = & git -C $RepoPath cat-file -t $base 2>$null
                if ($LASTEXITCODE -ne 0 -or $baseType -cne 'commit') { throw 'current status governance base commit unavailable' }
                $priorText = & git -C $RepoPath show "$($base):CENTRAL/ACTIVE_JOB_CONTRACT.json" 2>$null
                if ($LASTEXITCODE -ne 0) { throw 'current status prior research authority unavailable' }
                $prior = ($priorText -join "`n") | ConvertFrom-Json
                # Governance completion preserves the original research evidence.
                # Resolve only its immutable, task-bound base chain; a historical
                # governance manifest does not claim a new science/Job completion.
                function Read-ExactJob45Json([string]$Commit, [string]$Path) {
                    if ($Commit -cnotmatch '^[a-f0-9]{40}$') { throw 'current status prior evidence commit mismatch' }
                    & git -C $RepoPath cat-file -e "$Commit^{commit}" 2>$null
                    if ($LASTEXITCODE -ne 0) {
                        & git -C $RepoPath fetch --no-tags --depth=1 origin $Commit 2>$null | Out-Null
                        if ($LASTEXITCODE -ne 0) { throw 'current status prior evidence commit unavailable' }
                    }
                    $text = & git -C $RepoPath show "$($Commit):$Path" 2>$null
                    if ($LASTEXITCODE -ne 0) { throw 'current status prior evidence unavailable' }
                    ($text -join "`n") | ConvertFrom-Json
                }
                $seen = [Collections.Generic.HashSet[string]]::new()
                while ($prior.current_task.task_class -cin $governanceClasses) {
                    if (-not $seen.Add($base)) { throw 'current status prior evidence cycle' }
                    $governancePath = "RESULTS/$($prior.task_id).json"
                    if ($prior.mainline_job -cne 'JOB4_5' -or $prior.job_status -cne 'COMPLETE' -or $prior.status -cne 'COMPLETE' -or
                        $prior.task_id -ceq $pointer.task_id -or $prior.task_id -cnotmatch '^[A-Za-z0-9][A-Za-z0-9_.-]*$' -or
                        $prior.current_task.task_id -cne $prior.task_id -or $prior.current_task.status -cne 'COMPLETE' -or
                        $prior.current_task.input_blob -cnotmatch '^[a-f0-9]{40}$' -or
                        $prior.current_task.mainline_job -cne 'JOB4_5' -or $prior.current_task.dispatch_base_commit -cne $prior.base_commit -or
                        $prior.terminal_manifest -cne $governancePath) { throw 'current status prior governance authority mismatch' }
                    $governance = Read-ExactJob45Json $base $governancePath
                    if ($governance.task_id -cne $prior.task_id -or $governance.status -cne 'COMPLETE' -or
                        $governance.authorized_input_blob -cne $prior.current_task.input_blob -or $governance.base_commit -cne $prior.base_commit -or
                        $governance.uses_2026_outcomes -isnot [bool] -or $governance.uses_2026_outcomes -ne $false -or
                        ($governance.scientific_execution_count -isnot [int] -and $governance.scientific_execution_count -isnot [long]) -or
                        $governance.scientific_execution_count -ne 0 -or $governance.research_execution_occurred -isnot [bool] -or
                        $governance.research_execution_occurred -ne $false -or $governance.job45_research_previously_complete -isnot [bool] -or
                        $governance.job45_research_previously_complete -ne $true -or
                        $governance.frozen_v62_preservation.accepted_science -ne 42 -or $governance.frozen_v62_preservation.replayed -ne 0 -or
                        $governance.frozen_v62_preservation.prior_terminal_git_blob -cne $manifest.frozen_v62_preservation.prior_terminal_git_blob -or
                        $governance.frozen_v62_preservation.historical_provenance -cne 'UNVERIFIED' -or
                        $governance.frozen_v62_preservation.full_historical_reproducibility_certified -isnot [bool] -or
                        $governance.frozen_v62_preservation.full_historical_reproducibility_certified -ne $false) {
                        throw 'current status prior governance preservation evidence mismatch'
                    }
                    $base = $governance.base_commit
                    $prior = Read-ExactJob45Json $base 'CENTRAL/ACTIVE_JOB_CONTRACT.json'
                }
                $priorPath = "RESULTS/$($prior.task_id).json"
                if ($prior.mainline_job -cne 'JOB4_5' -or $prior.job_status -cne 'COMPLETE' -or $prior.status -cne 'COMPLETE' -or
                    $prior.task_id -ceq $pointer.task_id -or $prior.task_id -cnotmatch '^[A-Za-z0-9][A-Za-z0-9_.-]*$' -or
                    $prior.current_task.task_class -cne 'research' -or $prior.current_task.task_id -cne $prior.task_id -or
                    $prior.current_task.status -cne 'COMPLETE' -or $prior.terminal_manifest -cne $priorPath) {
                    throw 'current status prior research authority mismatch'
                }
                $priorFile = Join-Path $RepoPath $priorPath
                if (-not (Test-Path -LiteralPath $priorFile -PathType Leaf) -or
                    ((Get-Item -LiteralPath $priorFile).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                    throw 'current status prior research Git binding mismatch'
                }
                $priorBlob = & git -C $RepoPath rev-parse "$($base):$priorPath" 2>$null
                if ($LASTEXITCODE -ne 0 -or $priorBlob -cnotmatch '^[a-f0-9]{40}$') { throw 'current status prior research Git binding mismatch' }
                $priorType = & git -C $RepoPath cat-file -t $priorBlob 2>$null
                if ($LASTEXITCODE -ne 0 -or $priorType -cne 'blob') { throw 'current status prior research Git binding mismatch' }
                $physicalBlob = & git -C $RepoPath hash-object "--path=$priorPath" -- $priorFile 2>$null
                if ($LASTEXITCODE -ne 0 -or $physicalBlob -cne $priorBlob -or
                    $manifest.frozen_v62_preservation.prior_terminal_git_blob -cne $priorBlob) { throw 'current status prior research Git binding mismatch' }
                $priorManifest = Get-Content -LiteralPath $priorFile -Raw | ConvertFrom-Json
                if ($priorManifest.task_id -cne $prior.task_id -or $priorManifest.status -cne 'COMPLETE' -or
                    $priorManifest.authorized_input_blob -cne $prior.current_task.input_blob -or $priorManifest.base_commit -cne $prior.base_commit -or
                    $priorManifest.job_complete -isnot [bool] -or $priorManifest.job_complete -ne $true -or
                    $priorManifest.uses_2026_outcomes -isnot [bool] -or $priorManifest.uses_2026_outcomes -ne $false -or
                    $priorManifest.frozen_v62.accepted_done -ne 42 -or $priorManifest.scientific_execution_count -ne 4) {
                    throw 'current status prior research completion evidence mismatch'
                }
            } else {
                if ($manifest.frozen_v62.accepted_done -ne 42 -or $manifest.scientific_execution_count -ne 4) { throw 'current status research completion evidence mismatch' }
                & (Get-Command python -ErrorAction Stop).Source -B (Join-Path $PSScriptRoot 'execution_planner.py') verify-closure-compatibility --repo $RepoPath --manifest $manifestPath | Out-Null
                if ($LASTEXITCODE -ne 0) { throw 'current status research completion exact compatibility authority failed' }
            }
            $jobComplete = 'true'
        }
        foreach ($line in @("Task: $($pointer.task_id)", "Task Status: $($pointer.status)", "Job: $($pointer.mainline_job)", "Job Complete: $jobComplete")) {
            if (@($s -split '\r?\n' | Where-Object { $_ -ceq $line }).Count -ne 1) { throw "current status terminal truth missing: $line" }
        }
    }
}
'PASS'
