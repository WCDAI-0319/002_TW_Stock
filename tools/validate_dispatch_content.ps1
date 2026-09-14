param(
    [Parameter(Mandatory = $true)][string]$InputPath,
    [Parameter(Mandatory = $true)][string[]]$AuthorityPath,
    [switch]$ValidateRequiredSkills
)

function Normalize-Line([string]$Line) {
    return (($Line -replace '^\s*[-*]\s*', '' -replace '\s+', ' ').Trim())
}

function Get-Metadata([string]$Path) {
    $result = @{}
    foreach ($line in Get-Content -LiteralPath $Path -Encoding UTF8) {
        if ($line -match '^\s*#') { break }
        if ($line -match '^\s*([A-Za-z0-9_]+)\s*:\s*(.*?)\s*$') { $result[$matches[1]] = $matches[2].Trim() }
    }
    return $result
}

if ($ValidateRequiredSkills) {
    $metadata = Get-Metadata $InputPath
    $base = $metadata['dispatch_base_commit']
    if ([string]::IsNullOrWhiteSpace($base)) { throw 'required-skills validation requires dispatch_base_commit' }
    foreach ($skillPath in @($metadata['required_skills'] -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })) {
        git cat-file -e "$base`:$skillPath" 2>$null
        if ($LASTEXITCODE -ne 0) { throw "required safety skill is absent at dispatch base: $skillPath" }
    }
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
