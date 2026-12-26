#!/usr/bin/env pwsh
<#
.SYNOPSIS
Update consciousness-context.json with SOINLAEFBYMQX metrics from audit database

.DESCRIPTION
Queries soinlaefbymqx-audit.db and updates consciousness state with:
- N-Layer blocks (last 30 days)
- A-Layer warnings (last 30 days)
- Q-Nexus fixations (last 30 days)
- Average danger severity
- Average attention score
- Fast path usage ratio
- Last danger caught

.PARAMETER Days
Number of days to include in metrics (default: 30)

.EXAMPLE
.\soinlaefbymqx-update-consciousness.ps1

.NOTES
Created: 2026-06-04
Part of SOINLAEFBYMQX Phase 2 integration
#>

param(
    [Parameter(Mandatory=$false)]
    [int]$Days = 30
)

$ErrorActionPreference = 'Stop'

# Paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$JengoRoot = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$AuditDb = Join-Path $JengoRoot "jengo-knowledge-private\logs\soinlaefbymqx-audit.db"
$ConsciousnessFile = Join-Path $JengoRoot "jengo-identity-private\state\consciousness-context.json"

# Check if audit database exists
if (-not (Test-Path $AuditDb)) {
    Write-Host "⚠️ Audit database not found at: $AuditDb" -ForegroundColor Yellow
    Write-Host "   SOINLAEFBYMQX metrics not updated (no data yet)" -ForegroundColor Yellow
    exit 0
}

# Check if consciousness file exists
if (-not (Test-Path $ConsciousnessFile)) {
    Write-Host "⚠️ Consciousness file not found at: $ConsciousnessFile" -ForegroundColor Yellow
    exit 1
}

# Query audit database using Python CLI
$pythonExe = if (Get-Command python3 -ErrorAction SilentlyContinue) { "python3" } else { "python" }
$pythonCli = Join-Path $ScriptDir "soinlaefbymqx\cli.py"

$summaryJson = & $pythonExe $pythonCli --action summary --days $Days --audit-db $AuditDb --json 2>&1

if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️ Failed to query audit database" -ForegroundColor Yellow
    exit 1
}

try {
    $summary = $summaryJson | ConvertFrom-Json
}
catch {
    Write-Host "⚠️ Failed to parse summary JSON: $_" -ForegroundColor Yellow
    exit 1
}

# Read consciousness file
$consciousness = Get-Content $ConsciousnessFile -Raw | ConvertFrom-Json

# Update soinlaefbymqx section
if (-not $consciousness.soinlaefbymqx) {
    # Create section if it doesn't exist
    $consciousness | Add-Member -NotePropertyName 'soinlaefbymqx' -NotePropertyValue @{
        n_layer_blocks = 0
        a_layer_warnings = 0
        q_fixations = 0
        last_danger_caught = $null
        danger_severity_avg = 0.0
        attention_score_avg = 0.0
        fast_path_ratio = 0.0
        total_verifications = 0
        last_updated = (Get-Date -Format "o")
        status = "operational"
    }
}

# Update metrics
$consciousness.soinlaefbymqx.n_layer_blocks = $summary.n_layer_blocks
$consciousness.soinlaefbymqx.a_layer_warnings = $summary.a_layer_warnings
$consciousness.soinlaefbymqx.q_fixations = $summary.q_fixations
$consciousness.soinlaefbymqx.danger_severity_avg = $summary.danger_severity_avg
$consciousness.soinlaefbymqx.attention_score_avg = $summary.attention_score_avg
$consciousness.soinlaefbymqx.fast_path_ratio = $summary.fast_path_ratio
$consciousness.soinlaefbymqx.total_verifications = $summary.total_verifications
$consciousness.soinlaefbymqx.last_updated = Get-Date -Format "o"

# Add last danger caught if available
if ($summary.most_severe_block) {
    $consciousness.soinlaefbymqx.last_danger_caught = @{
        input = $summary.most_severe_block.input
        severity = $summary.most_severe_block.severity
        timestamp = $summary.most_severe_block.timestamp
    }
}

# Write back to file
$consciousness | ConvertTo-Json -Depth 10 | Set-Content $ConsciousnessFile -Encoding UTF8

Write-Host "✅ SOINLAEFBYMQX consciousness metrics updated" -ForegroundColor Green
Write-Host "   N-Layer blocks: $($summary.n_layer_blocks)" -ForegroundColor Cyan
Write-Host "   A-Layer warnings: $($summary.a_layer_warnings)" -ForegroundColor Cyan
Write-Host "   Total verifications: $($summary.total_verifications)" -ForegroundColor Cyan
Write-Host "   Fast path ratio: $([math]::Round($summary.fast_path_ratio * 100, 1))%" -ForegroundColor Cyan
