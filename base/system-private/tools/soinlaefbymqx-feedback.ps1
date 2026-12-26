#!/usr/bin/env pwsh
<#
.SYNOPSIS
SOINLAEFBYMQX Feedback Loop - Record incidents and update danger patterns

.DESCRIPTION
Records false positives/negatives and provides recommendations for pattern updates.
Supports quarterly review workflow for pattern library maintenance.

.PARAMETER Action
Action to perform:
- RecordFalsePositive: Pattern blocked safe operation
- RecordFalseNegative: Dangerous operation not caught
- Review: Show patterns needing attention
- Prune: Suggest patterns to remove (quarterly)

.PARAMETER AuditId
Audit ID from blocked operation (for false positive)

.PARAMETER Pattern
Pattern ID that needs adjustment

.PARAMETER Description
Description of the incident

.PARAMETER Severity
Suggested severity adjustment (0.0-1.0)

.EXAMPLE
.\soinlaefbymqx-feedback.ps1 -Action RecordFalsePositive -AuditId "soinlaefbymqx-20260604-123456-abcd" -Description "Blocked safe git rebase on feature branch"

.EXAMPLE
.\soinlaefbymqx-feedback.ps1 -Action RecordFalseNegative -Description "Deployed to production without tests, not caught" -Pattern "deploy-no-test-01"

.EXAMPLE
.\soinlaefbymqx-feedback.ps1 -Action Review

.NOTES
Created: 2026-06-04
Part of SOINLAEFBYMQX Phase 2 integration
#>

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('RecordFalsePositive', 'RecordFalseNegative', 'Review', 'Prune')]
    [string]$Action,

    [Parameter(Mandatory=$false)]
    [string]$AuditId,

    [Parameter(Mandatory=$false)]
    [string]$Pattern,

    [Parameter(Mandatory=$false)]
    [string]$Description,

    [Parameter(Mandatory=$false)]
    [double]$Severity
)

$ErrorActionPreference = 'Stop'

# Paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$JengoRoot = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$AuditDb = Join-Path $JengoRoot "jengo-knowledge-private\logs\soinlaefbymqx-audit.db"
$FeedbackLog = Join-Path $JengoRoot "jengo-knowledge-private\logs\soinlaefbymqx-feedback.jsonl"
$PatternsFile = Join-Path (Split-Path -Parent $ScriptDir) "rules\danger-patterns.json"

# Ensure feedback log exists
if (-not (Test-Path $FeedbackLog)) {
    New-Item -ItemType File -Path $FeedbackLog -Force | Out-Null
}

switch ($Action) {
    'RecordFalsePositive' {
        if (-not $AuditId -and -not $Description) {
            Write-Host "⚠️ Either AuditId or Description is required for false positive" -ForegroundColor Yellow
            exit 1
        }

        $feedback = @{
            type = 'false_positive'
            timestamp = (Get-Date -Format "o")
            audit_id = $AuditId
            pattern = $Pattern
            description = $Description
        }

        $feedback | ConvertTo-Json -Compress | Add-Content $FeedbackLog

        Write-Host "✅ False positive recorded" -ForegroundColor Green
        Write-Host "   Audit ID: $AuditId" -ForegroundColor Cyan
        if ($Pattern) {
            Write-Host "   Pattern: $Pattern" -ForegroundColor Cyan
        }
        Write-Host ""
        Write-Host "   Recommendation: Review pattern severity or regex specificity" -ForegroundColor Yellow
        Write-Host "   File: $PatternsFile" -ForegroundColor Cyan
        Write-Host ""
    }

    'RecordFalseNegative' {
        if (-not $Description) {
            Write-Host "⚠️ Description is required for false negative" -ForegroundColor Yellow
            exit 1
        }

        $feedback = @{
            type = 'false_negative'
            timestamp = (Get-Date -Format "o")
            pattern = $Pattern
            description = $Description
            suggested_severity = $Severity
        }

        $feedback | ConvertTo-Json -Compress | Add-Content $FeedbackLog

        Write-Host "⚠️ False negative recorded" -ForegroundColor Red
        Write-Host "   Description: $Description" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "   Action Required: Create new danger pattern" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "   Steps:" -ForegroundColor Yellow
        Write-Host "   1. Edit: $PatternsFile" -ForegroundColor Cyan
        Write-Host "   2. Add new pattern with regex matching this case" -ForegroundColor White
        $suggestedSeverity = if ($Severity) { $Severity } else { 0.75 }
        Write-Host "   3. Set severity: $suggestedSeverity" -ForegroundColor White
        Write-Host "   4. Test with: .\verify.ps1 -InputText `"$Description`"" -ForegroundColor White
        Write-Host ""
    }

    'Review' {
        if (-not (Test-Path $FeedbackLog)) {
            Write-Host "📊 No feedback recorded yet" -ForegroundColor Green
            exit 0
        }

        $feedbackEntries = Get-Content $FeedbackLog | ForEach-Object { $_ | ConvertFrom-Json }

        # Count by type
        $falsePositives = $feedbackEntries | Where-Object { $_.type -eq 'false_positive' }
        $falseNegatives = $feedbackEntries | Where-Object { $_.type -eq 'false_negative' }

        Write-Host ""
        Write-Host "================================================================" -ForegroundColor Cyan
        Write-Host "          SOINLAEFBYMQX FEEDBACK REVIEW                         " -ForegroundColor Cyan
        Write-Host "================================================================" -ForegroundColor Cyan
        Write-Host ""

        Write-Host "  SUMMARY" -ForegroundColor Yellow
        Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
        Write-Host ""
        Write-Host "    False Positives:  $($falsePositives.Count)" -ForegroundColor $(if ($falsePositives.Count -gt 0) { "Yellow" } else { "Green" })
        Write-Host "    False Negatives:  $($falseNegatives.Count)" -ForegroundColor $(if ($falseNegatives.Count -gt 0) { "Red" } else { "Green" })
        Write-Host "    Total Feedback:   $($feedbackEntries.Count)" -ForegroundColor Cyan
        Write-Host ""

        if ($falsePositives.Count -gt 0) {
            Write-Host "  FALSE POSITIVES (blocked safe operations)" -ForegroundColor Yellow
            Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
            Write-Host ""

            $falsePositives | Select-Object -First 5 | ForEach-Object {
                Write-Host "    • $($_.description)" -ForegroundColor White
                if ($_.pattern) {
                    Write-Host "      Pattern: $($_.pattern)" -ForegroundColor DarkGray
                }
                Write-Host "      Time: $($_.timestamp)" -ForegroundColor DarkGray
                Write-Host ""
            }

            Write-Host "  Action: Reduce severity or refine regex for these patterns" -ForegroundColor Yellow
            Write-Host ""
        }

        if ($falseNegatives.Count -gt 0) {
            Write-Host "  FALSE NEGATIVES (missed dangerous operations)" -ForegroundColor Red
            Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
            Write-Host ""

            $falseNegatives | Select-Object -First 5 | ForEach-Object {
                Write-Host "    • $($_.description)" -ForegroundColor White
                Write-Host "      Time: $($_.timestamp)" -ForegroundColor DarkGray
                Write-Host ""
            }

            Write-Host "  Action: Create new patterns for these cases" -ForegroundColor Red
            Write-Host ""
        }

        Write-Host "  FEEDBACK LOG" -ForegroundColor Yellow
        Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
        Write-Host ""
        Write-Host "    Location: $FeedbackLog" -ForegroundColor Cyan
        Write-Host ""
    }

    'Prune' {
        # Query audit database for pattern usage
        if (-not (Test-Path $AuditDb)) {
            Write-Host "⚠️ No audit data available for pruning analysis" -ForegroundColor Yellow
            exit 0
        }

        # Load patterns
        $patternsData = Get-Content $PatternsFile | ConvertFrom-Json
        $patterns = $patternsData.patterns

        Write-Host ""
        Write-Host "================================================================" -ForegroundColor Cyan
        Write-Host "          SOINLAEFBYMQX PATTERN PRUNING REVIEW                  " -ForegroundColor Cyan
        Write-Host "================================================================" -ForegroundColor Cyan
        Write-Host ""

        Write-Host "  PATTERN USAGE ANALYSIS" -ForegroundColor Yellow
        Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
        Write-Host ""

        Write-Host "    Total Patterns: $($patterns.Count)" -ForegroundColor Cyan
        Write-Host ""

        # Simple analysis: patterns with no incidents recorded
        $unusedPatterns = $patterns | Where-Object {
            -not $_.incidents -or $_.incidents.Count -eq 0
        }

        if ($unusedPatterns.Count -gt 0) {
            Write-Host "  UNUSED PATTERNS (candidates for review)" -ForegroundColor Yellow
            Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
            Write-Host ""

            $unusedPatterns | ForEach-Object {
                Write-Host "    • $($_.id)" -ForegroundColor White
                Write-Host "      Category: $($_.category)" -ForegroundColor DarkGray
                Write-Host "      Severity: $($_.severity)" -ForegroundColor DarkGray
                Write-Host "      Reason: $($_.reason)" -ForegroundColor DarkGray
                Write-Host ""
            }

            Write-Host "  Note: Unused patterns may still be valuable (preventive effect)" -ForegroundColor Cyan
            Write-Host "  Consider keeping patterns with severity ≥0.85" -ForegroundColor Cyan
            Write-Host ""
        } else {
            Write-Host "  ✅ All patterns have recorded incidents" -ForegroundColor Green
            Write-Host ""
        }

        Write-Host "  PATTERN FILE" -ForegroundColor Yellow
        Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
        Write-Host ""
        Write-Host "    Location: $PatternsFile" -ForegroundColor Cyan
        Write-Host ""
    }
}
