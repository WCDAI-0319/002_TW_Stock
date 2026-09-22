param([Parameter(Mandatory=$true)][string]$TaskId,[Parameter(Mandatory=$true)][string]$InputBlob,[Parameter(Mandatory=$true)][string]$Reason,[string]$RepoPath)
& (Join-Path $PSScriptRoot 'set_executor_status.ps1') -Action INTERRUPT -TaskId $TaskId -InputBlob $InputBlob -Reason $Reason -RepoPath $RepoPath
