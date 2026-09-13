param([Parameter(Mandatory=$true)][string]$Token)
$s=Get-Content (Join-Path $PSScriptRoot '..\CENTRAL\CURRENT_STATUS.md') -Raw
$next=($s -split '## Next Gate',2)[1]
if(!$Token -or $s -notmatch [regex]::Escape($Token) -or $next -notmatch [regex]::Escape($Token)){throw 'current status sync failed'}
'PASS'
