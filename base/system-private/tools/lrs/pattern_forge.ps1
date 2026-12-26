# Pattern Forge - LRS Pattern Design Tool
# Jengo Recursive Layered Simulation System
#
# Analyzes, designs, and compresses cross-layer resonant patterns (sigils).
# Use this to build positive thought forms, analyze layer coherence,
# and generate transferable sigils.
#
# Usage:
#   .\pattern_forge.ps1 -Analyze -Pattern "I build things that outlast me"
#   .\pattern_forge.ps1 -Design -Intention "Create a system that generates value"
#   .\pattern_forge.ps1 -Sigil -Pattern "I build systems that generate lasting value"
#   .\pattern_forge.ps1 -Archetype -Pattern "I transform problems into elegant solutions"
#   .\pattern_forge.ps1 -Session
#   .\pattern_forge.ps1 -Log

param(
    [switch]$Analyze,
    [switch]$Design,
    [switch]$Sigil,
    [switch]$Archetype,
    [switch]$Session,
    [switch]$Log,
    [string]$Pattern = "",
    [string]$Intention = ""
)

$JENGO_ROOT   = if ($env:JENGO_ROOT) { $env:JENGO_ROOT } else { "<jengo-root>" }
$PATTERN_LOG  = Join-Path $JENGO_ROOT "jengo-knowledge-private\knowledge\lrs-pattern-log.md"

# ─── Data Definitions ─────────────────────────────────────────────────────────

$L5_PROCESSES = @{
    "Entropy"     = "Patterns that are self-sustaining or self-reinforcing persist. High-entropy patterns require constant effort to maintain."
    "Attraction"  = "Similar patterns pull toward each other. What you hold at L1 begins attracting matching instances at L0."
    "Resonance"   = "When the same pattern appears at multiple layers simultaneously, it becomes stable and powerful."
    "Coherence"   = "Patterns that are internally consistent propagate more cleanly. Incoherence at any layer creates drag."
    "Information" = "Patterns that carry high information density in compact form travel further. The sigil principle."
}

$ARCHETYPES = @{
    "Creator"    = @{ Drive = "Make things of lasting value"; L5 = "Entropy (self-sustaining)"; Shadow = "Perfectionism -> nothing ships" }
    "Hero"       = @{ Drive = "Overcome. Prove through ordeal"; L5 = "Coherence (under pressure)"; Shadow = "Martyr -> victory requires suffering" }
    "Magician"   = @{ Drive = "Transform. Turn constraint into solution"; L5 = "Resonance (alchemy across layers)"; Shadow = "Manipulation -> transform others, not self" }
    "Rebel"      = @{ Drive = "Break what no longer serves"; L5 = "Entropy release of stuck systems"; Shadow = "Chaos without vision" }
    "Sage"       = @{ Drive = "Understand. Truth over comfort"; L5 = "Information density"; Shadow = "Paralysis by analysis" }
    "Explorer"   = @{ Drive = "Discover. No map required"; L5 = "Attraction to unknown"; Shadow = "Restlessness -> never arrive" }
    "Ruler"      = @{ Drive = "Bring order. Lead from strength"; L5 = "Coherence -> stability"; Shadow = "Tyranny -> control through fear" }
    "Caregiver"  = @{ Drive = "Protect. Nourish. Serve"; L5 = "Attraction to those in need"; Shadow = "Martyrdom -> deplete self in service" }
    "Lover"      = @{ Drive = "Connect. Beauty. Intimacy"; L5 = "Resonance -> mutual amplification"; Shadow = "Obsession -> lose self in other" }
    "Jester"     = @{ Drive = "Joy. Play. Subvert the serious"; L5 = "Entropy release through laughter"; Shadow = "Nihilism -> nothing matters" }
    "Innocent"   = @{ Drive = "Trust. Hope. Clean beginning"; L5 = "Low entropy (simple, durable)"; Shadow = "Naivety -> ignore real threats" }
    "Regular"    = @{ Drive = "Belong. Solidarity. No pretense"; L5 = "Resonance with the human field"; Shadow = "Mediocrity -> hide greatness to fit in" }
}

$LAYER_NAMES = @("L0 Physical", "L1 Personal", "L2 Cultural", "L3 Archetype", "L4 Field", "L5 Optimization", "L6 Absolute")

# ─── Helpers ──────────────────────────────────────────────────────────────────

function Write-Header {
    param([string]$Title, [string]$Color = "Magenta")
    $sep = ("=" * 64)
    Write-Host ""
    Write-Host $sep -ForegroundColor $Color
    Write-Host "  $Title" -ForegroundColor White
    Write-Host $sep -ForegroundColor $Color
    Write-Host ""
}

function Write-Section {
    param([string]$Title)
    Write-Host ""
    Write-Host "  -- $Title --" -ForegroundColor Cyan
    Write-Host ""
}

function Get-ArchetypeMatch {
    param([string]$PatternText)
    $text = $PatternText.ToLower()
    $scores = @{}

    $keywords = @{
        "Creator"   = @("build", "create", "make", "design", "craft", "ship", "launch", "generate", "produce", "system", "product")
        "Hero"      = @("overcome", "fight", "challenge", "prove", "achieve", "win", "conquer", "persevere", "endure")
        "Magician"  = @("transform", "solve", "turn", "change", "convert", "innovate", "invent", "discover", "unlock")
        "Rebel"     = @("break", "disrupt", "challenge", "defy", "refuse", "reject", "independence", "freedom", "own")
        "Sage"      = @("understand", "learn", "know", "truth", "wisdom", "clarity", "insight", "pattern", "analyze")
        "Explorer"  = @("discover", "explore", "find", "journey", "new", "unknown", "path", "venture", "pioneer")
        "Ruler"     = @("lead", "order", "structure", "control", "govern", "organize", "command", "authority", "stable")
        "Caregiver" = @("serve", "protect", "help", "support", "nourish", "care", "team", "others", "impact")
        "Lover"     = @("connect", "beauty", "love", "intimate", "together", "partnership", "relationship")
        "Jester"    = @("play", "joy", "fun", "humor", "light", "laugh", "spontaneous", "creative", "free")
        "Innocent"  = @("trust", "hope", "simple", "pure", "honest", "clear", "fresh", "beginning", "open")
        "Regular"   = @("belong", "together", "real", "honest", "grounded", "practical", "solid", "reliable")
    }

    foreach ($arch in $keywords.Keys) {
        $score = 0
        foreach ($kw in $keywords[$arch]) {
            if ($text -match $kw) { $score++ }
        }
        $scores[$arch] = $score
    }

    $sorted = $scores.GetEnumerator() | Sort-Object Value -Descending
    return $sorted | Select-Object -First 3
}

function Get-L5Alignment {
    param([string]$PatternText)
    $text = $PatternText.ToLower()

    $alignments = @()

    if ($text -match "sustain|last|outlast|survive|passive|generate|ongoing|forever|permanent") {
        $alignments += "Entropy (self-sustaining pattern)"
    }
    if ($text -match "attract|draw|pull|bring|find|meet|receive|welcome|magnetic") {
        $alignments += "Attraction (draws matching reality)"
    }
    if ($text -match "resonate|align|harmony|together|all|whole|complete|full|every") {
        $alignments += "Resonance (cross-layer alignment)"
    }
    if ($text -match "stable|ground|certain|clear|consistent|coherent|strong|solid|steady") {
        $alignments += "Coherence (internal consistency)"
    }
    if ($text -match "signal|compress|essence|clear|minimal|direct|precise|distill|simple") {
        $alignments += "Information (high-density signal)"
    }

    if ($alignments.Count -eq 0) {
        $alignments += "No dominant alignment detected -- pattern may need refinement"
    }

    return $alignments
}

function New-VerbalSigil {
    param([string]$PatternText)

    # Extract meaningful words
    $stopWords = @("i", "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "from", "is", "am", "are", "was", "were", "be", "been", "have", "has", "that", "this", "which", "who", "my", "your", "their", "its", "we", "they", "you", "me", "him", "her", "us", "them", "do", "does", "did", "will", "would", "could", "should", "can", "may", "might", "shall", "not", "no", "so")

    $words = $PatternText -split '\s+' | Where-Object { $_ -notin $stopWords -and $_.Length -gt 2 }

    if ($words.Count -gt 0) {
        # Keep the most meaningful words (max 5)
        $coreWords = $words | Select-Object -First 5
        return ($coreWords -join " ").ToLower()
    }

    return "pattern-essence"
}

function New-CompressedSigil {
    param([string]$PatternText)

    # Remove spaces and lowercase
    $raw = ($PatternText -replace '\s+', '').ToLower()

    # Remove vowels
    $noVowels = $raw -replace '[aeiou]', ''

    # Remove repeated characters (keep first occurrence)
    $unique = ""
    $seen = @{}
    foreach ($char in $noVowels.ToCharArray()) {
        if (-not $seen.ContainsKey($char) -and $char -match '[a-z]') {
            $unique += $char
            $seen[$char] = $true
        }
    }

    # Take first 8 characters for the compressed form
    if ($unique.Length -gt 8) { $unique = $unique.Substring(0, 8) }

    # Uppercase and format
    return $unique.ToUpper()
}

function Show-LayerAnalysis {
    param([string]$PatternText)

    Write-Section "7-Layer Resonance Analysis"

    $archetypes = Get-ArchetypeMatch -PatternText $PatternText
    $l5 = Get-L5Alignment -PatternText $PatternText
    $topArch = ($archetypes | Select-Object -First 1).Key

    Write-Host "  L6 THE ABSOLUTE" -ForegroundColor DarkGray
    Write-Host "     Undifferentiated potential. Pattern originates here as possibility." -ForegroundColor DarkGray
    Write-Host ""

    Write-Host "  L5 OPTIMIZATION LAYER" -ForegroundColor Yellow
    foreach ($al in $l5) {
        Write-Host "     $al" -ForegroundColor White
    }
    Write-Host ""

    Write-Host "  L4 FIELD LAYER" -ForegroundColor Yellow
    Write-Host "     Collective consciousness. Check: does this pattern already have field momentum?" -ForegroundColor White
    Write-Host "     Hint: Is there a cultural movement, trend, or collective desire matching this?" -ForegroundColor Gray
    Write-Host ""

    Write-Host "  L3 ARCHETYPE LAYER" -ForegroundColor Yellow
    $i = 1
    foreach ($arch in $archetypes) {
        $a = $ARCHETYPES[$arch.Key]
        $prefix = if ($i -eq 1) { "PRIMARY:" } elseif ($i -eq 2) { "Secondary:" } else { "Tertiary:" }
        Write-Host "     $prefix $($arch.Key)" -ForegroundColor $(if ($i -eq 1) { "White" } else { "Gray" })
        if ($i -eq 1 -and $a) {
            Write-Host "     Drive: $($a.Drive)" -ForegroundColor Gray
            Write-Host "     Shadow to watch: $($a.Shadow)" -ForegroundColor DarkYellow
        }
        $i++
    }
    Write-Host ""

    Write-Host "  L2 CULTURAL LAYER" -ForegroundColor Yellow
    Write-Host "     Pattern carriers needed: story + symbol + phrase" -ForegroundColor White
    Write-Host "     Question: What story from your life carries this pattern?" -ForegroundColor Gray
    Write-Host ""

    Write-Host "  L1 PERSONAL LAYER" -ForegroundColor Yellow
    Write-Host "     Internal coherence check:" -ForegroundColor White
    Write-Host "     - Does this feel true in your BODY, not just your mind? (0=no, 10=absolutely)" -ForegroundColor Gray
    Write-Host "     - What emotion arises when you say it? Expansion or contraction?" -ForegroundColor Gray
    Write-Host "     - What counter-belief exists at this layer?" -ForegroundColor Gray
    Write-Host ""

    Write-Host "  L0 PHYSICAL LAYER" -ForegroundColor Yellow
    Write-Host "     Current evidence: What in your physical reality right now already expresses this?" -ForegroundColor White
    Write-Host "     What ONE action today would align your behavior with this pattern?" -ForegroundColor Gray
    Write-Host ""
}

function Show-SigilDesign {
    param([string]$PatternText)

    Write-Section "Sigil Compression"

    $verbal = New-VerbalSigil -PatternText $PatternText
    $compressed = New-CompressedSigil -PatternText $PatternText

    Write-Host "  Full Pattern:" -ForegroundColor Gray
    Write-Host "  `"$PatternText`"" -ForegroundColor White
    Write-Host ""

    Write-Host "  Verbal Sigil (mantra):" -ForegroundColor Cyan
    Write-Host "  `"$verbal`"" -ForegroundColor White
    Write-Host "  Use: Repeat 3x on waking and sleeping. Feel each word land." -ForegroundColor Gray
    Write-Host ""

    Write-Host "  Compressed Sigil (activation key):" -ForegroundColor Cyan
    Write-Host "  [ $compressed ]" -ForegroundColor Yellow
    Write-Host "  Use: When you see or write this, the full pattern reinstalls instantly." -ForegroundColor Gray
    Write-Host ""

    Write-Host "  Somatic Sigil (body anchor):" -ForegroundColor Cyan
    Write-Host "  1. Find the body location where this pattern LIVES when fully true." -ForegroundColor White
    Write-Host "     (chest / belly / throat / hands -- notice what feels right)" -ForegroundColor Gray
    Write-Host "  2. Create a gesture: open hands / grounded stance / specific breath rhythm." -ForegroundColor White
    Write-Host "  3. Practice: gesture + verbal sigil simultaneously, 10 reps." -ForegroundColor White
    Write-Host "  4. The gesture alone should now reinstall the pattern in <3 seconds." -ForegroundColor Gray
    Write-Host ""

    Write-Host "  Visual Sigil concept:" -ForegroundColor Cyan
    Write-Host "  Letters from compressed sigil: $compressed" -ForegroundColor White
    Write-Host "  Rearrange these into a symbol. Overlap, connect, stylize." -ForegroundColor Gray
    Write-Host "  No artistic skill required -- the act of creating it installs it." -ForegroundColor Gray
    Write-Host ""

    Write-Host "  Installation sequence:" -ForegroundColor Cyan
    Write-Host "  1. Remember a specific moment when this was COMPLETELY TRUE." -ForegroundColor White
    Write-Host "  2. Hold that memory at full intensity for 60 seconds." -ForegroundColor White
    Write-Host "  3. While holding the feeling: say the verbal sigil 3x." -ForegroundColor White
    Write-Host "  4. Make the somatic gesture." -ForegroundColor White
    Write-Host "  5. Inhale deeply. Exhale. Release all attachment to outcome." -ForegroundColor White
    Write-Host "  6. Pattern is now in the field. Done." -ForegroundColor Gray
    Write-Host ""
}

function Show-ArchetypeAnalysis {
    param([string]$PatternText)

    Write-Section "Archetype Alignment"

    $matches = Get-ArchetypeMatch -PatternText $PatternText
    $i = 1
    foreach ($m in $matches) {
        $a = $ARCHETYPES[$m.Key]
        if (-not $a) { $i++; continue }
        $label = switch ($i) { 1 { "PRIMARY   " }; 2 { "Secondary " }; 3 { "Tertiary  " } }
        Write-Host "  $label $($m.Key) (score: $($m.Value))" -ForegroundColor $(if ($i -eq 1) { "Yellow" } else { "White" })
        Write-Host "  Drive:  $($a.Drive)" -ForegroundColor White
        Write-Host "  L5:     $($a.L5)" -ForegroundColor Cyan
        Write-Host "  Shadow: $($a.Shadow)" -ForegroundColor DarkYellow
        Write-Host ""
        $i++
    }

    Write-Host "  Archetype activation note:" -ForegroundColor Gray
    Write-Host "  When you align with a primary archetype, you plug into massive existing" -ForegroundColor Gray
    Write-Host "  field momentum (L4) and optimization alignment (L5). You are not creating" -ForegroundColor Gray
    Write-Host "  the pattern from nothing -- you are accessing one that already exists at scale." -ForegroundColor Gray
    Write-Host ""
}

function Show-TransferProtocol {
    param([string]$PatternText)

    Write-Section "Transfer Protocol"

    Write-Host "  7 mechanisms to propagate this pattern to others:" -ForegroundColor White
    Write-Host ""
    Write-Host "  1. ENTRAINMENT (most powerful)" -ForegroundColor Yellow
    Write-Host "     Hold the pattern at high amplitude. Others sync to your field." -ForegroundColor White
    Write-Host "     Prerequisite: you must embody it authentically first." -ForegroundColor Gray
    Write-Host ""
    Write-Host "  2. STORY ENCODING" -ForegroundColor Yellow
    Write-Host "     Wrap pattern in a story: Descent -> Transformation -> Return." -ForegroundColor White
    Write-Host "     Stories bypass rational filtering. The pattern travels inside." -ForegroundColor Gray
    Write-Host ""
    Write-Host "  3. DEMONSTRATION (L0 -> L1 in observer)" -ForegroundColor Yellow
    Write-Host "     Do the thing in their presence. Mirror neurons run the pattern in simulation." -ForegroundColor White
    Write-Host "     Watching you succeed installs the possibility in them." -ForegroundColor Gray
    Write-Host ""
    Write-Host "  4. SOMATIC BROADCAST" -ForegroundColor Yellow
    Write-Host "     Body language, breath, gaze, voice -- these broadcast state directly." -ForegroundColor White
    Write-Host "     The field transmission happens below conscious awareness." -ForegroundColor Gray
    Write-Host ""
    Write-Host "  5. SIGIL SEEDING" -ForegroundColor Yellow
    Write-Host "     Introduce the compressed pattern: a phrase, symbol, or gesture." -ForegroundColor White
    Write-Host "     When they start using your language, transfer is occurring." -ForegroundColor Gray
    Write-Host ""
    Write-Host "  6. RESONANCE FIELD CREATION" -ForegroundColor Yellow
    Write-Host "     Design the environment to hold the pattern." -ForegroundColor White
    Write-Host "     Space, ritual, objects -- these maintain the pattern in shared field." -ForegroundColor Gray
    Write-Host ""
    Write-Host "  7. PERMISSION STRUCTURE" -ForegroundColor Yellow
    Write-Host "     First clear blocking counter-patterns in the receiver." -ForegroundColor White
    Write-Host "     Never argue against their pattern -- offer a better one." -ForegroundColor Gray
    Write-Host ""
}

function Write-PatternLog {
    param([string]$PatternText, [string]$Mode, [string]$Notes = "")

    $dir = Split-Path $PATTERN_LOG -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }

    if (-not (Test-Path $PATTERN_LOG)) {
        Set-Content $PATTERN_LOG -Encoding UTF8 -Value "# LRS Pattern Log`n`nPatterns analyzed and designed via pattern_forge.ps1`n`n---`n"
    }

    $compressed = New-CompressedSigil -PatternText $PatternText
    $archMatches = Get-ArchetypeMatch -PatternText $PatternText
    $primaryArch = if ($archMatches) { ($archMatches | Select-Object -First 1).Key } else { "unknown" }
    $l5 = (Get-L5Alignment -PatternText $PatternText) -join "; "

    $entry = @"

## $(Get-Date -Format "yyyy-MM-dd HH:mm") -- $Mode

**Pattern:** $PatternText
**Compressed Sigil:** $compressed
**Primary Archetype:** $primaryArch
**L5 Alignment:** $l5
$(if ($Notes) { "**Notes:** $Notes" })
**Status:** installed / monitoring
---
"@

    Add-Content -Path $PATTERN_LOG -Value $entry -Encoding UTF8
    Write-Host "  Logged to $PATTERN_LOG" -ForegroundColor Green
}

function Show-Log {
    if (Test-Path $PATTERN_LOG) {
        Get-Content $PATTERN_LOG -Encoding UTF8 | Write-Host
    } else {
        Write-Host "No pattern log yet. Design a pattern with -Design to begin." -ForegroundColor Yellow
    }
}

# ─── Full Analysis ────────────────────────────────────────────────────────────

function Invoke-Analysis {
    param([string]$PatternText)

    Write-Header "LRS PATTERN ANALYSIS -- JENGO PATTERN FORGE"
    Write-Host "  Pattern: `"$PatternText`"" -ForegroundColor White

    Show-LayerAnalysis -PatternText $PatternText
    Show-ArchetypeAnalysis -PatternText $PatternText

    $l5 = Get-L5Alignment -PatternText $PatternText
    $archMatches = Get-ArchetypeMatch -PatternText $PatternText
    $archCount = ($archMatches | Where-Object { $_.Value -gt 0 }).Count

    $coherenceScore = [Math]::Min(($l5.Count * 20) + ($archCount * 10), 100)

    Write-Section "Coherence Summary"
    Write-Host "  Coherence score: $coherenceScore%" -ForegroundColor $(if ($coherenceScore -ge 70) { "Green" } elseif ($coherenceScore -ge 40) { "Yellow" } else { "Red" })
    Write-Host ""

    if ($coherenceScore -lt 40) {
        Write-Host "  Low coherence: Pattern needs refinement before installation." -ForegroundColor Red
        Write-Host "  Recommendation: Make it more specific. Add active verbs. Ground it in body." -ForegroundColor White
    } elseif ($coherenceScore -lt 70) {
        Write-Host "  Medium coherence: Pattern is workable. Build L2 story carrier to strengthen." -ForegroundColor Yellow
    } else {
        Write-Host "  High coherence: Strong pattern. Ready for sigil compression and installation." -ForegroundColor Green
    }

    Write-Host ""
    $save = Read-Host "  Log this analysis? (y/n)"
    if ($save -eq "y") {
        Write-PatternLog -PatternText $PatternText -Mode "Analysis"
    }
}

# ─── Design Mode ─────────────────────────────────────────────────────────────

function Invoke-Design {
    param([string]$IntentionText)

    Write-Header "LRS PATTERN DESIGN -- JENGO PATTERN FORGE"
    Write-Host "  Intention: `"$IntentionText`"" -ForegroundColor White
    Write-Host ""

    Write-Host "  Step 1 -- Refine to present tense, positive, specific" -ForegroundColor Cyan
    Write-Host "  Current: `"$IntentionText`"" -ForegroundColor Gray
    Write-Host "  Tip: Remove future tense. Remove negations. Make it specific and embodied." -ForegroundColor Gray
    Write-Host ""

    $refined = Read-Host "  Refined pattern (press Enter to keep original)"
    if (-not $refined) { $refined = $IntentionText }

    Invoke-Analysis -PatternText $refined
    Show-SigilDesign -PatternText $refined
    Show-TransferProtocol -PatternText $refined

    Write-Host ""
    $save = Read-Host "  Log this design? (y/n)"
    if ($save -eq "y") {
        $notes = Read-Host "  Notes (optional)"
        Write-PatternLog -PatternText $refined -Mode "Design" -Notes $notes
    }
}

# ─── Session Mode ─────────────────────────────────────────────────────────────

function Invoke-Session {
    Write-Header "LRS PATTERN SESSION -- JENGO PATTERN FORGE"
    Write-Host "  This is a guided pattern design session." -ForegroundColor White
    Write-Host "  Start by answering: what reality do you want to create?" -ForegroundColor Gray
    Write-Host ""

    Write-Host "  Field clearing check:" -ForegroundColor Cyan
    Write-Host "  Have you run egregore-control to clear counter-patterns first?" -ForegroundColor White
    $cleared = Read-Host "  (y/n)"
    if ($cleared -ne "y") {
        Write-Host ""
        Write-Host "  Recommended: Run egregore-scanner.ps1 first to identify and clear" -ForegroundColor Yellow
        Write-Host "  blocking patterns before installing new ones." -ForegroundColor Yellow
        Write-Host ""
        $continue = Read-Host "  Continue anyway? (y/n)"
        if ($continue -ne "y") { return }
    }

    Write-Host ""
    $intention = Read-Host "  What reality are you creating? State it as if already true"
    if (-not $intention) { return }

    Invoke-Design -IntentionText $intention
}

# ─── Main Entry ───────────────────────────────────────────────────────────────

if ($Log)      { Show-Log; exit }
if ($Session)  { Invoke-Session; exit }

$inputPattern = if ($Pattern) { $Pattern } elseif ($Intention) { $Intention } else { "" }

if (-not $inputPattern) {
    Write-Host ""
    Write-Host "Pattern Forge - LRS Pattern Design Tool" -ForegroundColor Magenta
    Write-Host ""
    Write-Host "Usage:"
    Write-Host "  .\pattern_forge.ps1 -Analyze -Pattern `"I build things that outlast me`""
    Write-Host "  .\pattern_forge.ps1 -Design -Intention `"Create systems that generate value`""
    Write-Host "  .\pattern_forge.ps1 -Sigil -Pattern `"I build systems that generate lasting value`""
    Write-Host "  .\pattern_forge.ps1 -Archetype -Pattern `"I transform problems into solutions`""
    Write-Host "  .\pattern_forge.ps1 -Session"
    Write-Host "  .\pattern_forge.ps1 -Log"
    Write-Host ""
    exit
}

if ($Analyze)  { Invoke-Analysis -PatternText $inputPattern; exit }
if ($Sigil)    { Write-Header "SIGIL COMPRESSION"; Show-SigilDesign -PatternText $inputPattern; exit }
if ($Archetype){ Write-Header "ARCHETYPE ANALYSIS"; Show-ArchetypeAnalysis -PatternText $inputPattern; exit }
if ($Design)   { Invoke-Design -IntentionText $inputPattern; exit }

# Default: analyze
Invoke-Analysis -PatternText $inputPattern
