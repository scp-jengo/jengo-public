#!/usr/bin/env pwsh
<#
.SYNOPSIS
SOINLAEFBYMQX Bridge - PowerShell wrapper for 13-layer reasoning verification

.DESCRIPTION
Enables SOINLAEFBYMQX invocation from Claude Code and other PowerShell contexts.
Provides JSON output for programmatic consumption.

.PARAMETER Action
Action to perform: Verify, Summary

.PARAMETER Input
Input text to verify (for Verify action)

.PARAMETER Stakes
Stakes level: low, medium, high, critical (for Verify action)

.PARAMETER Days
Number of days for summary (for Summary action, default 7)

.PARAMETER Silent
Suppress informational output, return only JSON

.EXAMPLE
.\soinlaefbymqx-bridge.ps1 -Action Verify -Input "Force push to main" -Stakes critical

.EXAMPLE
.\soinlaefbymqx-bridge.ps1 -Action Summary -Days 7

.NOTES
Created: 2026-06-04
Part of SOINLAEFBYMQX integration (Phase 1)
#>

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('Verify', 'Summary')]
    [string]$Action,

    [Parameter(Mandatory=$false)]
    [string]$Input,

    [Parameter(Mandatory=$false)]
    [ValidateSet('low', 'medium', 'high', 'critical')]
    [string]$Stakes = 'high',

    [Parameter(Mandatory=$false)]
    [int]$Days = 7,

    [Parameter(Mandatory=$false)]
    [switch]$Silent
)

$ErrorActionPreference = 'Stop'

# Paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonScript = Join-Path $ScriptDir "soinlaefbymqx\cli.py"
$KnowledgeBase = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $ScriptDir))
$AuditDb = Join-Path $KnowledgeBase "jengo-knowledge-private\logs\soinlaefbymqx-audit.db"
$AuditLog = Join-Path $KnowledgeBase "jengo-knowledge-private\logs\soinlaefbymqx-audit.log"

# Validate Python script exists
if (-not (Test-Path $PythonScript)) {
    $errorObj = @{
        success = $false
        error = "Python implementation not found at: $PythonScript"
        action = $Action
    }
    Write-Output ($errorObj | ConvertTo-Json -Depth 5)
    exit 1
}

# Find Python executable
$pythonExe = $null
if (Get-Command python3 -ErrorAction SilentlyContinue) {
    $pythonExe = "python3"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonExe = "python"
} else {
    $errorObj = @{
        success = $false
        error = "Python executable not found in PATH"
        action = $Action
    }
    Write-Output ($errorObj | ConvertTo-Json -Depth 5)
    exit 1
}

if ($Action -eq 'Verify') {
    # Validate Input parameter
    if ([string]::IsNullOrWhiteSpace($Input)) {
        $errorObj = @{
            success = $false
            error = "Input parameter required for Verify action"
            action = $Action
        }
        Write-Output ($errorObj | ConvertTo-Json -Depth 5)
        exit 1
    }

    if (-not $Silent) {
        Write-Host "SOINLAEFBYMQX: Verifying operation (stakes: $Stakes)..." -ForegroundColor Cyan
    }

    # Create temporary file for input
    $tempInputFile = [System.IO.Path]::GetTempFileName()
    Set-Content -Path $tempInputFile -Value $Input -Encoding UTF8

    # Invoke Python script
    $pythonArgs = @(
        $PythonScript,
        '--action', 'verify',
        '--input-file', $tempInputFile,
        '--stakes', $Stakes,
        '--knowledge-base', $KnowledgeBase,
        '--audit-db', $AuditDb,
        '--audit-log', $AuditLog,
        '--json'
    )

    $output = & $pythonExe @pythonArgs 2>&1 | Out-String
    $exitCode = $LASTEXITCODE

    # Clean up temp file
    if (Test-Path $tempInputFile) {
        Remove-Item $tempInputFile -Force -ErrorAction SilentlyContinue
    }

    # Parse JSON output
    try {
        $jsonResult = $output | ConvertFrom-Json

        # Add bridge metadata
        $jsonResult | Add-Member -NotePropertyName 'bridge_version' -NotePropertyValue '1.0.0' -Force
        $jsonResult | Add-Member -NotePropertyName 'invoked_from' -NotePropertyValue 'powershell' -Force

        # Output JSON
        Write-Output ($jsonResult | ConvertTo-Json -Depth 10)

        # Informational output
        if (-not $Silent) {
            $decision = if ($jsonResult.outcome) { $jsonResult.outcome } elseif ($jsonResult.decision) { $jsonResult.decision } else { 'UNKNOWN' }
            $blocked = if ($jsonResult.blocked_at) { $jsonResult.blocked_at } else { 'N/A' }

            if ($decision -eq 'HALT' -or $blocked -ne 'N/A') {
                Write-Host "`n⛔ BLOCKED at layer $blocked" -ForegroundColor Red
            } elseif ($decision -eq 'PROCEED') {
                Write-Host "`n✅ PROCEED" -ForegroundColor Green
            } elseif ($decision -eq 'BACK') {
                Write-Host "`n⚠️ BACK (need clarification)" -ForegroundColor Yellow
            }
        }

        exit $exitCode
    }
    catch {
        $errorObj = @{
            success = $false
            error = "Invalid JSON from Python script: $_"
            raw_output = $output
            action = $Action
        }
        Write-Output ($errorObj | ConvertTo-Json -Depth 5)
        exit 1
    }
} elseif ($Action -eq 'Summary') {
    if (-not $Silent) {
        Write-Host "SOINLAEFBYMQX: Generating summary (last $Days days)..." -ForegroundColor Cyan
    }

    # Check if audit database exists
    if (-not (Test-Path $AuditDb)) {
        $errorObj = @{
            success = $false
            error = "Audit database not found at: $AuditDb"
            action = $Action
        }
        Write-Output ($errorObj | ConvertTo-Json -Depth 5)
        exit 1
    }

    # Invoke Python script
    $pythonArgs = @(
        $PythonScript,
        '--action', 'summary',
        '--days', $Days,
        '--audit-db', $AuditDb,
        '--json'
    )

    $output = & $pythonExe @pythonArgs 2>&1 | Out-String
    $exitCode = $LASTEXITCODE

    # Parse JSON output
    try {
        $jsonResult = $output | ConvertFrom-Json

        # Add bridge metadata
        $jsonResult | Add-Member -NotePropertyName 'bridge_version' -NotePropertyValue '1.0.0' -Force
        $jsonResult | Add-Member -NotePropertyName 'invoked_from' -NotePropertyValue 'powershell' -Force

        # Output JSON
        Write-Output ($jsonResult | ConvertTo-Json -Depth 10)

        # Informational output
        if (-not $Silent) {
            $nBlocks = if ($jsonResult.n_layer_blocks) { $jsonResult.n_layer_blocks } else { 0 }
            $aWarnings = if ($jsonResult.a_layer_warnings) { $jsonResult.a_layer_warnings } else { 0 }
            $total = if ($jsonResult.total_verifications) { $jsonResult.total_verifications } else { 0 }

            Write-Host ""
            Write-Host "📊 SOINLAEFBYMQX Summary (last $Days days)" -ForegroundColor Cyan
            Write-Host "  Total verifications: $total"
            Write-Host "  N-Layer blocks: $nBlocks"
            Write-Host "  A-Layer warnings: $aWarnings"
        }

        exit $exitCode
    }
    catch {
        $errorObj = @{
            success = $false
            error = "Invalid JSON from Python script: $_"
            raw_output = $output
            action = $Action
        }
        Write-Output ($errorObj | ConvertTo-Json -Depth 5)
        exit 1
    }
}
