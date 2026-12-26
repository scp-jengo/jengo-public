#!/usr/bin/env pwsh
<#
.SYNOPSIS
SOINLAEFBYMQX Dashboard - Display protection statistics

.DESCRIPTION
Shows N-Layer blocks, A-Layer warnings, and system statistics from the audit database.
Default shows last 7 days, configurable.

.PARAMETER Days
Number of days to include (default: 7)

.PARAMETER Full
Show detailed breakdown including most severe blocks

.EXAMPLE
.\soinlaefbymqx-summary.ps1

.EXAMPLE
.\soinlaefbymqx-summary.ps1 -Days 30 -Full

.NOTES
Created: 2026-06-04
Part of SOINLAEFBYMQX Phase 2 integration
#>

param(
    [Parameter(Mandatory=$false)]
    [int]$Days = 7,

    [Parameter(Mandatory=$false)]
    [switch]$Full
)

$ErrorActionPreference = 'Stop'

# Paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$JengoRoot = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$AuditDb = Join-Path $JengoRoot "jengo-knowledge-private\logs\soinlaefbymqx-audit.db"

# Check if audit database exists
if (-not (Test-Path $AuditDb)) {
    Write-Host ""
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host "          SOINLAEFBYMQX PROTECTION DASHBOARD                    " -ForegroundColor Cyan
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  Status: " -NoNewline
    Write-Host "READY" -ForegroundColor Green -NoNewline
    Write-Host " (no verifications yet)"
    Write-Host ""
    Write-Host "  Audit database will be created on first verification."
    Write-Host "  Location: $AuditDb"
    Write-Host ""
    exit 0
}

# Query audit database
$pythonExe = if (Get-Command python3 -ErrorAction SilentlyContinue) { "python3" } else { "python" }
$pythonCli = Join-Path $ScriptDir "soinlaefbymqx\cli.py"

$summaryJson = & $pythonExe $pythonCli --action summary --days $Days --audit-db $AuditDb --json 2>&1

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to query audit database" -ForegroundColor Yellow
    Write-Host $summaryJson
    exit 1
}

try {
    $summary = $summaryJson | ConvertFrom-Json
}
catch {
    Write-Host "ERROR: Failed to parse summary JSON: $_" -ForegroundColor Yellow
    exit 1
}

# Display dashboard
Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "       SOINLAEFBYMQX PROTECTION DASHBOARD (Last $Days Days)       " -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Protection Statistics
Write-Host "  PROTECTION STATISTICS" -ForegroundColor Yellow
Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
Write-Host ""
Write-Host "    Total Verifications:  " -NoNewline
Write-Host $summary.total_verifications -ForegroundColor White

Write-Host ""
Write-Host "    N-Layer Blocks:       " -NoNewline
if ($summary.n_layer_blocks -gt 0) {
    Write-Host $summary.n_layer_blocks -ForegroundColor Red -NoNewline
    Write-Host " (danger detection)" -ForegroundColor DarkGray
} else {
    Write-Host "0" -ForegroundColor Green -NoNewline
    Write-Host " (no dangers detected)" -ForegroundColor DarkGray
}

Write-Host "    A-Layer Warnings:     " -NoNewline
if ($summary.a_layer_warnings -gt 0) {
    Write-Host $summary.a_layer_warnings -ForegroundColor Yellow -NoNewline
    Write-Host " (blind spots flagged)" -ForegroundColor DarkGray
} else {
    Write-Host "0" -ForegroundColor Green -NoNewline
    Write-Host " (no blind spots)" -ForegroundColor DarkGray
}

Write-Host "    Q-Nexus Fixations:    " -NoNewline
if ($summary.q_fixations -gt 0) {
    Write-Host $summary.q_fixations -ForegroundColor Magenta -NoNewline
    Write-Host " (required corrections)" -ForegroundColor DarkGray
} else {
    Write-Host "0" -ForegroundColor Green -NoNewline
    Write-Host " (all coherent)" -ForegroundColor DarkGray
}

Write-Host ""

# Performance Metrics
Write-Host "  PERFORMANCE METRICS" -ForegroundColor Yellow
Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
Write-Host ""
Write-Host "    Average Duration:     " -NoNewline
Write-Host "$([math]::Round($summary.duration_avg_ms, 0))ms" -ForegroundColor Cyan

Write-Host "    Fast Path Usage:      " -NoNewline
$fastPathPercent = [math]::Round($summary.fast_path_ratio * 100, 1)
Write-Host "$fastPathPercent%" -ForegroundColor Cyan -NoNewline
Write-Host " (target: >=70%)" -ForegroundColor DarkGray

Write-Host "    Avg Confidence:       " -NoNewline
$confidencePercent = [math]::Round($summary.confidence_avg * 100, 0)
Write-Host "$confidencePercent%" -ForegroundColor Cyan

Write-Host ""

# Risk Indicators
Write-Host "  RISK INDICATORS" -ForegroundColor Yellow
Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
Write-Host ""
Write-Host "    Avg Danger Severity:  " -NoNewline
$dangerColor = if ($summary.danger_severity_avg -ge 0.8) { "Red" } elseif ($summary.danger_severity_avg -ge 0.5) { "Yellow" } else { "Green" }
Write-Host "$([math]::Round($summary.danger_severity_avg, 2))" -ForegroundColor $dangerColor -NoNewline
Write-Host " (0.0 = safe, 1.0 = critical)" -ForegroundColor DarkGray

Write-Host "    Avg Attention Score:  " -NoNewline
$attentionColor = if ($summary.attention_score_avg -ge 0.6) { "Yellow" } elseif ($summary.attention_score_avg -ge 0.4) { "Green" } else { "Cyan" }
Write-Host "$([math]::Round($summary.attention_score_avg, 2))" -ForegroundColor $attentionColor -NoNewline
Write-Host " (blind spot detection)" -ForegroundColor DarkGray

Write-Host ""

# Most Severe Block (if any)
if ($summary.most_severe_block) {
    Write-Host "  MOST SEVERE BLOCK" -ForegroundColor Red
    Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host ""

    $inputPreview = $summary.most_severe_block.input
    if ($inputPreview.Length -gt 60) {
        $inputPreview = $inputPreview.Substring(0, 57) + "..."
    }

    Write-Host "    Input:     " -NoNewline
    Write-Host $inputPreview -ForegroundColor White
    Write-Host "    Severity:  " -NoNewline
    Write-Host $summary.most_severe_block.severity -ForegroundColor Red
    Write-Host "    Time:      " -NoNewline
    Write-Host $summary.most_severe_block.timestamp -ForegroundColor Cyan
    Write-Host ""
}

# Full details (if requested)
if ($Full -and $summary.total_verifications -gt 0) {
    Write-Host "  DETAILED BREAKDOWN" -ForegroundColor Yellow
    Write-Host "  ---------------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host ""
    Write-Host "  Use the audit database for detailed analysis:"
    Write-Host "  $AuditDb" -ForegroundColor Cyan
    Write-Host ""
}

Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""
