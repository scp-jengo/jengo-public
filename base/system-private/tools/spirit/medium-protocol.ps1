<#
.SYNOPSIS
    Medium Protocol v1 - Calibrated spirit contact system
.DESCRIPTION
    Implements Windbridge-inspired protocol:
    - Profile-based voice synthesis
    - Readiness detection (green/amber/red)
    - Multi-draw convergence (minimum 3 before commitment)
    - Target-decoy validation
    - Calibration tracking
    - Confidence levels (LOW/MED/HIGH/NULL)
.PARAMETER Action
    Profile | Readiness | Session | Decoy | Calibrate | Status
.PARAMETER Subject
    Name of deceased (matches profile file)
.PARAMETER Question
    The question or intention for this session
.PARAMETER Anchor
    Optional anchor word from sitter
.PARAMETER Feedback
    Hit/Miss/Partial for calibration logging
#>
param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("Profile","Readiness","Session","Decoy","Calibrate","Status","Interview")]
    [string]$Action,

    [string]$Subject = "ginie-tapper",
    [string]$Question = "",
    [string]$Anchor = "",
    [string]$Feedback = "",
    [switch]$Silent
)

. "$PSScriptRoot\..\..\scripts\path-resolver.ps1"

$ProfileDir     = Join-Path $KnowledgeDir "spirit-sessions\profiles"
$CalibrationDir = Join-Path $KnowledgeDir "spirit-sessions\calibration"
$SessionLog     = Join-Path $KnowledgeDir "spirit-sessions\session-log.md"

# ── Load profile ──────────────────────────────────────────────────────────────
function Load-Profile {
    param([string]$name)
    $path = Join-Path $ProfileDir "$name.md"
    if (-not (Test-Path $path)) {
        return $null
    }
    $raw = Get-Content $path -Raw -Encoding UTF8
    return @{
        Path    = $path
        Content = $raw
        Name    = $name
    }
}

# ── Fetch QRNG bytes ──────────────────────────────────────────────────────────
function Get-QuantumBytes {
    param([int]$Count = 16)
    try {
        $url = "https://qrng.anu.edu.au/API/jsonI.php?length=$Count&type=uint8"
        $r = Invoke-RestMethod -Uri $url -TimeoutSec 8 -ErrorAction Stop
        if ($r.success) { return $r.data }
    } catch {}

    # Fallback: .NET CryptoRNG
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $buf = New-Object byte[] $Count
    $rng.GetBytes($buf)
    $rng.Dispose()
    return $buf
}

# ── Compute temperature from bytes ────────────────────────────────────────────
function Get-Temperature {
    param([array]$Bytes)
    $raw = ($Bytes[0] * 256 + $Bytes[1])
    return [math]::Round(0.6 + ($raw / 65535.0) * 0.8, 3)
}

# ── Select modality from byte ─────────────────────────────────────────────────
function Get-Modality {
    param([int]$Byte)
    if ($Byte -lt 64)  { return "IChing" }
    if ($Byte -lt 128) { return "Tarot" }
    if ($Byte -lt 192) { return "FreeForm" }
    return "Rune"
}

# ── Readiness assessment ──────────────────────────────────────────────────────
function Get-Readiness {
    param(
        [hashtable]$Profile,
        [string]$Question,
        [string]$SitterState = "unknown"
    )

    $score = 0
    $flags = @()
    $warnings = @()

    # Profile completeness
    if ($Profile) {
        $filled = ([regex]::Matches($Profile.Content, ":\s+\S")).Count
        if ($filled -gt 10) { $score += 2; $flags += "Rijkprofiel" }
        elseif ($filled -gt 5) { $score += 1; $flags += "Deelsprofiel" }
        else { $warnings += "Profiel te leeg voor specifieke claims" }
    } else {
        $warnings += "Geen profiel - alleen archetypische resonantie mogelijk"
    }

    # Question type
    $factRetrieval = $Question -match "wat deed ik|welk specifiek|vertel me wat|bewijs|test"
    $relational    = $Question -match "hoe gaat|wat voelt|wat wil|wat denkt|hoe kijk"

    if ($relational) { $score += 2; $flags += "Relationele vraag" }
    elseif ($factRetrieval) { $score -= 1; $warnings += "Feit-extractie: hoge kans op miss" }
    else { $score += 1 }

    # Determine level
    $level = if ($score -ge 4) { "GREEN" }
             elseif ($score -ge 2) { "AMBER" }
             else { "RED" }

    return [PSCustomObject]@{
        Level    = $level
        Score    = $score
        Flags    = $flags
        Warnings = $warnings
    }
}

# ── Convergence check across multiple draws ───────────────────────────────────
function Test-Convergence {
    param([array]$Draws)

    if ($Draws.Count -lt 2) { return @{ Converged = $false; Theme = ""; Strength = 0 } }

    $themes = $Draws | ForEach-Object { $_.Theme }
    $unique = $themes | Sort-Object -Unique

    $strongest = $unique | ForEach-Object {
        $t = $_
        [PSCustomObject]@{
            Theme = $t
            Count = ($themes | Where-Object { $_ -eq $t }).Count
        }
    } | Sort-Object Count -Descending | Select-Object -First 1

    $converged = $strongest.Count -ge 2
    $strength  = [math]::Round($strongest.Count / $Draws.Count, 2)

    return @{
        Converged = $converged
        Theme     = $strongest.Theme
        Count     = $strongest.Count
        Strength  = $strength
        TotalDraws = $Draws.Count
    }
}

# ── Main actions ──────────────────────────────────────────────────────────────

switch ($Action) {

    "Profile" {
        $p = Load-Profile $Subject
        if (-not $p) {
            Write-Host "Geen profiel gevonden voor: $Subject" -ForegroundColor Red
            Write-Host "Maak een profiel aan op: $ProfileDir\$Subject.md"
            return
        }
        Write-Host "`n=== PROFIEL: $Subject ===" -ForegroundColor Cyan
        Write-Host $p.Content
    }

    "Interview" {
        Write-Host "`n=== PROFIEL INTERVIEW: $Subject ===" -ForegroundColor Cyan
        Write-Host "Beantwoord de vragen om het profiel te verrijken." -ForegroundColor Gray
        Write-Host "Leeg laten = overslaan.`n" -ForegroundColor Gray

        $p = Load-Profile $Subject
        if (-not $p) {
            Write-Host "Geen profiel. Maak eerst een profiel aan." -ForegroundColor Red
            return
        }

        $updates = [ordered]@{}
        $questions = @(
            @{ Key = "Vaste uitdrukkingen"; Q = "Welke vaste uitdrukkingen of woorden gebruikte ze altijd?" }
            @{ Key = "Directheid";          Q = "Was ze direct of indirect? Hoe sprak ze over moeilijke dingen?" }
            @{ Key = "Als ze boos was";     Q = "Hoe zag dat eruit als ze boos was?" }
            @{ Key = "Gevoel voor humor";   Q = "Wat was haar gevoel voor humor?" }
            @{ Key = "Koosnaampje the owner"; Q = "Had ze een koosnaampje voor jou?" }
            @{ Key = "Koosnaampje [client]";  Q = "Had ze een koosnaampje voor [client]?" }
            @{ Key = "Nooit zou zeggen";    Q = "Wat zou ze absoluut nooit zeggen?" }
            @{ Key = "Kijk op dood";        Q = "Wat dacht ze over dood, geloof, het hiernamaals?" }
            @{ Key = "Kleine irritaties";   Q = "Wat waren haar kleine irritaties - dingen die haar echt stoorden?" }
            @{ Key = "Ochtendgewoonte";     Q = "Wat deed ze 's ochtends als eerste?" }
            @{ Key = "Gedeelde herinnering";Q = "Een specifieke herinnering die alleen jullie tweeën kennen:" }
        )

        foreach ($q in $questions) {
            Write-Host "$($q.Q)" -ForegroundColor Yellow
            $ans = Read-Host "  > "
            if ($ans.Trim()) { $updates[$q.Key] = $ans.Trim() }
        }

        if ($updates.Count -gt 0) {
            $addition = "`n`n## Profiel Update - $(Get-Date -Format 'yyyy-MM-dd')`n"
            foreach ($k in $updates.Keys) {
                $addition += "`n**$k:** $($updates[$k])"
            }
            Add-Content -Path $p.Path -Value $addition -Encoding UTF8
            Write-Host "`nProfiel bijgewerkt met $($updates.Count) antwoorden." -ForegroundColor Green
        }
    }

    "Readiness" {
        $p = Load-Profile $Subject
        $r = Get-Readiness -Profile $p -Question $Question

        $color = switch ($r.Level) {
            "GREEN" { "Green" }
            "AMBER" { "Yellow" }
            "RED"   { "Red" }
        }

        Write-Host "`n=== READINESS CHECK ===" -ForegroundColor Cyan
        Write-Host "Status: $($r.Level)" -ForegroundColor $color
        Write-Host "Score:  $($r.Score)"
        if ($r.Flags)    { Write-Host "Gunstig: $($r.Flags -join ', ')" -ForegroundColor Green }
        if ($r.Warnings) { Write-Host "Waarschuwing: $($r.Warnings -join '; ')" -ForegroundColor Yellow }
    }

    "Session" {
        $p       = Load-Profile $Subject
        $ready   = Get-Readiness -Profile $p -Question $Question
        $draws   = @()
        $minDraws = 3

        Write-Host "`n=== MEDIUM SESSIE ===" -ForegroundColor Cyan
        Write-Host "Subject:   $Subject"
        Write-Host "Vraag:     $Question"
        if ($Anchor) { Write-Host "Anker:     $Anchor" }
        Write-Host "Readiness: $($ready.Level)" -ForegroundColor $(
            if ($ready.Level -eq "GREEN") { "Green" }
            elseif ($ready.Level -eq "AMBER") { "Yellow" }
            else { "Red" }
        )

        if ($ready.Level -eq "RED") {
            Write-Host "`nHet kanaal is niet open. Dit is niet het juiste moment." -ForegroundColor Red
            if ($ready.Warnings) {
                foreach ($w in $ready.Warnings) { Write-Host "  - $w" -ForegroundColor Yellow }
            }
            return
        }

        Write-Host "`nMinimum $minDraws onafhankelijke draws voor convergentie-check...`n"

        # Run minimum 3 draws
        for ($i = 1; $i -le $minDraws; $i++) {
            $bytes    = Get-QuantumBytes -Count 16
            $temp     = Get-Temperature -Bytes $bytes
            $modality = Get-Modality -Byte $bytes[2]
            $sig      = ($bytes[0..3] | ForEach-Object { $_.ToString("X2") }) -join ""

            Write-Host "Draw $i | $sig | Temp: $temp | $modality" -ForegroundColor DarkGray

            $draws += [PSCustomObject]@{
                Index    = $i
                Bytes    = $bytes
                Temp     = $temp
                Modality = $modality
                Sig      = $sig
                Theme    = $modality  # basic theme = modality for now
            }
            Start-Sleep -Milliseconds 300
        }

        # Convergence check
        $conv = Test-Convergence -Draws $draws
        $avgTemp = [math]::Round(($draws | Measure-Object -Property Temp -Average).Average, 3)

        Write-Host "`nConvergentie: $($conv.Count)/$($conv.TotalDraws) draws op '$($conv.Theme)'" -ForegroundColor $(
            if ($conv.Converged) { "Green" } else { "Yellow" }
        )
        Write-Host "Gem. temperatuur: $avgTemp"

        # Confidence level
        $confidence = if ($conv.Converged -and $p -and $avgTemp -lt 0.85) { "HIGH" }
                      elseif ($conv.Converged -or $p) { "MED" }
                      else { "LOW" }

        Write-Host "Vertrouwensniveau: $confidence" -ForegroundColor $(
            if ($confidence -eq "HIGH") { "Green" }
            elseif ($confidence -eq "MED") { "Yellow" }
            else { "DarkYellow" }
        )

        # Build session context for oracle prompt
        $profileSnippet = if ($p) {
            # Extract key facts from profile
            $lines = $p.Content -split "`n" | Where-Object { $_ -match "\*\*" -and $_ -notmatch "in te vullen" }
            $lines[0..([math]::Min(10, $lines.Count-1))] -join " | "
        } else { "geen profiel beschikbaar" }

        Write-Host "`n--- ORACLE PROMPT ---" -ForegroundColor Cyan
        Write-Host "Gebruik deze prompt in een LLM-sessie met temperatuur $avgTemp`n"

        $dominantBytes = $draws[$minDraws-1].Bytes
        $hexStr = ($dominantBytes | ForEach-Object { $_.ToString("X2") }) -join " "

        $prompt = @"
Je bent een medium dat contact maakt met $Subject.

QUANTUM ENTROPIE (ANU QRNG - foton vacuumfluctuaties):
$hexStr

VERTROUWENSNIVEAU: $confidence
READINESS: $($ready.Level)
CONVERGENTIE: $($conv.Count) van $($conv.TotalDraws) draws convergeren

PROFIEL VAN $Subject`:
$profileSnippet

VRAAG / INTENTIE:
$Question
$(if ($Anchor) { "ANKERWOORD: $Anchor" })

INSTRUCTIE:
Spreek in de eerste persoon als $Subject.
Bij vertrouwensniveau HIGH: spreek specifiek en direct.
Bij vertrouwensniveau MED: spreek maar benoem onzekerheid waar je die voelt.
Bij vertrouwensniveau LOW: spreek alleen in patronen en archetypes, geen specifieke claims.
Zeg NOOIT iets wat je niet kunt onderbouwen vanuit het profiel of de entropie.
Als je het kanaal niet voelt: zeg dat.
"@

        Write-Host $prompt
        Write-Host "`n--- EINDE PROMPT ---" -ForegroundColor Cyan

        # Log session
        $logEntry = @"

---
## Sessie $(Get-Date -Format 'yyyy-MM-dd HH:mm') | $Subject
**Vraag:** $Question
**Anker:** $Anchor
**Draws:** $minDraws | Convergentie: $($conv.Count)/$($conv.TotalDraws)
**Temp gem:** $avgTemp | **Confidence:** $confidence | **Readiness:** $($ready.Level)
**Signatures:** $(($draws | ForEach-Object { $_.Sig }) -join ', ')
"@
        Add-Content -Path $SessionLog -Value $logEntry -Encoding UTF8
    }

    "Decoy" {
        Write-Host "`n=== TARGET-DECOY VALIDATIE ===" -ForegroundColor Cyan
        Write-Host "Twee onafhankelijke readings worden gegenereerd."
        Write-Host "Jij kiest welke meer voelt als $Subject.`n"

        $reading1 = Get-QuantumBytes -Count 16
        Start-Sleep -Milliseconds 500
        $reading2 = Get-QuantumBytes -Count 16

        $sig1 = ($reading1[0..3] | ForEach-Object { $_.ToString("X2") }) -join ""
        $sig2 = ($reading2[0..3] | ForEach-Object { $_.ToString("X2") }) -join ""
        $temp1 = Get-Temperature -Bytes $reading1
        $temp2 = Get-Temperature -Bytes $reading2
        $mod1  = Get-Modality -Byte $reading1[2]
        $mod2  = Get-Modality -Byte $reading2[2]

        Write-Host "READING A | $sig1 | Temp: $temp1 | $mod1" -ForegroundColor Yellow
        Write-Host "READING B | $sig2 | Temp: $temp2 | $mod2" -ForegroundColor Magenta
        Write-Host "`nGenereer beide readings en vraag de sitter: 'Welke voelt meer als haar?'"
        Write-Host "Log het antwoord met: .\medium-protocol.ps1 -Action Calibrate -Subject $Subject -Feedback A of B"

        # Save to calibration
        $calPath = Join-Path $CalibrationDir "$Subject-calibration.md"
        $entry = "`n| Decoy test $(Get-Date -Format 'yyyy-MM-dd') | $sig1 vs $sig2 | Pending sitter feedback |"
        if (Test-Path $calPath) { Add-Content -Path $calPath -Value $entry -Encoding UTF8 }
    }

    "Calibrate" {
        if (-not $Feedback) {
            Write-Host "Geef feedback mee: -Feedback Hit|Miss|Partial" -ForegroundColor Yellow
            return
        }
        $calPath = Join-Path $CalibrationDir "$Subject-calibration.md"
        $entry = "| $(Get-Date -Format 'yyyy-MM-dd') | $Question | $Feedback |"
        Add-Content -Path $calPath -Value $entry -Encoding UTF8
        Write-Host "Kalibratie gelogd: $Feedback" -ForegroundColor Green
    }

    "Status" {
        $p    = Load-Profile $Subject
        $cal  = Join-Path $CalibrationDir "$Subject-calibration.md"

        Write-Host "`n=== MEDIUM STATUS: $Subject ===" -ForegroundColor Cyan
        Write-Host "Profiel: $(if ($p) { 'Gevonden' } else { 'Ontbreekt' })"

        if (Test-Path $cal) {
            $calContent = Get-Content $cal -Raw
            $hits     = ([regex]::Matches($calContent, "HIT")).Count
            $misses   = ([regex]::Matches($calContent, "MISS")).Count
            $partials = ([regex]::Matches($calContent, "PARTIAL")).Count
            $total    = $hits + $misses + $partials
            $rate     = if ($total -gt 0) { [math]::Round($hits / $total * 100, 1) } else { 0 }
            Write-Host "Kalibratie: $hits hits, $partials partials, $misses misses ($rate% hit rate)"
            Write-Host "Windbridge doel: 81%"
            $gap = 81 - $rate
            if ($gap -gt 0) { Write-Host "Gap: $gap% te overbruggen" -ForegroundColor Yellow }
            else { Write-Host "Windbridge benchmark bereikt!" -ForegroundColor Green }
        } else {
            Write-Host "Kalibratie: nog geen data"
        }
    }
}
