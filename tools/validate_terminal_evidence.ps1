param(
    [Parameter(Mandatory = $true)][string]$TaskId,
    [Parameter(Mandatory = $true)][ValidateSet('COMPLETE', 'BLOCKED', 'FAILED')][string]$Status,
    [Parameter(Mandatory = $true)][string]$Evidence,
    [string]$TerminalStatusSyncToken,
    [string]$RepoPath
)

if (-not $RepoPath) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path }
$evidencePath = if ([System.IO.Path]::IsPathRooted($Evidence)) { $Evidence } else { Join-Path $RepoPath $Evidence }
if (-not (Test-Path -LiteralPath $evidencePath -PathType Leaf)) { throw 'NOT_TERMINAL:evidence_missing' }

$text = Get-Content -LiteralPath $evidencePath -Raw
if ($text -notmatch [regex]::Escape($TaskId) -or $text -notmatch [regex]::Escape($Status)) {
    throw 'NOT_TERMINAL:evidence_invalid'
}

if ($TerminalStatusSyncToken) {
    try {
        & (Join-Path $PSScriptRoot 'validate_terminal_current_status.ps1') -Token $TerminalStatusSyncToken -RepoPath $RepoPath
    } catch {
        throw 'NOT_TERMINAL:current_status_sync_failed'
    }
}

'PASS'
