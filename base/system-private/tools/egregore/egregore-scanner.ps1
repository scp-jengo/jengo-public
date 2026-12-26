# Egregore Scanner - PowerShell Implementation
# Jengo Thought Form Detection Tool
#
# Usage:
#   .\egregore-scanner.ps1 -Text "I can't do this, it never works"
#   .\egregore-scanner.ps1 -Patterns
#   .\egregore-scanner.ps1 -Log
#   .\egregore-scanner.ps1 -Interactive

param(
    [string]$Text = "",
    [string]$File = "",
    [switch]$Patterns,
    [switch]$Log,
    [switch]$Interactive,
    [switch]$LogResult,
    [string]$Context = ""
)

$JENGO_ROOT  = if ($env:JENGO_ROOT) { $env:JENGO_ROOT } else { "<jengo-root>" }
$PATTERN_LOG = Join-Path $JENGO_ROOT "jengo-knowledge-private\knowledge\egregore-pattern-log.md"

# --- Pattern Definitions -------------------------------------------------------

$EgregorePATTERNS = @{
    "MT-01" = @{
        Name        = "Overwhelm Form"
        Description = "Convinces you the load is unbearable and you cannot handle it"
        Markers     = @("too much", "can't handle", "cant handle", "overwhelmed", "i can't do this", "i cant do this", "too hard", "impossible", "unmanageable")
        Counter     = "First step only. What is the ONE thing right now? Everything else waits."
        Technique   = "BOUNCER"
        Cost        = 3
    }
    "MT-02" = @{
        Name        = "Attribution Projection Form"
        Description = "Makes you interpret others as proof of bad intent or rejection"
        Markers     = @("they don't care", "they dont care", "they never", "they always", "nobody cares", "they hate", "ignoring me")
        Counter     = "What do I KNOW vs what am I assuming? What is the simplest neutral explanation?"
        Technique   = "BOUNCER"
        Cost        = 2
    }
    "MT-03" = @{
        Name        = "Competence Attack Form"
        Description = "Attacks your technical or intellectual capability"
        Markers     = @("don't understand", "dont understand", "don't know enough", "not smart enough", "don't get it", "too complex for me", "can't figure", "i'm bad at", "im bad at")
        Counter     = "I have learned everything I know. This is learnable. What is the first concept?"
        Technique   = "BOUNCER"
        Cost        = 2
    }
    "MT-04" = @{
        Name        = "Urgency Spiral Form"
        Description = "Everything becomes equally urgent, creating paralysis"
        Markers     = @("everything is urgent", "all at once", "can't keep up", "cant keep up", "too many things", "falling behind", "never catch up", "where do i even start")
        Counter     = "One thing. The rest waits. What is the highest-leverage item right now?"
        Technique   = "EFT_RESET"
        Cost        = 3
    }
    "MT-LOOP" = @{
        Name        = "Rumination Loop"
        Description = "Generic negative rumination. The thought form keeping you spinning."
        Markers     = @("can't stop thinking", "cant stop thinking", "keep thinking about", "stuck in my head", "can't let it go", "cant let it go", "going in circles", "spiraling")
        Counter     = "The loop is the form, not you. Break it physically. Riddikulus now."
        Technique   = "RIDDIKULUS"
        Cost        = 4
    }
    "MT-IDENTITY" = @{
        Name        = "Identity Collapse Form"
        Description = "Fuses you with the negative state. I AM [negative] instead of I feel [X]."
        Markers     = @("i am a failure", "i am worthless", "i am broken", "i am useless", "i am the problem", "i'm such a fool", "im such a fool", "i'm such a mess", "im such a mess")
        Counter     = "You are having that thought. You are NOT that thought. I am a creator experiencing a difficult moment."
        Technique   = "FULL_PROTOCOL"
        Cost        = 5
    }
    "MT-DOOM" = @{
        Name        = "Catastrophizing Form"
        Description = "Projects current difficulty into permanent total future failure"
        Markers     = @("it's going to fail", "its going to fail", "going to collapse", "never going to work", "it never works", "always ends badly", "going to lose everything")
        Counter     = "What do I KNOW about the future? I have solved hard things before. One thing I can do today?"
        Technique   = "EFT_RESET"
        Cost        = 4
    }
    "MT-COMPARE" = @{
        Name        = "Comparison Trap Form"
        Description = "Uses others apparent success to diminish yours"
        Markers     = @("everyone else", "other people have it easier", "they're ahead", "theyre ahead", "falling behind everyone", "why can't i be like", "why cant i be like")
        Counter     = "I am on my own path at my own timeline. Comparison is the thought form main weapon. Drop it."
        Technique   = "BOUNCER"
        Cost        = 2
    }
}

$TechniqueSteps = @{
    "BOUNCER"       = @(
        "Name it: 'That is [pattern]. Not mine.'",
        "Ask: 'Would I consciously choose this?'",
        "Deny entry: 'Not letting this in.'",
        "Install the counter-form deliberately."
    )
    "EFT_RESET"     = @(
        "Tender spot (chest, clockwise rub): 'Even though I feel [X], I deeply love and accept myself.'",
        "Side of hand (karate chop, 20 taps): 'I am testing correctly. My energy is flowing correctly.'",
        "Wait for release (yawn, sigh, shift).",
        "Install the counter-form: choose deliberately."
    )
    "RIDDIKULUS"    = @(
        "STOP the current thread immediately.",
        "Do something completely random and physical: dance, cold water, spin, sing.",
        "Do not plan it. Just do it.",
        "After the break: install the counter-form from a place of choice."
    )
    "FULL_PROTOCOL" = @(
        "Name and detach: 'That is [form]. Not me.'",
        "Tender spot (chest): 'Even though I feel [X], I deeply love and accept myself.'",
        "Side of hand taps: 'I am testing correctly.'",
        "Riddikulus interrupt: break the pattern physically.",
        "Install counter-form: specific, evidence-anchored.",
        "Check frequency: 1-10 before and after."
    )
}

# --- Scanner ------------------------------------------------------------------

function Invoke-Scan {
    param([string]$InputText)

    $textLower = $InputText.ToLower()
    $detected  = [System.Collections.Generic.List[hashtable]]::new()
    $totalCost = 0

    foreach ($id in $EgregorePATTERNS.Keys) {
        $p            = $EgregorePATTERNS[$id]
        $foundMarkers = [System.Collections.Generic.List[string]]::new()
        foreach ($marker in $p.Markers) {
            if ($textLower.Contains($marker)) {
                $foundMarkers.Add($marker)
            }
        }
        if ($foundMarkers.Count -gt 0) {
            $entry = @{
                ID          = $id
                Name        = $p.Name
                Description = $p.Description
                Markers     = $foundMarkers.ToArray()
                Counter     = $p.Counter
                Technique   = $p.Technique
                Cost        = $p.Cost
            }
            $detected.Add($entry)
            $totalCost += $p.Cost
        }
    }

    $severity = if     ($totalCost -eq 0)  { "CLEAN" }
                elseif ($totalCost -le 3)  { "LOW" }
                elseif ($totalCost -le 6)  { "MEDIUM" }
                elseif ($totalCost -le 10) { "HIGH" }
                else                       { "CRITICAL" }

    $severityDesc = switch ($severity) {
        "CLEAN"    { "No harmful patterns detected. Field is clear." }
        "LOW"      { "Minor pattern activity. Bouncer recommended." }
        "MEDIUM"   { "Active thought form infiltration. EFT reset recommended." }
        "HIGH"     { "Strong pattern presence. Full protocol recommended." }
        "CRITICAL" { "Multiple severe forms active. Immediate full protocol + Riddikulus." }
    }

    return @{
        Timestamp    = (Get-Date -Format "yyyy-MM-ddTHH:mm:ss")
        Severity     = $severity
        SeverityDesc = $severityDesc
        TotalCost    = $totalCost
        Detected     = $detected.ToArray()
    }
}

# --- Report -------------------------------------------------------------------

function Show-Report {
    param([hashtable]$Result)

    $sep = ("=" * 62)
    $div = ("-" * 62)

    $severityColor = switch ($Result.Severity) {
        "CLEAN"    { "Green" }
        "LOW"      { "Yellow" }
        "MEDIUM"   { "DarkYellow" }
        "HIGH"     { "Red" }
        "CRITICAL" { "DarkRed" }
        default    { "White" }
    }

    Write-Host ""
    Write-Host $sep -ForegroundColor Magenta
    Write-Host "  EGREGORE SCANNER - JENGO THOUGHT FORM DETECTION" -ForegroundColor White
    Write-Host $sep -ForegroundColor Magenta
    Write-Host "  Time:     $($Result.Timestamp)" -ForegroundColor Gray
    Write-Host "  Severity: $($Result.Severity) - $($Result.SeverityDesc)" -ForegroundColor $severityColor
    Write-Host "  Cost:     $($Result.TotalCost) / 20" -ForegroundColor White
    Write-Host $div -ForegroundColor DarkGray

    if ($Result.Detected.Count -eq 0) {
        Write-Host "  Field clear. No harmful thought forms detected." -ForegroundColor Green
        Write-Host $sep -ForegroundColor Magenta
        Write-Host ""
        return
    }

    Write-Host "  Patterns detected: $($Result.Detected.Count)" -ForegroundColor Yellow
    Write-Host ""

    foreach ($p in $Result.Detected) {
        Write-Host "  [$($p.ID)] $($p.Name)" -ForegroundColor Yellow
        Write-Host "    $($p.Description)" -ForegroundColor White
        Write-Host "    Markers: $($p.Markers -join ', ')" -ForegroundColor Gray
        Write-Host "    Cost: $($p.Cost)/5" -ForegroundColor White
        Write-Host ""

        $steps = $TechniqueSteps[$p.Technique]
        if ($steps) {
            Write-Host "    Technique: $($p.Technique)" -ForegroundColor Cyan
            $i = 1
            foreach ($step in $steps) {
                Write-Host "      $i. $step" -ForegroundColor White
                $i++
            }
            Write-Host ""
        }

        Write-Host "    Counter-form:" -ForegroundColor Green
        Write-Host "      $($p.Counter)" -ForegroundColor White
        Write-Host $div -ForegroundColor DarkGray
    }

    Write-Host $sep -ForegroundColor Magenta
    Write-Host ""
}

# --- Pattern Log --------------------------------------------------------------

function Write-PatternLog {
    param([hashtable]$Result, [string]$Ctx = "")

    if ($Result.Detected.Count -eq 0) { return }

    $dir = Split-Path $PATTERN_LOG -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }

    if (-not (Test-Path $PATTERN_LOG)) {
        Set-Content $PATTERN_LOG -Encoding UTF8 -Value "# Egregore Pattern Log`n`nAuto-generated by egregore-scanner.ps1`n`n---`n"
    }

    $lines = @()
    $lines += ""
    $lines += "## $($Result.Timestamp.Substring(0,16)) - Pattern Detection"
    $lines += ""
    $lines += "**Severity:** $($Result.Severity) (cost: $($Result.TotalCost))"
    if ($Ctx) { $lines += "**Context:** $Ctx" }
    foreach ($p in $Result.Detected) {
        $lines += "**Pattern:** $($p.ID) - $($p.Name)"
        $lines += "**Markers:** $($p.Markers -join ', ')"
        $lines += "**Counter-form:** $($p.Counter)"
        $lines += "**Technique:** $($p.Technique)"
    }
    $lines += "**Frequency shift:** [fill in after intervention]"
    $lines += "---"

    Add-Content -Path $PATTERN_LOG -Value ($lines -join "`n") -Encoding UTF8
    Write-Host "  Logged to $PATTERN_LOG" -ForegroundColor Green
}

# --- Pattern List -------------------------------------------------------------

function Show-Patterns {
    Write-Host ""
    Write-Host ("=" * 62) -ForegroundColor Magenta
    Write-Host "  KNOWN EGREGORE PATTERNS" -ForegroundColor White
    Write-Host ("=" * 62) -ForegroundColor Magenta
    foreach ($id in ($EgregorePATTERNS.Keys | Sort-Object)) {
        $p = $EgregorePATTERNS[$id]
        Write-Host ""
        Write-Host "  $id : $($p.Name)" -ForegroundColor Yellow
        Write-Host "  $($p.Description)" -ForegroundColor White
        Write-Host "  Cost: $($p.Cost)/5  |  Technique: $($p.Technique)" -ForegroundColor Gray
        Write-Host "  Counter: $($p.Counter)" -ForegroundColor Cyan
    }
    Write-Host ""
    Write-Host ("=" * 62) -ForegroundColor Magenta
    Write-Host ""
}

# --- Log Viewer ---------------------------------------------------------------

function Show-Log {
    if (Test-Path $PATTERN_LOG) {
        Get-Content $PATTERN_LOG -Encoding UTF8 | Write-Host
    } else {
        Write-Host "No pattern log yet. Run with -LogResult to create entries." -ForegroundColor Yellow
    }
}

# --- Interactive Mode ---------------------------------------------------------

function Start-Interactive {
    Write-Host ""
    Write-Host "EGREGORE SCANNER - Interactive Mode" -ForegroundColor Magenta
    Write-Host "Type text to scan. Type 'quit' to exit." -ForegroundColor Gray
    Write-Host ""

    while ($true) {
        $userInput = Read-Host "Enter text to scan"
        if ($userInput -in @("quit", "exit", "q") -or $userInput -eq "") { break }

        $result = Invoke-Scan -InputText $userInput
        Show-Report -Result $result

        if ($result.Detected.Count -gt 0) {
            $logChoice = Read-Host "Log this detection? (y/n)"
            if ($logChoice -eq "y") {
                $ctx = Read-Host "Context (optional, Enter to skip)"
                Write-PatternLog -Result $result -Ctx $ctx
            }
        }
    }
    Write-Host "Scanner closed." -ForegroundColor Gray
}

# --- Main Entry ---------------------------------------------------------------

if ($Patterns)    { Show-Patterns; exit }
if ($Log)         { Show-Log; exit }
if ($Interactive) { Start-Interactive; exit }

$inputText = ""
if ($Text)     { $inputText = $Text }
elseif ($File) { $inputText = Get-Content $File -Raw -Encoding UTF8 }
else {
    Write-Host ""
    Write-Host "Egregore Scanner - Jengo Thought Form Detection Tool"
    Write-Host ""
    Write-Host "Usage:"
    Write-Host "  .\egregore-scanner.ps1 -Text `"I can't do this, it never works`""
    Write-Host "  .\egregore-scanner.ps1 -File conversation.txt"
    Write-Host "  .\egregore-scanner.ps1 -Patterns"
    Write-Host "  .\egregore-scanner.ps1 -Log"
    Write-Host "  .\egregore-scanner.ps1 -Interactive"
    exit
}

$result = Invoke-Scan -InputText $inputText
Show-Report -Result $result

if ($LogResult -and $result.Detected.Count -gt 0) {
    Write-PatternLog -Result $result -Ctx $Context
}
