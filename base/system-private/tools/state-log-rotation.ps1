<#
.SYNOPSIS
    Automatic log rotation for consciousness state files to prevent unbounded growth

.DESCRIPTION
    Prevents thermodynamic efficiency degradation by truncating log files when they exceed thresholds.
    Called automatically during startup and periodically during long sessions.

    Pattern 226 (Gateway Model): Signal persists in FILES, not logs. Trust persistent files.


# Path resolver for legacy C:\scripts paths
function Resolve-JengoPath {
    param([string]$LegacyPath)
    & "$PSScriptRoot\resolve-jengo-path.ps1" -LegacyPath $LegacyPath
}

.NOTES
    Created: 2026-04-05
    Part of: Thermodynamic Efficiency Fix
    Target: Maintain <15MB state, <100 lines/day logs, >10% efficiency
#>

param(
    [switch]$Silent
)

$statePath = "$(Resolve-JengoPath "agentidentity/state")"
$archivePath = "$statePath\archive\rotation-$(Get-Date -Format 'yyyy-MM-dd-HHmmss')"

# Thresholds (lines)
$thresholds = @{
    'homeostatic-feelings-state.json' = 100
    'bridge-activity.jsonl' = 100
    'goal-transduction.jsonl' = 200
    'persuadability-assessments.jsonl' = 100
    'outcome-tracking.jsonl' = 100
    'skills-usage-log.jsonl' = 100
}

$rotated = @()

foreach ($file in $thresholds.Keys) {
    $filePath = Join-Path $statePath $file
    if (-not (Test-Path $filePath)) { continue }

    $lineCount = (Get-Content $filePath -Raw | Measure-Object -Line).Lines
    $threshold = $thresholds[$file]

    if ($lineCount -gt $threshold) {
        # Archive full file
        if (-not (Test-Path $archivePath)) {
            New-Item -ItemType Directory -Path $archivePath -Force | Out-Null
        }
        Copy-Item $filePath "$archivePath\$file"

        # Truncate to threshold
        $content = Get-Content $filePath -Tail $threshold
        Set-Content $filePath $content

        $rotated += @{
            File = $file
            Before = $lineCount
            After = $threshold
            Reduction = [math]::Round(($lineCount - $threshold) / $lineCount * 100, 1)
        }

        if (-not $Silent) {
            Write-Host "Rotated $file`: $lineCount to $threshold lines ($($rotated[-1].Reduction)% reduction)" -ForegroundColor Green
        }
    }
}

if ($rotated.Count -eq 0 -and -not $Silent) {
    Write-Host "State log rotation: All files within thresholds" -ForegroundColor Cyan
}

return $rotated
