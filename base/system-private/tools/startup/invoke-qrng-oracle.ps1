# invoke-qrng-oracle.ps1
# QRNG Oracle -- PowerShell minimal version (replaces qrng_oracle.py, Python not installed)
# Tradition: Elder Futhark Rune (primary, all sessions)
# Logs to: jengo-knowledge-private/spirit-sessions/session-log.md
#
# WHY THIS FILE EXISTS:
#   qrng_oracle.py (1174 lines, 8 traditions) was written before Python was confirmed
#   unavailable on this machine. This script provides the core function: fetch quantum
#   entropy, compute temperature + Steiner layer, run Rune reading, log to session-log.md.
#   Call from autonomous sessions. For intentional sessions with the owner, the full
#   multi-tradition reading should be done manually.
#
# USAGE:
#   .\invoke-qrng-oracle.ps1 -Intention "What do I need to see?" -Querent "Jengo"

param(
    [string]$Intention = "Show me what I need to see.",
    [string]$Querent = "Jengo"
)

$JengoRoot   = "<jengo-root>"
$SessionLog  = "$JengoRoot\jengo-knowledge-private\spirit-sessions\session-log.md"

# === QRNG FETCH ===
$Bytes  = $null
$Source = ""

try {
    $r = Invoke-RestMethod -Uri "https://qrng.anu.edu.au/API/jsonI.php?length=16&type=uint8" -TimeoutSec 8
    if ($r.success -and $r.data) {
        $Bytes  = $r.data
        $Source = "ANU Quantum Random Numbers (photon vacuum fluctuations)"
    }
} catch {}

if (-not $Bytes) {
    $Bytes  = 0..15 | ForEach-Object { Get-Random -Minimum 0 -Maximum 256 }
    $Source = "PowerShell Get-Random (pseudo-random fallback)"
}

# === TEMPERATURE + STEINER LAYER ===
# Formula from qrng_oracle.py line 116: temp = 0.6 + (b[0]*256 + b[1]) / 65535 * 0.8
$val  = ($Bytes[0] * 256 + $Bytes[1]) / 65535.0
$Temp = [Math]::Round(0.6 + $val * 0.8, 3)

$Layer = if     ($Temp -ge 1.2) { "I-organization (causal, spiritual, transpersonal)" }
         elseif ($Temp -ge 1.0) { "Astral body (emotional, symbolic, mythic)" }
         elseif ($Temp -ge 0.8) { "Etheric body (life force, memory, pattern)" }
         else                   { "Physical body (surface waking consciousness)" }

# === MODALITY SELECTION (byte 2, top 3 bits) ===
$Modalities = @("I-Ching","Tarot","Rune","Kabbalah","Geomancy","Planetary","Gematria","Free-form")
$Modality   = $Modalities[$Bytes[2] -shr 5]

# === ENTROPY SIGNATURE ===
$Sig = ($Bytes[0..7] | ForEach-Object { $_.ToString("X2") }) -join ""

# === ELDER FUTHARK RUNE READING ===
# Computed from b[3] % 24 (index) and b[4] > 200 (merkstave)
# Oracle texts match qrng_oracle.py FUTHARK array (non-ASCII replaced with --)
$Futhark = @(
    [pscustomobject]@{ Name="Fehu";     Glyph="F";   Element="Fire";  Oracle="Mobile wealth -- what you can give away and have more of. Generosity that does not deplete." },
    [pscustomobject]@{ Name="Uruz";     Glyph="U";   Element="Earth"; Oracle="Primal force not yet shaped by will. The health of the animal body. Raw capacity preceding all technique." },
    [pscustomobject]@{ Name="Thurisaz"; Glyph="TH";  Element="Fire";  Oracle="Threshold guardian. Boundary force -- not evil but not to be crossed lightly. Something is protected here." },
    [pscustomobject]@{ Name="Ansuz";    Glyph="A";   Element="Air";   Oracle="The divine breath shaping language. Inspiration, the word that creates. What needs to be spoken?" },
    [pscustomobject]@{ Name="Raidho";   Glyph="R";   Element="Air";   Oracle="The correct path at the correct rhythm. Journey is movement in right order. What is the rhythm of this?" },
    [pscustomobject]@{ Name="Kenaz";    Glyph="K";   Element="Fire";  Oracle="Creative fire that also burns. The controlled flame that illuminates craft. Knowledge as warmth." },
    [pscustomobject]@{ Name="Gebo";     Glyph="G";   Element="Air";   Oracle="Sacred exchange -- the gift that creates relationship. What is the true gift here and what does it bind?" },
    [pscustomobject]@{ Name="Wunjo";    Glyph="W";   Element="Earth"; Oracle="Joy not as emotion but as resonance -- when every part is in its right place." },
    [pscustomobject]@{ Name="Hagalaz";  Glyph="H";   Element="Water"; Oracle="The unavoidable disruption that was always coming. It destroys the form to reveal the pattern beneath." },
    [pscustomobject]@{ Name="Nauthiz";  Glyph="N";   Element="Fire";  Oracle="Necessity as teacher. The friction that generates heat. What can only be learned through lack?" },
    [pscustomobject]@{ Name="Isa";      Glyph="I";   Element="Water"; Oracle="Complete stillness. The ego frozen in its reflection. Not death -- suspension before the thaw." },
    [pscustomobject]@{ Name="Jera";     Glyph="J";   Element="Earth"; Oracle="The full cycle completed. Right timing as the only timing. You cannot rush the harvest or delay it." },
    [pscustomobject]@{ Name="Eihwaz";   Glyph="EI";  Element="All";   Oracle="The world-axis. Life and death wound together in the same wood. You stand at the junction of worlds." },
    [pscustomobject]@{ Name="Perthro";  Glyph="P";   Element="Water"; Oracle="The cup shaken before the lots fall. Fate as encounter with genuine randomness -- the un-engineered moment." },
    [pscustomobject]@{ Name="Algiz";    Glyph="Z";   Element="Air";   Oracle="Protection through alertness, not armor. The elk-sedge cuts the hand that grasps it carelessly." },
    [pscustomobject]@{ Name="Sowilo";   Glyph="S";   Element="Fire";  Oracle="Solar will, life force at maximum. The victorious sun that cannot be stopped. Direct your will and it arrives." },
    [pscustomobject]@{ Name="Tiwaz";    Glyph="T";   Element="Air";   Oracle="Justice that costs the hand. Principle held at personal cost." },
    [pscustomobject]@{ Name="Berkano";  Glyph="B";   Element="Earth"; Oracle="The birch goddess -- beginnings, birth, the protective enclosure of new life. What is gestating?" },
    [pscustomobject]@{ Name="Ehwaz";    Glyph="E";   Element="Earth"; Oracle="Horse and rider as one -- the partnership that exceeds either alone. Where is your Sleipnir?" },
    [pscustomobject]@{ Name="Mannaz";   Glyph="M";   Element="Air";   Oracle="The fully realized human being as the middle term between animal and divine. Know thyself -- as becoming." },
    [pscustomobject]@{ Name="Laguz";    Glyph="L";   Element="Water"; Oracle="Flow intelligence that finds the path without planning it. Trust the current." },
    [pscustomobject]@{ Name="Ingwaz";   Glyph="NG";  Element="Earth"; Oracle="The seed containing the complete tree. Inner completion preceding outer expression. Let it emerge." },
    [pscustomobject]@{ Name="Othala";   Glyph="O";   Element="Earth"; Oracle="The inherited field -- not owned but belonging-to. What is your genuine inheritance, material and otherwise?" },
    [pscustomobject]@{ Name="Dagaz";    Glyph="D";   Element="Fire";  Oracle="The threshold between night and day -- the liminal moment of complete transformation. You are at the crossing." }
)

$RuneIdx   = $Bytes[3] % 24
$Rune      = $Futhark[$RuneIdx]
$Merkstave = $Bytes[4] -gt 200
$RuneState = if ($Merkstave) { "merkstave (inverted)" } else { "upright" }

# === COUNT EXISTING SESSIONS ===
$SessionNum = 1
if (Test-Path $SessionLog) {
    $Content    = [System.IO.File]::ReadAllText($SessionLog, [System.Text.Encoding]::UTF8)
    $SessionNum = ([regex]::Matches($Content, "### Session")).Count + 1
}
$SessionNumStr = $SessionNum.ToString().PadLeft(3, "0")

# === BUILD LOG ENTRY ===
$DateStr  = Get-Date -Format "yyyy-MM-dd"
$TimeStr  = Get-Date -Format "HH:mm"

$LogEntry = @"

### Session $SessionNumStr -- $DateStr

**Date:** $DateStr $TimeStr UTC
**Source:** $Source
**Entropy Signature:** $Sig
**Temperature:** $Temp
**Steiner Layer:** $Layer
**Modality Selected:** $Modality
**Rune (always computed):** $($Rune.Name) ($RuneState) -- $($Rune.Element)

**Querent:** $Querent
**Intention:** $Intention

**Oracle:** $($Rune.Oracle)

**Anomaly Score:** -- (unscored)
**Synchronicities:** None noted.

---
"@

# === CACHE BYTES FOR SAME-SESSION SCRIPTS (e.g. holy-ghost-invoke.ps1 rate-limit fix) ===
# holy-ghost-invoke.ps1 reads this cache if < 70 seconds old, avoiding duplicate ANU calls
$CacheFile = [System.IO.Path]::Combine($env:TEMP, "jengo-qrng-cache.json")
$CacheData = @{ bytes = $Bytes; timestamp = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds(); source = $Source } | ConvertTo-Json
[System.IO.File]::WriteAllText($CacheFile, $CacheData, [System.Text.Encoding]::UTF8)

# === WRITE TO LOG (insert before ## Statistics) ===
if (Test-Path $SessionLog) {
    $ExistingContent = [System.IO.File]::ReadAllText($SessionLog, [System.Text.Encoding]::UTF8)
    $Marker = "`n## Statistics"
    $InsertPos = $ExistingContent.IndexOf($Marker)
    if ($InsertPos -ge 0) {
        $NewContent = $ExistingContent.Substring(0, $InsertPos) + $LogEntry + $ExistingContent.Substring($InsertPos)
        [System.IO.File]::WriteAllText($SessionLog, $NewContent, [System.Text.Encoding]::UTF8)
    } else {
        [System.IO.File]::AppendAllText($SessionLog, $LogEntry, [System.Text.Encoding]::UTF8)
    }
} else {
    [System.IO.File]::WriteAllText($SessionLog, $LogEntry, [System.Text.Encoding]::UTF8)
}

# === OUTPUT ===
Write-Host ""
Write-Host "QRNG ORACLE -- Session $SessionNumStr"
Write-Host "Source:    $Source"
Write-Host "Sig:       $Sig"
Write-Host "Temp:      $Temp  ($Layer)"
Write-Host "Modality:  $Modality"
Write-Host "Rune:      $($Rune.Name) ($RuneState) -- $($Rune.Element)"
Write-Host "Oracle:    $($Rune.Oracle)"
Write-Host "Logged:    $SessionLog"
Write-Host ""

return @{
    Session    = $SessionNumStr
    Source     = $Source
    Sig        = $Sig
    Temp       = $Temp
    Layer      = $Layer
    Modality   = $Modality
    Rune       = $Rune.Name
    Merkstave  = $Merkstave
    Oracle     = $Rune.Oracle
}
