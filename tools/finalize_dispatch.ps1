param([Parameter(Mandatory=$true)][string]$TaskId,[Parameter(Mandatory=$true)][ValidateSet('COMPLETE','BLOCKED','FAILED')][string]$Status,[Parameter(Mandatory=$true)][string]$Evidence,[Parameter(Mandatory=$true)][string]$InputBlob)
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path; Set-Location $root
if(-not(Test-Path $Evidence)){throw 'NOT_TERMINAL:evidence_missing'}
$text=Get-Content $Evidence -Raw
if($text -notmatch [regex]::Escape($TaskId) -or $text -notmatch $Status){throw 'NOT_TERMINAL:evidence_invalid'}
 $input=(git show origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md);$token=($input|Select-String '^terminal_status_sync_token:\s*(.+)$').Matches.Groups[1].Value;if($token){try{& (Join-Path $PSScriptRoot 'validate_terminal_current_status.ps1') -Token $token}catch{throw 'NOT_TERMINAL:current_status_sync_failed'}}
git add $Evidence; git diff --cached --quiet; if($LASTEXITCODE -ne 0){git commit -m "terminal evidence $TaskId $Status"; git push origin main; if($LASTEXITCODE -ne 0){throw 'NOT_TERMINAL:main_push_failed'}}
git fetch origin main gpt-dispatch; if((git rev-parse HEAD) -ne (git rev-parse origin/main)){throw 'NOT_TERMINAL:main_remote_verify_failed'}
& (Join-Path $PSScriptRoot 'ack_dispatch.ps1') -TaskId $TaskId -Status $Status -InputBlob $InputBlob -BlockerEvidence $(if($Status -ne 'COMPLETE'){$Evidence}else{$null})
if($LASTEXITCODE -ne 0){throw 'NOT_TERMINAL:ack_failed'}
git fetch origin gpt-dispatch; $state=[string](git show origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md); if($state -notmatch "status: $Status"){throw 'NOT_TERMINAL:ack_remote_verify_failed'}
"TERMINAL:$Status"
