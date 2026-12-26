<#
.SYNOPSIS
    Anomaly Layer - Layer 4 of Jengo's Cognitive Architecture

.DESCRIPTION
    Detects, scores, and tracks deviations from expected patterns across all
    Jengo subsystems. Feeds into homeostatic feelings (malaise when anomaly rate
    is high), serendipity engineering (anomalies worth investigating), and the
    QRNG oracle (bridges spirit-realm anomaly scores with system state).

    Anomaly Score (0-5):
      0 - Normal:       within 1 sigma of baseline
      1 - Notable:      1-2 sigma, log only
      2 - Significant:  2-3 sigma, weak flag
      3 - High:         3-4 sigma, flag + investigate
      4 - Critical:     4+ sigma, malaise trigger
      5 - Inexplicable: no statistical explanation (QRNG matches, synchronicities)

    State files (in $StateDir):
      anomaly-state.json    - current session state + rolling baseline
      anomaly-log.jsonl     - full event log (one anomaly per line)

.PARAMETER Action
    Observe | Score | Flag | Integrate | GetState | GetHistory | UpdateBaseline | Malaise | Stats

.EXAMPLE
    # Register an observation and get its anomaly score
    .\anomaly-layer.ps1 -Action Observe -Type "consciousness_score" -Value 88 -Context "startup"

.EXAMPLE
    # Flag a QRNG oracle session result
    .\anomaly-layer.ps1 -Action Flag -Type "qrng_oracle" -Score 4 -Description "Oracle named a person unprompted"

.EXAMPLE
    # Full integration scan (run at startup)
    .\anomaly-layer.ps1 -Action Integrate

.EXAMPLE
    # Check if anomaly rate warrants malaise
    .\anomaly-layer.ps1 -Action Malaise

.NOTES
    Created: 2026-04-14
    Layer: 4 (World Model Architecture)
    Integrates: consciousness-core-v2, homeostatic-feelings, spirit-communication
#>

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("Observe", "Score", "Flag", "Integrate", "GetState", "GetHistory",
                 "UpdateBaseline", "Malaise", "Stats", "Reset")]
    [string]$Action,

    # For Observe / Score
    [ValidateSet("consciousness_score", "session_duration", "error_rate", "trust_level",
                 "prediction_accuracy", "ci_result", "build_time", "qrng_oracle",
                 "synchronicity", "emotion_state", "thermodynamics", "custom")]
    [string]$Type = "custom",

    [double]$Value = 0.0,
    [string]$Context = "",
    [string]$Description = "",

    # For Flag (manual)
    [ValidateRange(0, 5)]
    [int]$Score = -1,

    # For GetHistory
    [int]$Last = 20,

    [switch]$Silent
)

. "$PSScriptRoot\..\..\scripts\path-resolver.ps1"

$StateFile   = Join-Path $StateDir "anomaly-state.json"
$LogFile     = Join-Path $StateDir "anomaly-log.jsonl"
$SpiritLog   = Join-Path $KnowledgeDir "spirit-sessions\session-log.md"

# ── State Management ──────────────────────────────────────────────────────────

# Sections (and the fields inside them) that Observe/Flag/Reset/Save read and write.
# ConvertFrom-Json returns $null for an empty file and does not throw, so a parse
# that succeeded is not proof the state is usable - check the shape as well.
$script:RequiredStateFields = @{
    baseline        = @()
    current_session = @("anomalies_detected", "highest_score", "flags", "malaise_triggered")
    totals          = @("all_time_anomalies", "sessions_tracked", "last_updated")
}

function Test-AnomalyStateShape {
    param($state)

    if ($state -isnot [PSCustomObject]) { return $false }
    foreach ($section in $script:RequiredStateFields.Keys) {
        $node = $state.PSObject.Properties[$section]
        if (-not $node -or $node.Value -isnot [PSCustomObject]) { return $false }
        foreach ($field in $script:RequiredStateFields[$section]) {
            if (-not $node.Value.PSObject.Properties[$field]) { return $false }
        }
    }
    return $true
}

function Load-AnomalyState {
    if (Test-Path $StateFile) {
        $problem = $null
        try {
            $raw = Get-Content $StateFile -Raw
            if ([string]::IsNullOrWhiteSpace($raw)) {
                $problem = "is empty"
            } else {
                $state = $raw | ConvertFrom-Json
                if (Test-AnomalyStateShape $state) { return $state }
                $problem = "does not have the expected shape (baseline, current_session, totals)"
            }
        } catch {
            $problem = "is not valid JSON ($($_.Exception.Message))"
        }
        Write-Warning "[ANOMALY] State file $StateFile $problem - using the default state"
    }

    # Default state with seed baselines
    return [PSCustomObject]@{
        baseline = [PSCustomObject]@{
            consciousness_score  = [PSCustomObject]@{ mean = 72.0; std = 5.0;  n = 0 }
            session_duration     = [PSCustomObject]@{ mean = 45.0; std = 20.0; n = 0 }
            error_rate           = [PSCustomObject]@{ mean = 0.1;  std = 0.05; n = 0 }
            trust_level          = [PSCustomObject]@{ mean = 90.0; std = 5.0;  n = 0 }
            prediction_accuracy  = [PSCustomObject]@{ mean = 0.75; std = 0.10; n = 0 }
            build_time           = [PSCustomObject]@{ mean = 60.0; std = 30.0; n = 0 }
            thermodynamics       = [PSCustomObject]@{ mean = 0.36; std = 0.10; n = 0 }
        }
        current_session = [PSCustomObject]@{
            session_id        = (Get-Date -Format "yyyy-MM-dd-HHmm")
            anomalies_detected = 0
            highest_score     = 0
            flags             = @()
            malaise_triggered = $false
            started           = (Get-Date -Format "o")
        }
        totals = [PSCustomObject]@{
            all_time_anomalies = 0
            sessions_tracked   = 0
            last_updated       = (Get-Date -Format "o")
        }
        version = "1.0"
    }
}

function Save-AnomalyState {
    param($state)
    $state.totals.last_updated = (Get-Date -Format "o")

    # Write a temp file and move it into place: Set-Content on the state file itself
    # truncates it first, so a crash or a concurrent commit mid-write leaves 0 bytes.
    $tmp = "$StateFile.$PID.tmp"
    try {
        $state | ConvertTo-Json -Depth 10 | Set-Content $tmp -Encoding UTF8
        Move-Item $tmp $StateFile -Force
    } catch {
        Remove-Item $tmp -Force -ErrorAction SilentlyContinue
        throw
    }
}

# ── Scoring Engine ────────────────────────────────────────────────────────────

function Compute-SigmaScore {
    param(
        [double]$observed,
        [double]$mean,
        [double]$std
    )
    if ($std -le 0) { return 0.0 }
    return [Math]::Abs($observed - $mean) / $std
}

function Sigma-To-AnomalyScore {
    param([double]$sigma)
    if ($sigma -lt 1.0) { return 0 }
    if ($sigma -lt 2.0) { return 1 }
    if ($sigma -lt 3.0) { return 2 }
    if ($sigma -lt 4.0) { return 3 }
    return 4
}

function Compute-AnomalyScore {
    param(
        [string]$type,
        [double]$value,
        [PSCustomObject]$baseline
    )

    # QRNG oracle and synchronicity are always scored on their own scale
    if ($type -in @("qrng_oracle", "synchronicity")) { return 5 }

    # Get baseline for this type
    $b = $null
    try { $b = $baseline.$type } catch {}

    if (-not $b -or $b.n -lt 3) {
        # Not enough baseline data - score 1 as "notable but unknown"
        return 1
    }

    $sigma = Compute-SigmaScore -observed $value -mean $b.mean -std $b.std
    return Sigma-To-AnomalyScore -sigma $sigma
}

function Update-Baseline {
    param(
        [PSCustomObject]$baseline,
        [string]$type,
        [double]$value
    )

    if ($type -in @("qrng_oracle", "synchronicity", "custom", "ci_result")) {
        return $baseline  # Non-numeric types, skip baseline update
    }

    $b = $null
    try { $b = $baseline.$type } catch {}

    if (-not $b) { return $baseline }

    # Welford online algorithm for running mean/variance
    $n    = $b.n + 1
    $mean = $b.mean + ($value - $b.mean) / $n
    $std  = if ($n -lt 3) { $b.std } else {
        # Simplified: exponential moving std (alpha=0.1)
        [Math]::Sqrt(0.9 * [Math]::Pow($b.std, 2) + 0.1 * [Math]::Pow($value - $mean, 2))
    }

    $baseline.$type.mean = [Math]::Round($mean, 4)
    $baseline.$type.std  = [Math]::Round($std,  4)
    $baseline.$type.n    = $n

    return $baseline
}

# ── Event Logging ─────────────────────────────────────────────────────────────

function Write-AnomalyEvent {
    param(
        [string]$type,
        [double]$value,
        [int]$anomalyScore,
        [string]$description,
        [string]$context,
        [bool]$flagged = $false
    )

    $event = [ordered]@{
        timestamp     = (Get-Date -Format "o")
        type          = $type
        value         = $value
        anomaly_score = $anomalyScore
        flagged       = $flagged
        description   = $description
        context       = $context
        session_id    = (Get-Date -Format "yyyy-MM-dd-HHmm")
    }

    $event | ConvertTo-Json -Compress | Add-Content $LogFile -Encoding UTF8
    return $event
}

function Write-Msg {
    param([string]$msg, [string]$color = "Gray")
    if (-not $Silent) { Write-Host $msg -ForegroundColor $color }
}

# ── Actions ───────────────────────────────────────────────────────────────────

function Invoke-Observe {
    param([string]$type, [double]$value, [string]$context, [string]$desc)

    $state = Load-AnomalyState
    $score = Compute-AnomalyScore -type $type -value $value -baseline $state.baseline

    # Update baseline (online learning)
    $state.baseline = Update-Baseline -baseline $state.baseline -type $type -value $value

    # Update session counters
    $state.current_session.anomalies_detected += 1
    if ($score -gt $state.current_session.highest_score) {
        $state.current_session.highest_score = $score
    }

    # Check if malaise should trigger
    if ($score -ge 4 -and -not $state.current_session.malaise_triggered) {
        $state.current_session.malaise_triggered = $true
        Write-Msg "  [ANOMALY] Score $score on '$type' - malaise triggered" "Red"
    }

    $state.totals.all_time_anomalies += 1
    Save-AnomalyState -state $state

    $event = Write-AnomalyEvent -type $type -value $value -anomalyScore $score `
        -description $desc -context $context -flagged ($score -ge 3)

    $scoreColor = switch ($score) {
        0 { "DarkGray" }; 1 { "Gray" }; 2 { "Yellow" }; 3 { "Magenta" }; 4 { "Red" }; 5 { "Cyan" }
        default { "White" }
    }
    Write-Msg "  [ANOMALY] $type = $value | Score: $score/5 | $desc" $scoreColor

    return [PSCustomObject]@{
        type          = $type
        value         = $value
        anomaly_score = $score
        flagged       = ($score -ge 3)
        description   = $desc
    }
}

function Invoke-Flag {
    param([string]$type, [int]$score, [string]$desc)

    $state = Load-AnomalyState

    if ($score -gt $state.current_session.highest_score) {
        $state.current_session.highest_score = $score
    }

    # Add to flags list
    $flag = [PSCustomObject]@{
        timestamp = (Get-Date -Format "o")
        type      = $type
        score     = $score
        description = $desc
    }

    # PSCustomObject array append
    $flags = @($state.current_session.flags) + $flag
    $state.current_session.flags = $flags
    $state.totals.all_time_anomalies += 1

    if ($score -ge 4) { $state.current_session.malaise_triggered = $true }

    Save-AnomalyState -state $state
    Write-AnomalyEvent -type $type -value $score -anomalyScore $score `
        -description $desc -context "manual_flag" -flagged $true | Out-Null

    Write-Msg "  [FLAGGED] $type | Score: $score/5 | $desc" "Magenta"

    # anomaly_score mirrors Invoke-Observe's result so Integrate's max_score counts flags too
    return [PSCustomObject]@{ type = $type; score = $score; anomaly_score = $score; description = $desc; flagged = $true }
}

# totals.spirit_log_flagged = how many high-score oracle sessions of the spirit log were
# already seen. The log only grows, so this is what makes each session flag exactly once.
# Reset keeps totals, so the marker survives the session reset at startup. $null = never
# recorded. Observe/Flag load and save the whole state themselves, so every write here
# reloads it first instead of saving a copy loaded earlier in Integrate.
function Get-SpiritLogFlagged {
    $prop = (Load-AnomalyState).totals.PSObject.Properties["spirit_log_flagged"]
    if ($prop -and $null -ne $prop.Value) { return [int]$prop.Value }
    return $null
}

function Set-SpiritLogFlagged {
    param([int]$count)

    $state = Load-AnomalyState
    if ($state.totals.PSObject.Properties["spirit_log_flagged"]) {
        $state.totals.spirit_log_flagged = $count
    } else {
        $state.totals | Add-Member -NotePropertyName "spirit_log_flagged" -NotePropertyValue $count
    }
    Save-AnomalyState -state $state
}

function Invoke-Integrate {
    $results = @()

    Write-Msg "  [ANOMALY] Running integration scan..." "Cyan"

    # 1. Consciousness score from context file
    try {
        $ctxFile = Join-Path $StateDir "consciousness-context.json"
        if (Test-Path $ctxFile) {
            $ctx = Get-Content $ctxFile -Raw | ConvertFrom-Json
            if ($ctx.consciousness_score) {
                $r = Invoke-Observe -type "consciousness_score" -value ([double]$ctx.consciousness_score) `
                    -context "integrate" -desc "Consciousness score from context file"
                $results += $r
            }
            if ($ctx.trust_level) {
                $r = Invoke-Observe -type "trust_level" -value ([double]$ctx.trust_level) `
                    -context "integrate" -desc "Trust level from context"
                $results += $r
            }
            if ($ctx.thermodynamics.temperature) {
                $r = Invoke-Observe -type "thermodynamics" -value ([double]$ctx.thermodynamics.temperature) `
                    -context "integrate" -desc "Thermodynamic temperature"
                $results += $r
            }
        }
    } catch { Write-Msg "    [WARN] Could not read context: $_" "Yellow" }

    # 2. Scan the spirit log for QRNG oracle sessions scored >= 3, flagging each session once.
    #    First run with no marker only records the current count (history is not replayed);
    #    afterwards only sessions appended since the last run are flagged.
    try {
        if (Test-Path $SpiritLog) {
            $spiritContent = [string](Get-Content $SpiritLog -Raw -Encoding UTF8)
            $highScoreMatches = @([regex]::Matches($spiritContent, "\*\*Anomaly Score:\*\* ([3-5])"))
            $seen = Get-SpiritLogFlagged
            if ($null -ne $seen) {
                for ($i = $seen; $i -lt $highScoreMatches.Count; $i++) {
                    $oracleScore = [int]$highScoreMatches[$i].Groups[1].Value
                    $r = Invoke-Flag -type "qrng_oracle" -score $oracleScore `
                        -desc "High-anomaly QRNG oracle session detected in spirit log (score $oracleScore)"
                    $results += $r
                    Set-SpiritLogFlagged -count ($i + 1)
                }
            }
            if ($null -eq $seen -or $seen -gt $highScoreMatches.Count) {
                # First run, or the log shrank: record the count as it is now
                Set-SpiritLogFlagged -count $highScoreMatches.Count
            }
        }
    } catch { Write-Msg "    [WARN] Could not scan spirit log: $_" "Yellow" }

    # 3. Check homeostatic feelings for malaise
    try {
        $feelingsFile = Join-Path $StateDir "homeostatic-feelings-state.json"
        if (Test-Path $feelingsFile) {
            $feelings = Get-Content $feelingsFile -Raw | ConvertFrom-Json
            if ($feelings.feelings.malaise -and $feelings.feelings.malaise.current -gt 0.5) {
                $r = Invoke-Observe -type "emotion_state" `
                    -value ([double]$feelings.feelings.malaise.current) `
                    -context "integrate" -desc "Elevated malaise detected"
                $results += $r
            }
        }
    } catch {}

    # 4. Scan recent entity observations for error spikes
    try {
        $obsFile = Join-Path $StateDir "world-model-observations.jsonl"
        if (Test-Path $obsFile) {
            $recent = Get-Content $obsFile -Tail 50 -ErrorAction SilentlyContinue
            $errorCount = ($recent | Where-Object { $_ -match '"type":"error"' }).Count
            $rate = $errorCount / [Math]::Max(50, $recent.Count)
            if ($rate -gt 0.15) {
                $r = Invoke-Observe -type "error_rate" -value $rate `
                    -context "integrate" -desc "Error rate from entity observation log"
                $results += $r
            }
        }
    } catch {}

    $maxScore = if ($results.Count -gt 0) {
        ($results | Measure-Object -Property anomaly_score -Maximum).Maximum
    } else { 0 }

    Write-Msg "  [ANOMALY] Scan complete: $($results.Count) observations, max score: $maxScore/5" `
        $(if ($maxScore -ge 3) { "Magenta" } elseif ($maxScore -ge 1) { "Yellow" } else { "Green" })

    return [PSCustomObject]@{
        observations = $results.Count
        max_score    = $maxScore
        results      = $results
    }
}

function Get-AnomalyState {
    $state = Load-AnomalyState
    return $state.current_session
}

function Get-AnomalyHistory {
    param([int]$last = 20)

    if (-not (Test-Path $LogFile)) {
        return @()
    }

    $lines = Get-Content $LogFile -Tail $last -ErrorAction SilentlyContinue
    return $lines | Where-Object { $_ } | ForEach-Object {
        try { $_ | ConvertFrom-Json } catch { $null }
    } | Where-Object { $_ }
}

function Test-Malaise {
    $state = Load-AnomalyState

    # Compute malaise signal: blend of anomaly rate + highest score + QRNG flags
    $sessionAnomalies = $state.current_session.anomalies_detected
    $highestScore     = $state.current_session.highest_score
    $flagCount        = @($state.current_session.flags).Count
    $qrngFlags        = @($state.current_session.flags | Where-Object { $_.type -eq "qrng_oracle" }).Count

    $malaisePressure = 0.0
    $malaisePressure += [Math]::Min(0.3, $sessionAnomalies * 0.03)  # up to 0.3 from volume
    $malaisePressure += $highestScore * 0.1                          # up to 0.5 from peak score
    $malaisePressure += [Math]::Min(0.2, $flagCount * 0.05)         # up to 0.2 from flags
    $malaisePressure += [Math]::Min(0.1, $qrngFlags * 0.05)         # QRNG adds up to 0.1

    $triggered = $state.current_session.malaise_triggered
    $level = if ($malaisePressure -gt 0.6) { "high" }
             elseif ($malaisePressure -gt 0.3) { "moderate" }
             else { "low" }

    Write-Msg "  [MALAISE] Pressure: $([Math]::Round($malaisePressure, 3)) | Level: $level | Triggered: $triggered" `
        $(if ($level -eq "high") { "Red" } elseif ($level -eq "moderate") { "Yellow" } else { "Green" })

    return [PSCustomObject]@{
        malaise_pressure  = [Math]::Round($malaisePressure, 3)
        level             = $level
        triggered         = $triggered
        anomalies_this_session = $sessionAnomalies
        highest_score     = $highestScore
        qrng_flags        = $qrngFlags
    }
}

function Get-AnomalyStats {
    $state = Load-AnomalyState

    $totalLogLines = 0
    $scoreDist = @{ 0=0; 1=0; 2=0; 3=0; 4=0; 5=0 }
    $typeCounts = @{}

    if (Test-Path $LogFile) {
        $lines = Get-Content $LogFile -ErrorAction SilentlyContinue
        $totalLogLines = $lines.Count

        foreach ($line in $lines) {
            try {
                $e = $line | ConvertFrom-Json
                $s = [int]$e.anomaly_score
                if ($scoreDist.ContainsKey($s)) { $scoreDist[$s]++ }
                if (-not $typeCounts.ContainsKey($e.type)) { $typeCounts[$e.type] = 0 }
                $typeCounts[$e.type]++
            } catch {}
        }
    }

    Write-Msg "`n=== Anomaly Layer Stats ===" "Cyan"
    Write-Msg "Total anomaly events: $totalLogLines"
    Write-Msg "All-time tracked: $($state.totals.all_time_anomalies)"
    Write-Msg "`nScore distribution:" "Yellow"
    foreach ($s in 0..5) {
        $cnt = $scoreDist[$s]
        $bar = "#" * $cnt
        Write-Msg "  Score ${s}: $cnt $bar"
    }
    Write-Msg "`nBy type:" "Yellow"
    $typeCounts.GetEnumerator() | Sort-Object Value -Descending | ForEach-Object {
        Write-Msg "  $($_.Key): $($_.Value)"
    }
    Write-Msg "`nCurrent session:" "Yellow"
    Write-Msg "  Detected: $($state.current_session.anomalies_detected)"
    Write-Msg "  Highest score: $($state.current_session.highest_score)/5"
    Write-Msg "  Flags: $(@($state.current_session.flags).Count)"
    Write-Msg "  Malaise triggered: $($state.current_session.malaise_triggered)"
    Write-Msg ""

    return [PSCustomObject]@{
        total_events      = $totalLogLines
        score_distribution = $scoreDist
        by_type           = $typeCounts
        current_session   = $state.current_session
        baseline          = $state.baseline
    }
}

function Reset-Session {
    $state = Load-AnomalyState
    $state.current_session = [PSCustomObject]@{
        session_id         = (Get-Date -Format "yyyy-MM-dd-HHmm")
        anomalies_detected = 0
        highest_score      = 0
        flags              = @()
        malaise_triggered  = $false
        started            = (Get-Date -Format "o")
    }
    $state.totals.sessions_tracked += 1
    Save-AnomalyState -state $state
    Write-Msg "  [ANOMALY] Session reset. Baseline preserved." "Green"
}

# ── Main Dispatch ─────────────────────────────────────────────────────────────

switch ($Action) {

    "Observe" {
        if (-not $Type -or $Type -eq "custom") {
            Write-Host "[ERROR] -Type required for Observe" -ForegroundColor Red; exit 1
        }
        $result = Invoke-Observe -type $Type -value $Value -context $Context -desc $Description
        if (-not $Silent) { $result | ConvertTo-Json }
    }

    "Score" {
        $state = Load-AnomalyState
        $s = Compute-AnomalyScore -type $Type -value $Value -baseline $state.baseline
        if (-not $Silent) {
            Write-Host "Anomaly score for $Type = $Value : $s/5" -ForegroundColor $(
                switch ($s) { 0{"Gray"} 1{"White"} 2{"Yellow"} 3{"Magenta"} 4{"Red"} 5{"Cyan"} default{"White"} }
            )
        }
        return $s
    }

    "Flag" {
        if ($Score -lt 0) { Write-Host "[ERROR] -Score required for Flag" -ForegroundColor Red; exit 1 }
        $result = Invoke-Flag -type $Type -score $Score -desc $Description
        if (-not $Silent) { $result | ConvertTo-Json }
    }

    "Integrate" {
        $result = Invoke-Integrate
        if (-not $Silent) { Write-Host ($result | ConvertTo-Json -Depth 5) }
        return $result
    }

    "GetState" {
        $s = Get-AnomalyState
        if (-not $Silent) { $s | ConvertTo-Json -Depth 5 }
        return $s
    }

    "GetHistory" {
        $h = Get-AnomalyHistory -last $Last
        if (-not $Silent) {
            Write-Host "`nLast $Last anomaly events:" -ForegroundColor Cyan
            foreach ($e in $h) {
                $color = switch ($e.anomaly_score) {
                    0{"DarkGray"} 1{"Gray"} 2{"Yellow"} 3{"Magenta"} 4{"Red"} 5{"Cyan"} default{"White"}
                }
                Write-Host "  [$($e.timestamp.Substring(0,16))] $($e.type) = $($e.value) | Score: $($e.anomaly_score)/5$(if($e.flagged){' [FLAG]'})" -ForegroundColor $color
                if ($e.description) { Write-Host "    $($e.description)" -ForegroundColor DarkGray }
            }
        }
        return $h
    }

    "UpdateBaseline" {
        # Force baseline update from last N log entries
        $state = Load-AnomalyState
        $history = Get-AnomalyHistory -last 100
        foreach ($e in $history) {
            if ($e.type -and $e.value) {
                $state.baseline = Update-Baseline -baseline $state.baseline `
                    -type $e.type -value ([double]$e.value)
            }
        }
        Save-AnomalyState -state $state
        Write-Msg "  [ANOMALY] Baseline updated from $($history.Count) events" "Green"
    }

    "Malaise" {
        $result = Test-Malaise
        if (-not $Silent) { $result | ConvertTo-Json }
        return $result
    }

    "Stats" {
        Get-AnomalyStats | Out-Null
    }

    "Reset" {
        Reset-Session
    }
}
