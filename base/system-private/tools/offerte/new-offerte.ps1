<#
.SYNOPSIS
  Maak een nieuwe offerte aan vanuit het HTML + MD sjabloon.

.DESCRIPTION
  - Bepaalt automatisch het volgende OFT-nummer
  - Kopieert _template/offerte-template.html en template-nl.md
  - Vult datum, offertenummer en klantnaam in
  - Opent de HTML in de standaard browser
  - Print wat er nog handmatig ingevuld moet worden

.PARAMETER Klant
  Naam van de klant voor bestandsnaam (geen spaties), bijv. "Bakkerij-deVries"

.PARAMETER Datum
  Optioneel. Standaard = vandaag (yyyy-MM-dd)

.EXAMPLE
  .\new-offerte.ps1 -Klant "BakkerijDeVries"
  .\new-offerte.ps1 -Klant "Autogarage-Smit" -Datum "2026-05-01"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$Klant,

    [Parameter(Mandatory=$false)]
    [string]$Datum = (Get-Date -Format "yyyy-MM-dd")
)

$quotationsDir = "C:\projects\quotations"
$templateHtml  = "$quotationsDir\_template\offerte-template.html"
$templateMd    = "$quotationsDir\template-nl.md"
$profileJson   = "$quotationsDir\_profile\the owner-dejong.json"

# --- Validate templates exist ---
if (-not (Test-Path $templateHtml)) {
    Write-Error "Template niet gevonden: $templateHtml"
    exit 1
}

# --- Bepaal volgend OFT-nummer ---
$existing = Get-ChildItem "$quotationsDir\offerte-*.html" -ErrorAction SilentlyContinue
$maxNum = 0
foreach ($f in $existing) {
    if ($f.Name -match "OFT-\d{4}-(\d+)") { # niet van toepassing, gebruik count
    }
}
# Tel alle offerte-*.md bestanden (excl. template)
$count = (Get-ChildItem "$quotationsDir\offerte-*.md" -ErrorAction SilentlyContinue | Where-Object { $_.Name -notlike "*template*" }).Count
$nextNum = $count + 1
$numStr = $nextNum.ToString("D3")
$jaar = $Datum.Substring(0, 4)
$offerteNummer = "OFT-$jaar-$numStr"

# --- Datumformattering voor weergave ---
$datumObj = [datetime]::ParseExact($Datum, "yyyy-MM-dd", $null)
$maanden = @("","januari","februari","maart","april","mei","juni","juli","augustus","september","oktober","november","december")
$datumWeergave = "$($datumObj.Day) $($maanden[$datumObj.Month]) $($datumObj.Year)"

# Geldig tot = +30 dagen
$geldigObj = $datumObj.AddDays(30)
$geldigWeergave = "$($geldigObj.Day) $($maanden[$geldigObj.Month]) $($geldigObj.Year)"
$geldigISO = $geldigObj.ToString("dd-MM-yyyy")

# --- Bestands­namen ---
$slug = $Klant -replace '[^a-zA-Z0-9-]', ''
$baseNaam = "offerte-$slug-$Datum"
$outputHtml = "$quotationsDir\$baseNaam.html"
$outputMd   = "$quotationsDir\$baseNaam.md"

Write-Host ""
Write-Host "=== Jengo Offerte Productie Systeem ===" -ForegroundColor Cyan
Write-Host "  Klant:          $Klant"
Write-Host "  Datum:          $datumWeergave"
Write-Host "  Nummer:         $offerteNummer"
Write-Host "  Geldig tot:     $geldigWeergave"
Write-Host "  Output HTML:    $outputHtml"
Write-Host "  Output MD:      $outputMd"
Write-Host ""

# --- Lees profiel ---
$profile = Get-Content $profileJson | ConvertFrom-Json

# --- Kopieer en vul HTML template in ---
$html = Get-Content $templateHtml -Raw -Encoding UTF8

# Basis substitutie
$html = $html -replace '\[\[OFFERTENUMMER\]\]', $offerteNummer
$html = $html -replace '\[\[DATUM\]\]', $datumWeergave
$html = $html -replace '\[\[GELDIG_TOT\]\]', $geldigWeergave
$html = $html -replace '\[\[GELDIG_TOT_ISO\]\]', $geldigISO
$html = $html -replace '\[\[KLANTNAAM\]\]', $Klant

# Afzender uit profiel
$html = $html -replace '\[\[AFZ_NAAM\]\]', $profile.naam
$html = $html -replace '\[\[AFZ_TAGLINE\]\]', $profile.tagline
$html = $html -replace '\[\[AFZ_ADRES\]\]', $profile.adres
$html = $html -replace '\[\[AFZ_POSTCODE\]\]', $profile.postcode
$html = $html -replace '\[\[AFZ_STAD\]\]', $profile.stad
$html = $html -replace '\[\[AFZ_TEL\]\]', $profile.telefoon
$html = $html -replace '\[\[AFZ_EMAIL\]\]', $profile.email
$html = $html -replace '\[\[AFZ_KVK\]\]', $profile.kvk
$html = $html -replace '\[\[AFZ_BTW\]\]', $profile.btw
$html = $html -replace '\[\[AFZ_IBAN\]\]', $profile.iban

$html | Set-Content $outputHtml -Encoding UTF8

# --- Kopieer MD template ---
if (Test-Path $templateMd) {
    $md = Get-Content $templateMd -Raw -Encoding UTF8
    $md = $md -replace '\[OFFERTENUMMER\]', $offerteNummer
    $md | Set-Content $outputMd -Encoding UTF8
}

Write-Host "Bestanden aangemaakt:" -ForegroundColor Green
Write-Host "  $outputHtml"
Write-Host "  $outputMd"
Write-Host ""

# --- Checklist: wat nog in te vullen ---
Write-Host "=== NOG IN TE VULLEN ===" -ForegroundColor Yellow
Write-Host "  HTML/MD bewerken:"
Write-Host "   [ ] Klantgegevens (adres, contactpersoon, e-mail, website)"
Write-Host "   [ ] Aanhef (persoonlijke intro)"
Write-Host "   [ ] Diensten & tarieven tabel"
Write-Host "   [ ] Eenmalige startkosten"
Write-Host "   [ ] Pakket 1/2/3 (naam, prijs, inhoud)"
Write-Host "   [ ] Pakketvergelijking tabel"
Write-Host "   [ ] Optionele uitbreidingen"
Write-Host "   [ ] Afsluiting (persoonlijk)"

if ($profile.kvk -like "*[*") {
    Write-Host ""
    Write-Host "  Profiel ($profileJson):" -ForegroundColor Red
    Write-Host "   [ ] the owner's echte adres, KvK, BTW, IBAN, telefoon, e-mail invullen!"
}

Write-Host ""
Write-Host "  PDF genereren na invullen:"
Write-Host "   .\generate-pdf.ps1 '$outputHtml'"
Write-Host ""

# Open in browser
Start-Process $outputHtml
