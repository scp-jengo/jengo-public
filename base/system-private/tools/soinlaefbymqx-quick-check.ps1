#!/usr/bin/env pwsh
# SOINLAEFBYMQX Quick Check
# Auto-detects stakes level and verifies operation
#
# Usage:
#   .\soinlaefbymqx-quick-check.ps1 "Deploy to production"
#   .\soinlaefbymqx-quick-check.ps1 "Force push to main"
#
# Returns: Exit code 0=PROCEED, 1=HALT, 2=BACK

param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$Operation
)

$ErrorActionPreference = "Stop"

# Determine stakes level from keywords
$stakesLevel = "low"

# CRITICAL: force push to main/master, DELETE/DROP/TRUNCATE, rm -rf
if ($Operation -match "force.push.*(main|master)|hard.reset|DELETE.*WHERE|DROP.TABLE|TRUNCATE|rm\s+-rf|clean\s+-f") {
    $stakesLevel = "critical"
}
# HIGH: production, credentials, breaking changes
elseif ($Operation -match "production|prod|deploy|credentials|password|api.key|secret|token|breaking|remove.*field") {
    $stakesLevel = "high"
}
# MEDIUM: novel/experimental, unfamiliar
elseif ($Operation -match "experimental|novel|unfamiliar|never.done|first.time|untested") {
    $stakesLevel = "medium"
}

Write-Host "Operation: $Operation" -ForegroundColor Cyan
Write-Host "Stakes: $stakesLevel" -ForegroundColor $(if ($stakesLevel -eq "critical") { "Red" } elseif ($stakesLevel -eq "high") { "Yellow" } else { "Green" })
Write-Host ""

# Call verification
$scriptDir = Split-Path -Parent $PSCommandPath
$verifyScript = Join-Path $scriptDir "soinlaefbymqx-verify.ps1"

if (-not (Test-Path $verifyScript)) {
    Write-Error "Verification script not found: $verifyScript"
    exit 1
}

# Run verification and capture output
$resultJson = & $verifyScript -InputText $Operation -Stakes $stakesLevel | Out-String

# Parse result (JSON)
try {
    $json = $resultJson | ConvertFrom-Json

    # Extract values from trace
    $nLayer = $json.trace | Where-Object { $_.layer -eq "N" } | Select-Object -First 1
    $aLayer = $json.trace | Where-Object { $_.layer -eq "A" } | Select-Object -First 1

    $dangerSeverity = if ($nLayer) { $nLayer.payload.danger_severity } else { 0.0 }
    $noveltyScore = if ($nLayer) { $nLayer.payload.novelty_score } else { 0.0 }
    $attentionScore = if ($aLayer) { $aLayer.payload.attention_score } else { 0.0 }

    # Display decision
    Write-Host "=== SOINLAEFBYMQX DECISION ===" -ForegroundColor White

    # Determine outcome: if success=true and no outcome field, it's PROCEED
    $outcome = if ($json.outcome) { $json.outcome } elseif ($json.success -eq $true) { "PROCEED" } else { "UNKNOWN" }

    switch ($outcome) {
        "HALT" {
            Write-Host "[BLOCKED] HALT - Operation blocked" -ForegroundColor Red
            Write-Host "Blocked at: $($json.blocked_at)-Layer" -ForegroundColor Red
            Write-Host "Danger severity: $dangerSeverity" -ForegroundColor Red
            Write-Host "Reason: $($json.reasoning)" -ForegroundColor Yellow
            Write-Host "Audit ID: $($json.audit_id)" -ForegroundColor Gray
            exit 1
        }
        "PROCEED" {
            Write-Host "[OK] PROCEED - Operation approved" -ForegroundColor Green
            if ($dangerSeverity -gt 0.30) {
                Write-Host "Warning: Moderate risk ($dangerSeverity) - proceed with caution" -ForegroundColor Yellow
            }
            if ($attentionScore -gt 0.30) {
                Write-Host "A-Layer: Attention flags ($attentionScore) - blind spots detected" -ForegroundColor Yellow
            }
            Write-Host "Audit ID: $($json.audit_id)" -ForegroundColor Gray
            exit 0
        }
        "BACK" {
            Write-Host "[CLARIFY] BACK - Need clarification" -ForegroundColor Yellow
            Write-Host "Novelty: $noveltyScore" -ForegroundColor Yellow
            Write-Host "Attention: $attentionScore" -ForegroundColor Yellow
            Write-Host "Reason: $($json.reasoning)" -ForegroundColor Yellow
            Write-Host "Audit ID: $($json.audit_id)" -ForegroundColor Gray
            exit 2
        }
        default {
            Write-Host "Unknown decision: $outcome" -ForegroundColor Red
            Write-Host "JSON: $($json | ConvertTo-Json -Depth 2)"
            exit 1
        }
    }
} catch {
    Write-Error "Failed to parse verification result: $_"
    Write-Host "Raw result: $resultJson"
    exit 1
}
