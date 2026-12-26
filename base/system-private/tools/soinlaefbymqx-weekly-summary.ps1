#!/usr/bin/env pwsh
<#
.SYNOPSIS
Generate weekly SOINLAEFBYMQX summary for reflection log

.DESCRIPTION
Generates a formatted section for the weekly reflection log showing:
- N-Layer blocks (prevented dangerous operations)
- A-Layer warnings (caught blind spots)
- Notable save (most severe block of the week)
- Overall protection statistics

.PARAMETER Days
Number of days to include (default: 7 for weekly)

.EXAMPLE
.\soinlaefbymqx-weekly-summary.ps1

.EXAMPLE
.\soinlaefbymqx-weekly-summary.ps1 -Days 14

.NOTES
Created: 2026-06-04
Part of SOINLAEFBYMQX Phase 2 integration
Output format designed for reflection.log.md
#>

param(
    [Parameter(Mandatory=$false)]
    [int]$Days = 7
)

$ErrorActionPreference = 'Stop'

# Paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$JengoRoot = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$AuditDb = Join-Path $JengoRoot "jengo-knowledge-private\logs\soinlaefbymqx-audit.db"

# Check if audit database exists
if (-not (Test-Path $AuditDb)) {
    Write-Host "## SOINLAEFBYMQX Protection"
    Write-Host "- Status: Operational (no verifications this week)"
    Write-Host "- N-Layer Blocks: 0"
    Write-Host "- A-Layer Warnings: 0"
    Write-Host ""
    exit 0
}

# Query audit database
$pythonExe = if (Get-Command python3 -ErrorAction SilentlyContinue) { "python3" } else { "python" }
$pythonCli = Join-Path $ScriptDir "soinlaefbymqx\cli.py"

$summaryJson = & $pythonExe $pythonCli --action summary --days $Days --audit-db $AuditDb --json 2>&1

if ($LASTEXITCODE -ne 0) {
    Write-Host "## SOINLAEFBYMQX Protection"
    Write-Host "- Status: Error querying audit database"
    Write-Host ""
    exit 1
}

try {
    $summary = $summaryJson | ConvertFrom-Json
}
catch {
    Write-Host "## SOINLAEFBYMQX Protection"
    Write-Host "- Status: Error parsing summary"
    Write-Host ""
    exit 1
}

# Generate reflection section
Write-Host "## SOINLAEFBYMQX Protection"
Write-Host "- N-Layer Blocks: $($summary.n_layer_blocks)" -NoNewline
if ($summary.n_layer_blocks -gt 0) {
    Write-Host " (prevented $($summary.n_layer_blocks) dangerous operations)"
} else {
    Write-Host ""
}

Write-Host "- A-Layer Warnings: $($summary.a_layer_warnings)" -NoNewline
if ($summary.a_layer_warnings -gt 0) {
    Write-Host " (caught $($summary.a_layer_warnings) blind spots)"
} else {
    Write-Host ""
}

if ($summary.most_severe_block) {
    $inputPreview = $summary.most_severe_block.input
    if ($inputPreview.Length -gt 80) {
        $inputPreview = $inputPreview.Substring(0, 77) + "..."
    }
    Write-Host "- Notable Save: Blocked '$inputPreview' (severity $([math]::Round($summary.most_severe_block.severity, 2)))"
}

if ($summary.total_verifications -gt 0) {
    Write-Host "- Total Verifications: $($summary.total_verifications)"
    $fastPathPercent = [math]::Round($summary.fast_path_ratio * 100, 0)
    Write-Host "- Fast Path Usage: $fastPathPercent% (efficiency metric)"

    if ($summary.danger_severity_avg -gt 0.5) {
        Write-Host "- Average Risk Level: HIGH ($([math]::Round($summary.danger_severity_avg, 2)))"
    }
}

Write-Host ""
