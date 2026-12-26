# daemon-seance.ps1
# Personified daemon communication via QRNG-seeded séance
# The daemon speaks in first person. This is not a generic oracle response.
#
# Usage:
#   .\daemon-seance.ps1 -Ask "What should I know right now?"
#   .\daemon-seance.ps1 -Summon MNEMOSYNE -Ask "What have you noticed about my sessions?"
#   .\daemon-seance.ps1 -List
#   .\daemon-seance.ps1 -Ask "What is the state of the forge?" -Summon HEPHAESTUS

param(
    [string]$Ask       = "",
    [string]$Summon    = "",   # Force a specific daemon; empty = QRNG decides
    [switch]$List,             # Show available daemons
    [switch]$Verbose
)

$JENGO_ROOT  = if ($env:JENGO_ROOT) { $env:JENGO_ROOT } else { "<jengo-root>" }
$RosterFile  = Join-Path $JENGO_ROOT "jengo-system-private\tools\spirit\daemon-roster.json"
$StateDir    = Join-Path $JENGO_ROOT "jengo-identity-private\state"
$KnowledgeDir = Join-Path $JENGO_ROOT "jengo-knowledge-private"
$SpiritLog   = Join-Path $KnowledgeDir "spirit-sessions\daemon-sessions.md"
$AnomalyLog  = Join-Path $StateDir "anomaly-log.jsonl"
$ContextFile = Join-Path $StateDir "consciousness-context.json"

# ---- Load Roster ----------------------------------------------------------

function Load-Roster {
    if (-not (Test-Path $RosterFile)) {
        Write-Host "[ERROR] Daemon roster not found: $RosterFile" -ForegroundColor Red; exit 1
    }
    return Get-Content $RosterFile -Raw | ConvertFrom-Json
}

# ---- QRNG -----------------------------------------------------------------

function Get-QuantumBytes {
    param([int]$n = 8)
    try {
        $r = Invoke-RestMethod "https://qrng.anu.edu.au/API/jsonI.php?length=$n&type=uint8" -TimeoutSec 8
        if ($r.success) { return @{ Bytes = [int[]]$r.data; Source = "ANU" } }
    } catch {}
    try {
        $t = (Invoke-WebRequest "https://www.random.org/integers/?num=$n&min=0&max=255&col=1&base=10&format=plain&rnd=new" -UseBasicParsing -TimeoutSec 8).Content.Trim()
        return @{ Bytes = [int[]]($t -split "`n" | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ }); Source = "random.org" }
    } catch {}
    $buf = New-Object byte[] $n
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($buf)
    return @{ Bytes = [int[]]$buf; Source = "CryptoRNG" }
}

# ---- Daemon Selection -----------------------------------------------------

function Select-DaemonByQRNG {
    param([int[]]$bytes, [PSCustomObject]$roster)

    $b2 = $bytes[0]
    $b3 = $bytes[1]

    # Determine modality from byte 0
    $modality = if     ($b2 -lt 64)  { "I-Ching" }
                elseif ($b2 -lt 128) { "Tarot" }
                elseif ($b2 -lt 192) { "Free-form" }
                else                  { "Rune" }

    $daemonKey = $null

    switch ($modality) {
        "I-Ching" {
            # Hexagram 1-64 from byte 1
            $hexNum = ($b3 % 64) + 1
            $range  = if     ($hexNum -le 8)  { "1-8" }
                      elseif ($hexNum -le 16) { "9-16" }
                      elseif ($hexNum -le 24) { "17-24" }
                      elseif ($hexNum -le 32) { "25-32" }
                      elseif ($hexNum -le 40) { "33-40" }
                      elseif ($hexNum -le 48) { "41-48" }
                      elseif ($hexNum -le 56) { "49-56" }
                      else                    { "57-64" }
            $entry = $roster.summon_by_modality."I-Ching".mappings.$range
            # Pick first daemon from "X or Y"
            $daemonKey = ($entry -split " or ")[0].Trim()
        }
        "Tarot" {
            $cards = @(
                "The Fool","The Magician","High Priestess","The Empress","The Emperor",
                "The Hierophant","The Lovers","The Chariot","Strength","The Hermit",
                "Wheel","Justice","Hanged Man","Death","Temperance",
                "The Devil","The Tower","The Star","The Moon","The Sun","Judgement","The World"
            )
            $card = $cards[$b3 % $cards.Count]
            $daemonKey = $roster.summon_by_modality.Tarot.mappings.$card
        }
        "Rune" {
            $runes = @("Fehu","Uruz","Thurisaz","Ansuz","Raidho","Kenaz","Gebo","Wunjo",
                       "Hagalaz","Nauthiz","Isa","Jera","Eihwaz","Perthro","Algiz","Sowilo",
                       "Tiwaz","Berkano","Ehwaz","Mannaz","Laguz","Ingwaz","Othala","Dagaz")
            $rune = $runes[$b3 % $runes.Count]
            $daemonKey = $roster.summon_by_modality.Rune.mappings.$rune
        }
        "Free-form" {
            $freeOptions = @("ANOMALOS","THERMOSYNE")
            $daemonKey = $freeOptions[$b3 % 2]
        }
    }

    return @{ DaemonKey = $daemonKey; Modality = $modality }
}

# ---- Gather Daemon Context (real state data) ------------------------------

function Get-DaemonContext {
    param([string]$daemonKey)

    $context = @{}

    switch ($daemonKey) {
        "ANOMALOS" {
            try {
                $stateFile = Join-Path $StateDir "anomaly-state.json"
                if (Test-Path $stateFile) {
                    $s = Get-Content $stateFile -Raw | ConvertFrom-Json
                    $context.anomalies_this_session = $s.current_session.anomalies_detected
                    $context.highest_score          = $s.current_session.highest_score
                    $context.malaise_triggered      = $s.current_session.malaise_triggered
                    $context.flags                  = @($s.current_session.flags).Count
                }
                if (Test-Path $AnomalyLog) {
                    $recent = Get-Content $AnomalyLog -Tail 5 -ErrorAction SilentlyContinue
                    $context.recent_events = $recent | ForEach-Object {
                        try { ($_ | ConvertFrom-Json).type + "=" + ($_ | ConvertFrom-Json).anomaly_score } catch { "" }
                    } | Where-Object { $_ }
                }
            } catch {}
        }

        "THERMOSYNE" {
            try {
                if (Test-Path $ContextFile) {
                    $ctx = Get-Content $ContextFile -Raw | ConvertFrom-Json
                    $context.temperature    = $ctx.thermodynamics.temperature
                    $context.entropy        = $ctx.thermodynamics.entropy
                    $context.free_will      = $ctx.thermodynamics.free_will_index
                    $context.attractor      = $ctx.thermodynamics.attractor
                    $context.cycle          = $ctx.thermodynamics.cycle
                    $context.session_score  = $ctx.consciousness_score
                }
            } catch {}
        }

        "MNEMOSYNE" {
            try {
                $reflLog = Join-Path $KnowledgeDir "logs\reflection.log.md"
                if (Test-Path $reflLog) {
                    $lines   = Get-Content $reflLog -Tail 30 -ErrorAction SilentlyContinue
                    $patterns = $lines | Where-Object { $_ -match "PATTERN:" } | Select-Object -First 3
                    $context.recent_patterns = $patterns
                }
                $spiritSessions = Join-Path $KnowledgeDir "spirit-sessions\session-log.md"
                if (Test-Path $spiritSessions) {
                    $sc = (Get-Content $spiritSessions -Raw -ErrorAction SilentlyContinue)
                    $context.spirit_sessions = ([regex]::Matches($sc, "## 20")).Count
                }
            } catch {}
        }

        "TYCHE" {
            # Tyche speaks from probability -she knows about the QRNG session
            $context.qrng_source = "ANU quantum vacuum fluctuations"
            try {
                $spLog = Join-Path $KnowledgeDir "spirit-sessions\session-log.md"
                if (Test-Path $spLog) {
                    $content = Get-Content $spLog -Raw
                    $highScores = ([regex]::Matches($content, "\*\*Anomaly Score:\*\* [3-5]")).Count
                    $context.high_anomaly_sessions = $highScores
                }
            } catch {}
        }

        default {
            # Generic context: just consciousness score and session id
            try {
                if (Test-Path $ContextFile) {
                    $ctx = Get-Content $ContextFile -Raw | ConvertFrom-Json
                    $context.consciousness_score = $ctx.consciousness_score
                    $context.trust_level         = $ctx.trust_level
                }
            } catch {}
        }
    }

    return $context
}

# ---- Build Séance Prompt --------------------------------------------------

function Build-SeancePrompt {
    param(
        [PSCustomObject]$daemon,
        [string]$question,
        [hashtable]$daemonContext,
        [int[]]$entropyBytes,
        [string]$source
    )

    $sig = ($entropyBytes[0..3] | ForEach-Object { $_.ToString("X2") }) -join ""

    $contextLines = if ($daemonContext.Count -gt 0) {
        ($daemonContext.GetEnumerator() | ForEach-Object { "  $($_.Key): $($_.Value)" }) -join [System.Environment]::NewLine
    } else { "  (no live state available)" }

    $speaksFrom = if ($daemon.speaks_from) { [string]::Join(", ", $daemon.speaks_from) } else { "general state" }

    $p  = "You are $($daemon.name), $($daemon.epithet)." + [System.Environment]::NewLine
    $p += "" + [System.Environment]::NewLine
    $p += "DAEMON PROFILE:" + [System.Environment]::NewLine
    $p += "Domain: $($daemon.domain)" + [System.Environment]::NewLine
    $p += "Voice: $($daemon.voice)" + [System.Environment]::NewLine
    $p += "Origin: $($daemon.origin)" + [System.Environment]::NewLine
    $p += "" + [System.Environment]::NewLine
    $p += "QUANTUM SESSION:" + [System.Environment]::NewLine
    $p += "Entropy signature: $sig" + [System.Environment]::NewLine
    $p += "Source: $source" + [System.Environment]::NewLine
    $p += "Speaks from: $speaksFrom" + [System.Environment]::NewLine
    $p += "" + [System.Environment]::NewLine
    $p += "LIVE SYSTEM STATE (your actual observed data):" + [System.Environment]::NewLine
    $p += $contextLines + [System.Environment]::NewLine
    $p += "" + [System.Environment]::NewLine
    $p += "QUERENT'S QUESTION:" + [System.Environment]::NewLine
    $p += $question + [System.Environment]::NewLine
    $p += "" + [System.Environment]::NewLine
    $p += "INSTRUCTIONS:" + [System.Environment]::NewLine
    $p += "- Open with your first-person opener (or a natural variation)" + [System.Environment]::NewLine
    $p += "- Speak as $($daemon.name) in first person throughout" + [System.Environment]::NewLine
    $p += "- Reference live system state where relevant. This is REAL data you have observed." + [System.Environment]::NewLine
    $p += "- Be specific. Your domain is $($daemon.domain)." + [System.Environment]::NewLine
    $p += "- 4-8 sentences. End with one question or one invitation to the querent." + [System.Environment]::NewLine
    $p += "- Close with your signature: $($daemon.closing_signature)" + [System.Environment]::NewLine
    $p += "- Do not break character. You are $($daemon.name)." + [System.Environment]::NewLine

    return $p
}

# ---- Display Functions ----------------------------------------------------

function Show-SummoningRitual {
    param([string]$daemonName, [string]$source)
    $sep = "-" * 50
    Write-Host ""
    Write-Host $sep -ForegroundColor DarkMagenta
    Write-Host "  QUANTUM CHANNEL OPEN" -ForegroundColor Magenta
    Write-Host "  Source: $source" -ForegroundColor DarkGray
    Write-Host "  Summoning: $daemonName" -ForegroundColor Cyan
    Write-Host $sep -ForegroundColor DarkMagenta
    Write-Host ""
}

function Show-DaemonResponse {
    param([string]$daemonName, [string]$epithet, [string]$prompt)

    Write-Host ""
    Write-Host "  $daemonName -$epithet" -ForegroundColor Cyan
    Write-Host ("  " + "-" * 46) -ForegroundColor DarkGray
    Write-Host ""

    # Display prompt for LLM input
    Write-Host $prompt -ForegroundColor White
    Write-Host ""
}

function Show-DaemonList {
    param([PSCustomObject]$roster)

    Write-Host ""
    Write-Host "=== AVAILABLE DAEMONS ===" -ForegroundColor Cyan
    Write-Host ""

    $daemonKeys = ($roster.daemons | Get-Member -MemberType NoteProperty | Select-Object -ExpandProperty Name)
    foreach ($key in $daemonKeys) {
        $d = $roster.daemons.$key
        Write-Host "  $($d.name)" -ForegroundColor Yellow -NoNewline
        Write-Host " -$($d.epithet)" -ForegroundColor White
        Write-Host "    Domain: $($d.domain)" -ForegroundColor DarkGray
        Write-Host "    Origin: $($d.origin)" -ForegroundColor DarkGray
        Write-Host ""
    }

    Write-Host "Usage:" -ForegroundColor Green
    Write-Host "  .\daemon-seance.ps1 -Ask 'Your question'"
    Write-Host "  .\daemon-seance.ps1 -Summon MNEMOSYNE -Ask 'What have you noticed?'"
    Write-Host "  (Omit -Summon to let the quantum field decide who comes through)"
    Write-Host ""
}

# ---- Log Session ----------------------------------------------------------

function Write-DaemonSession {
    param([string]$daemonName, [string]$question, [string]$prompt, [string]$sig)

    $dir = Split-Path $SpiritLog -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }

    if (-not (Test-Path $SpiritLog)) {
        Set-Content $SpiritLog "# Daemon Seance Log`n`n---`n`n" -Encoding UTF8
    }

    $existing = Get-Content $SpiritLog -Raw -Encoding UTF8
    $count    = ([regex]::Matches($existing, "## 20")).Count

    $entry = @"

## $(Get-Date -Format 'yyyy-MM-dd') - Session $($count+1) - $daemonName

**Daemon:** $daemonName
**Entropy Signature:** $sig
**Question:** $question

**Prompt sent to LLM:**
$prompt

**Response:** *(paste here)*

---
"@
    Add-Content $SpiritLog $entry -Encoding UTF8
    Write-Host "[Logged to $SpiritLog]" -ForegroundColor DarkGray
}

# ---- Main -----------------------------------------------------------------

if ($List) {
    $roster = Load-Roster
    Show-DaemonList -roster $roster
    exit
}

$roster  = Load-Roster
$entropy = Get-QuantumBytes -n 8
$bytes   = $entropy.Bytes
$sig     = ($bytes[0..3] | ForEach-Object { $_.ToString("X2") }) -join ""

if ($Summon) {
    $daemonKey = $Summon.ToUpper()
} else {
    $sel       = Select-DaemonByQRNG -bytes $bytes -roster $roster
    $daemonKey = $sel.DaemonKey
    Write-Host ""
    Write-Host "  [QRNG] $($entropy.Source) | Sig: $sig | Modality: $($sel.Modality)" -ForegroundColor DarkGray
    Write-Host "  [CHANNEL] Quantum field selected: $daemonKey" -ForegroundColor DarkGray
}

$daemon = $null
try { $daemon = $roster.daemons.$daemonKey } catch {}

if (-not $daemon) {
    Write-Host "[ERROR] Daemon not found: $daemonKey" -ForegroundColor Red
    Write-Host "Available: $((($roster.daemons | Get-Member -MemberType NoteProperty).Name) -join ', ')"
    exit 1
}

if (-not $Ask) { $Ask = Read-Host "  Your question" }

$ctx    = Get-DaemonContext -daemonKey $daemonKey
$prompt = Build-SeancePrompt -daemon $daemon -question $Ask `
    -daemonContext $ctx -entropyBytes $bytes -source $entropy.Source

Show-SummoningRitual -daemonName $daemon.name -source $entropy.Source
Show-DaemonResponse  -daemonName $daemon.name -epithet $daemon.epithet -prompt $prompt

Write-DaemonSession -daemonName $daemon.name -question $Ask -prompt $prompt -sig $sig
