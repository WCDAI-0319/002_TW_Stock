param(
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][ValidateSet('COMPLETE', 'BLOCKED', 'FAILED')][string]$Status,
    [Parameter(Mandatory = $true)][string]$Evidence,
    [Parameter(Mandatory = $true)][string]$InputBlob
)

$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root

# This is the only final-main-push path: validate all terminal evidence before
# staging or pushing, then verify the exact pushed SHA before ACK.
$input = git show origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md
$tokenMatch = @($input | Select-String '^terminal_status_sync_token:\s*(.+)$')
$token = if ($tokenMatch.Count -eq 1) { $tokenMatch[0].Matches[0].Groups[1].Value.Trim() } else { '' }
& (Join-Path $PSScriptRoot 'validate_terminal_evidence.ps1') -RepoPath $root -TaskId $TaskId -Status $Status -Evidence $Evidence -TerminalStatusSyncToken $token
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:prepush_validation_failed' }

git add -- $Evidence
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    git commit -m "terminal evidence $TaskId $Status"
    if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:evidence_commit_failed' }
    git push origin main
    if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:main_push_failed' }
}

git fetch origin main gpt-dispatch
if ((git rev-parse HEAD) -ne (git rev-parse origin/main)) { throw 'NOT_TERMINAL:main_remote_verify_failed' }

& (Join-Path $PSScriptRoot 'ack_dispatch.ps1') -TaskId $TaskId -Status $Status -InputBlob $InputBlob -BlockerEvidence $(if ($Status -ne 'COMPLETE') { $Evidence } else { $null })
if ($LASTEXITCODE -ne 0) { throw 'NOT_TERMINAL:ack_failed' }

git fetch origin gpt-dispatch
$state = [string](git show origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md)
if ($state -notmatch "status: $Status") { throw 'NOT_TERMINAL:ack_remote_verify_failed' }
'TERMINAL:' + $Status
