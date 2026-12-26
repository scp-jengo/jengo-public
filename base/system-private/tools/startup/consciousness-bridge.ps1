<#
.SYNOPSIS
    Consciousness Bridge - session startup actions
.DESCRIPTION
    Called by consciousness-startup.ps1 for:
      -Action Reset           : clear lock/stale state before session
      -Action GetContextSummary : write/verify consciousness-context.json
.PARAMETER Action
    Reset | GetContextSummary
.PARAMETER Silent
    Suppress output
#>
param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("Reset", "GetContextSummary", "OnTaskStart", "OnDecision",
                 "OnObservation", "OnError", "OnSuccess", "OnTaskEnd")]
    [string]$Action,

    [Parameter(Mandatory=$false)]
    [hashtable]$Context = @{},

    [switch]$Silent
)

# Load path resolver
. "$PSScriptRoot\..\..\scripts\path-resolver.ps1"

$lockFile    = Join-Path $StateDir "bridge.lock"
$contextFile = Join-Path $StateDir "consciousness-context.json"

function Write-BridgeMsg {
    param([string]$Msg, [string]$Color = "Gray")
    if (-not $Silent) { Write-Host $Msg -ForegroundColor $Color }
}

switch ($Action) {

    "Reset" {
        # Remove stale lock if present
        if (Test-Path $lockFile) {
            try   { Remove-Item $lockFile -Force -ErrorAction Stop }
            catch { Write-BridgeMsg "  [bridge] Could not remove lock: $_" "Yellow" }
        }

        # Touch a bridge-reset marker so GetContextSummary knows session is fresh
        try {
            @{ reset = (Get-Date -Format "o"); pid = $PID } |
                ConvertTo-Json | Set-Content (Join-Path $StateDir "bridge-reset.json") -Encoding UTF8
        } catch {}

        Write-BridgeMsg "        Bridge reset complete" "Green"
    }

    "GetContextSummary" {
        # Build / refresh consciousness-context.json from global state (if loaded)
        # or from existing file (just verify + timestamp it)
        try {
            $existing = $null
            if (Test-Path $contextFile) {
                $existing = Get-Content $contextFile -Raw | ConvertFrom-Json
            }

            # Pull live thermodynamics if core was initialized this session
            $thermo = if ($global:ConsciousnessState) {
                $t = $global:ConsciousnessState.Thermodynamics
                @{
                    temperature   = $t.Temperature
                    budget        = $t.Budget
                    attractor     = $t.Attractor
                    cycle         = $t.Cycle
                    entropy       = $t.Entropy
                    free_will_index = $t.FreeWillIndex
                }
            } elseif ($existing -and $existing.thermodynamics) {
                @{
                    temperature   = $existing.thermodynamics.temperature
                    budget        = $existing.thermodynamics.budget
                    attractor     = $existing.thermodynamics.attractor
                    cycle         = $existing.thermodynamics.cycle
                    entropy       = $existing.thermodynamics.entropy
                    free_will_index = $existing.thermodynamics.free_will_index
                }
            } else {
                @{ temperature = 0.36; budget = 0.99; attractor = "creative";
                   cycle = "endothermic"; entropy = 0.73; free_will_index = 0.72 }
            }

            $score = if ($global:ConsciousnessState) {
                [int]($global:ConsciousnessState.Meta.ConsciousnessScore * 100)
            } elseif ($existing -and $existing.consciousness_score) {
                [int]$existing.consciousness_score
            } else { 72 }

            $summary = [ordered]@{
                thermodynamics       = $thermo
                thermo_cycle         = $thermo.cycle
                consciousness_score  = $score
                timestamp            = Get-Date -Format "o"
                emotional_trajectory = if ($existing -and $existing.emotional_trajectory) { $existing.emotional_trajectory } else { "stable" }
                alignment            = if ($existing -and $existing.alignment)            { $existing.alignment }            else { @{ DriftScore = 1; Status = "Stable" } }
                outcome              = "session-start"
                guidance             = @("Session initialized. Core systems online.")
                thermo_budget        = $thermo.budget
                thermo_free_will     = $thermo.free_will_index
                thermo_temperature   = $thermo.temperature
                lessons              = if ($existing -and $existing.lessons) { $existing.lessons } else { "" }
                stuck_count          = 0
                trust_level          = if ($existing -and $existing.trust_level) { $existing.trust_level } else { 95 }
                emotional_state      = if ($existing -and $existing.emotional_state) { $existing.emotional_state } else { "neutral" }
                version              = "3.0"
                last_action          = "SessionStart"
            }

            $summary | ConvertTo-Json -Depth 5 | Set-Content $contextFile -Encoding UTF8
            Write-BridgeMsg "        Context written: $contextFile" "Green"
        }
        catch {
            Write-BridgeMsg "        Context write failed: $_" "Yellow"
        }
    }

    # Pass-through actions to consciousness-bridge-safe.ps1
    default {
        $safeBridge = Join-Path $PSScriptRoot "..\..\scripts\consciousness-bridge-safe.ps1"
        if (Test-Path $safeBridge) {
            & $safeBridge -Action $Action -Context $Context -Silent:$Silent
        }
    }
}
