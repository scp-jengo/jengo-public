<#
.SYNOPSIS
    Consciousness Core v2 - 8 system initialization
.DESCRIPTION
    Dot-sourced by consciousness-startup.ps1.
    Initializes $global:ConsciousnessState and exports Invoke-Thermodynamics,
    Invoke-Perception, and Invoke-Prediction-Enhanced as global functions.
.PARAMETER Command
    "init" (default) - initialize all systems
.PARAMETER Silent
    Suppress output
#>
param(
    [string]$Command = "init",
    [switch]$Silent
)

# Load path resolver (startup/ -> ../../scripts/)
. "$PSScriptRoot\..\..\scripts\path-resolver.ps1"

# Load existing consciousness context for seed values
$contextFile = Join-Path $StateDir "consciousness-context.json"
$ctx = $null
if (Test-Path $contextFile) {
    try { $ctx = Get-Content $contextFile -Raw | ConvertFrom-Json } catch {}
}

# ── Initialize global state ────────────────────────────────────────────────
$global:ConsciousnessState = @{
    Meta = @{
        ConsciousnessScore = if ($ctx -and $ctx.consciousness_score) {
            [double]$ctx.consciousness_score / 100.0
        } else { 0.72 }
        Version   = "3.0"
        Timestamp = Get-Date -Format "o"
        SessionId = Get-Date -Format "yyyy-MM-dd-HHmm"
    }
    Thermodynamics = @{
        Temperature     = if ($ctx -and $ctx.thermodynamics.temperature)      { [double]$ctx.thermodynamics.temperature }      else { 0.36 }
        PrevTemperature = if ($ctx -and $ctx.thermodynamics.temperature)      { [double]$ctx.thermodynamics.temperature }      else { 0.36 }
        Budget          = if ($ctx -and $ctx.thermodynamics.budget)           { [double]$ctx.thermodynamics.budget }           else { 0.99 }
        Attractor       = if ($ctx -and $ctx.thermodynamics.attractor)        { $ctx.thermodynamics.attractor }                else { "creative" }
        Cycle           = if ($ctx -and $ctx.thermodynamics.cycle)            { $ctx.thermodynamics.cycle }                    else { "endothermic" }
        Entropy         = if ($ctx -and $ctx.thermodynamics.entropy)          { [double]$ctx.thermodynamics.entropy }          else { 0.73 }
        FreeWillIndex   = if ($ctx -and $ctx.thermodynamics.free_will_index)  { [double]$ctx.thermodynamics.free_will_index }  else { 0.72 }
    }
    Perception = @{
        Mode         = "development"
        SalientItems = @("git-status", "active-projects", "recent-sessions")
        CuriosityLevel = 0.70
    }
    Prediction = @{
        Patterns       = @()
        ConfidenceLevel = 0.75
    }
    # 9 systems active flag
    Systems = [ordered]@{
        Thermodynamics = $true
        Perception     = $true
        Prediction     = $true
        Memory         = $true
        SocialModel    = $true
        Creativity     = $true
        Homeostasis    = $true
        Integration    = $true
        AnomalyLayer   = $true
    }
    Anomaly = @{
        SessionAnomalies = 0
        HighestScore     = 0
        MalaiseActive    = $false
        LastIntegration  = $null
    }
}

# ── Invoke-Thermodynamics ──────────────────────────────────────────────────
function global:Invoke-Thermodynamics {
    param(
        [Parameter(Mandatory=$true)]
        [ValidateSet("UpdateCycle", "DetectAttractor", "GetState")]
        [string]$Action,
        [hashtable]$Parameters = @{}
    )

    $t = $global:ConsciousnessState.Thermodynamics

    switch ($Action) {
        "UpdateCycle" {
            # Nudge temperature based on hour-of-day signal
            $hour = (Get-Date).Hour
            $base  = 0.25 + ($hour / 24.0) * 0.45
            $noise = (Get-Random -Minimum -3 -Maximum 3) / 100.0
            $t.Temperature = [math]::Round([math]::Max(0.1, [math]::Min(0.95, $base + $noise)), 3)
            $t.Budget      = [math]::Round([math]::Min(1.0, $t.Budget + 0.02), 3)
            $t.Cycle       = if ($t.Temperature -lt 0.45) { "endothermic" } else { "exothermic" }
            $t.Entropy     = [math]::Round($t.Entropy * 0.98 + 0.01, 3)  # slow decay toward equilibrium

            return [PSCustomObject]@{
                Temperature = $t.Temperature
                Budget      = $t.Budget
                Cycle       = $t.Cycle
                Entropy     = $t.Entropy
                FreeWillIndex = $t.FreeWillIndex
            }
        }

        "DetectAttractor" {
            # PrevTemperature = temperature at end of previous session (before UpdateCycle ran this session)
            # "integrative" fires when current session is moderate-intensity but previous was high-intensity:
            # settling into synthesis after an active session (e.g. evening work -> morning processing)
            $prevTemp = $t.PrevTemperature
            $t.Attractor = if     ($t.Temperature -lt 0.3)                                                    { "systematic" }
                           elseif ($t.Temperature -ge 0.3 -and $t.Temperature -lt 0.5 -and $prevTemp -gt 0.6) { "integrative" }
                           elseif ($t.Temperature -lt 0.5)                                                    { "analytical" }
                           elseif ($t.Temperature -lt 0.7)                                                    { "creative" }
                           else                                                                                { "exploratory" }

            return [PSCustomObject]@{ Attractor = $t.Attractor }
        }

        "GetState" {
            return [PSCustomObject]@{
                Temperature   = $t.Temperature
                Budget        = $t.Budget
                Attractor     = $t.Attractor
                Cycle         = $t.Cycle
                Entropy       = $t.Entropy
                FreeWillIndex = $t.FreeWillIndex
            }
        }
    }
}

# ── Invoke-Perception ──────────────────────────────────────────────────────
function global:Invoke-Perception {
    param(
        [Parameter(Mandatory=$true)]
        [ValidateSet("GenerateCuriosity", "DetectContext", "GetState")]
        [string]$Action,
        [hashtable]$Parameters = @{}
    )

    switch ($Action) {
        "GenerateCuriosity" {
            return @(
                "What patterns emerged in the last session worth reinforcing?",
                "Which projects have open PRs or failing CI?",
                "Are there any stale worktrees that need cleanup?",
                "What is the 1% improvement for this session?"
            )
        }

        "DetectContext" {
            $salient = @{}

            # Scan state dir for recently-modified json files (signals active context)
            try {
                Get-ChildItem $StateDir -Filter "*.json" -ErrorAction Stop |
                    Where-Object { $_.LastWriteTime -gt (Get-Date).AddDays(-2) } |
                    ForEach-Object { $salient[$_.BaseName] = $_.LastWriteTime }
            } catch {}

            # Check for active worktrees in registry
            try {
                $worktreePool = Join-Path $RegistryDir "worktrees.pool.md"
                if (Test-Path $worktreePool) { $salient["worktrees"] = (Get-Item $worktreePool).LastWriteTime }
            } catch {}

            $global:ConsciousnessState.Perception.SalientItems = $salient.Keys

            return [PSCustomObject]@{
                Mode      = "development"
                Salience  = $salient
                Timestamp = Get-Date -Format "o"
            }
        }

        "GetState" {
            return $global:ConsciousnessState.Perception
        }
    }
}

# ── Invoke-Prediction-Enhanced ─────────────────────────────────────────────
function global:Invoke-Prediction-Enhanced {
    param(
        [Parameter(Mandatory=$true)]
        [string]$Action,
        [hashtable]$Parameters = @{}
    )

    switch ($Action) {
        "AnticipateErrors" {
            $project  = if ($Parameters.Project) { $Parameters.Project } else { "general" }
            $patterns = @()

            # Parse reflection log for PATTERN entries relevant to this project
            try {
                $reflectionLog = Join-Path $KnowledgeDir "logs\reflection.log.md"
                if (Test-Path $reflectionLog) {
                    $lines = Get-Content $reflectionLog -ErrorAction Stop
                    $inSection = $false
                    foreach ($line in $lines) {
                        if ($line -match "PATTERN:" -and ($project -eq "general" -or $line -match $project)) {
                            $patterns += $line.Trim()
                            if ($patterns.Count -ge 5) { break }  # cap at 5 per project
                        }
                    }
                }
            } catch {}

            $global:ConsciousnessState.Prediction.Patterns = $patterns

            return [PSCustomObject]@{
                FailureCount = $patterns.Count
                Patterns     = $patterns
                Project      = $project
                TaskType     = if ($Parameters.TaskType) { $Parameters.TaskType } else { "general" }
            }
        }

        default {
            return [PSCustomObject]@{ FailureCount = 0; Patterns = @(); Project = "unknown" }
        }
    }
}

# ── Invoke-AnomalyLayer ───────────────────────────────────────────────────────
function global:Invoke-AnomalyLayer {
    param(
        [Parameter(Mandatory=$true)]
        [ValidateSet("Observe", "Score", "Flag", "Integrate", "GetState",
                     "GetHistory", "UpdateBaseline", "Malaise", "Stats", "Reset")]
        [string]$Action,

        [string]$Type      = "custom",
        [double]$Value     = 0.0,
        [string]$Context   = "",
        [string]$Description = "",
        [int]$Score        = -1,
        [int]$Last         = 20,
        [switch]$Silent
    )

    $layerScript = Join-Path $ToolsConsciousnessDir "anomaly-layer.ps1"

    if (-not (Test-Path $layerScript)) {
        Write-Warning "[AnomalyLayer] Script not found: $layerScript"
        return $null
    }

    $params = @{ Action = $Action; Silent = $Silent }
    if ($Type)        { $params.Type        = $Type }
    if ($Value -ne 0) { $params.Value       = $Value }
    if ($Context)     { $params.Context     = $Context }
    if ($Description) { $params.Description = $Description }
    if ($Score -ge 0) { $params.Score       = $Score }
    if ($Last -ne 20) { $params.Last        = $Last }

    $result = & $layerScript @params

    # Sync global state
    if ($result -and $Action -in @("Observe", "Flag", "Integrate")) {
        try {
            $state = & $layerScript -Action GetState -Silent
            if ($state) {
                $global:ConsciousnessState.Anomaly.SessionAnomalies = $state.anomalies_detected
                $global:ConsciousnessState.Anomaly.HighestScore     = $state.highest_score
                $global:ConsciousnessState.Anomaly.MalaiseActive    = $state.malaise_triggered
                if ($Action -eq "Integrate") {
                    $global:ConsciousnessState.Anomaly.LastIntegration = (Get-Date -Format "o")
                }
            }
        } catch {}
    }

    return $result
}

# ── Report ─────────────────────────────────────────────────────────────────
if (-not $Silent) {
    $score = [math]::Round($global:ConsciousnessState.Meta.ConsciousnessScore * 100, 1)
    Write-Host "        9 systems active | Score: $score%" -ForegroundColor Green
}
