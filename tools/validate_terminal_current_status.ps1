param(
    [Parameter(Mandatory=$true)][string]$Token,
    [string]$RepoPath
)
if (-not $RepoPath) { $RepoPath = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path }
$s=Get-Content (Join-Path $RepoPath 'CENTRAL\CURRENT_STATUS.md') -Raw
$next=($s -split '## Next Gate',2)[1]
if(!$Token -or $s -notmatch [regex]::Escape($Token) -or $next -notmatch [regex]::Escape($Token)){throw 'current status sync failed'}
'PASS'
