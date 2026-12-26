<#
.SYNOPSIS
    Analyze last session from reflection log
.DESCRIPTION
    Reads jengo-knowledge-private/logs/reflection.log.md and extracts
    patterns and warnings from the most recent session entry.
    Returns an object with .patterns and .warnings arrays.
.PARAMETER Silent
    Suppress console output
#>
param([switch]$Silent)

# Load path resolver
. "$PSScriptRoot\..\..\scripts\path-resolver.ps1"

$reflectionLog = Join-Path $KnowledgeDir "logs\reflection.log.md"

# Return structure
$result = [PSCustomObject]@{
    patterns = @()
    warnings = @()
    summary  = ""
    date     = ""
}

if (-not (Test-Path $reflectionLog)) {
    return $result
}

try {
    $lines = Get-Content $reflectionLog -ErrorAction Stop

    # Find the last session block (starts with "## YYYY-MM-DD")
    $lastHeaderIdx = -1
    for ($i = $lines.Count - 1; $i -ge 0; $i--) {
        if ($lines[$i] -match '^## \d{4}-\d{2}-\d{2}') {
            $lastHeaderIdx = $i
            break
        }
    }

    if ($lastHeaderIdx -lt 0) { return $result }

    # Extract the last session block
    $sessionLines = $lines[$lastHeaderIdx..($lines.Count - 1)]

    # Parse date
    if ($sessionLines[0] -match '^## (\d{4}-\d{2}-\d{2})') {
        $result.date = $Matches[1]
    }

    # Extract summary (first bold **SESSION TYPE** or first non-empty line after header)
    foreach ($line in $sessionLines[1..([math]::Min(5, $sessionLines.Count-1))]) {
        if ($line -match '\*\*(.+?)\*\*' -and $line -match 'SESSION TYPE') {
            $result.summary = $line -replace '\*\*', '' | ForEach-Object { $_.Trim() }
            break
        }
    }

    # Extract PATTERN: lines
    $patterns = @()
    foreach ($line in $sessionLines) {
        if ($line -match '^\*\*PATTERN:') {
            $text = $line -replace '^\*\*PATTERN:\*\*\s*', '' | ForEach-Object { $_.Trim() }
            if ($text) { $patterns += $text }
        } elseif ($line -match '^- \*\*PATTERN') {
            $text = $line -replace '^- \*\*PATTERN[^*]*\*\*\s*', '' | ForEach-Object { $_.Trim() }
            if ($text) { $patterns += $text }
        }
    }
    $result.patterns = $patterns

    # Extract WARNING / CRITICAL lines
    $warnings = @()
    foreach ($line in $sessionLines) {
        if ($line -match '(WARNING|CRITICAL|FAILED|ERROR):' -and $line.Length -lt 200) {
            $text = $line.Trim()
            if ($text -and $text -notmatch '^\s*#') { $warnings += $text }
        }
    }
    $result.warnings = $warnings | Select-Object -First 5  # cap at 5

    if (-not $Silent -and ($patterns.Count -gt 0 -or $warnings.Count -gt 0)) {
        Write-Host "        Last session ($($result.date)): $($patterns.Count) patterns, $($warnings.Count) warnings" -ForegroundColor DarkGray
    }
}
catch {
    # Non-fatal - just return empty result
}

return $result
