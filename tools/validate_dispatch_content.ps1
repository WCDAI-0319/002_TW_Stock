param(
    [Parameter(Mandatory = $true)][string]$InputPath,
    [Parameter(Mandatory = $true)][string[]]$AuthorityPath
)

function Normalize-Line([string]$Line) {
    return (($Line -replace '^\s*[-*]\s*', '' -replace '\s+', ' ').Trim())
}

$dispatchLines = @(Get-Content -LiteralPath $InputPath | ForEach-Object { Normalize-Line $_ } | Where-Object { $_.Length -ge 32 })
$authorityLines = @()
foreach ($path in $AuthorityPath) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "authority path missing: $path" }
    $authorityLines += @(Get-Content -LiteralPath $path | ForEach-Object { Normalize-Line $_ } | Where-Object { $_.Length -ge 32 })
}
$authoritySet = @{}
foreach ($line in $authorityLines) { $authoritySet[$line] = $true }
$matches = @($dispatchLines | Where-Object { $authoritySet.ContainsKey($_) } | Select-Object -Unique)
[pscustomobject]@{
    status = if ($matches.Count) { "FAIL" } else { "PASS" }
    verbatim_authority_lines = $matches.Count
    matches = @($matches)
} | ConvertTo-Json -Compress
if ($matches.Count) { exit 1 }
