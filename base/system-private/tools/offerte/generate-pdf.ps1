<#
.SYNOPSIS
  Genereer een PDF van een offerte HTML bestand via Chrome headless.

.DESCRIPTION
  Gebruikt Chrome headless (--no-pdf-header-footer) voor een schone print
  zonder browser chrome. Werkt op Windows met Google Chrome geïnstalleerd.

.PARAMETER HtmlPath
  Pad naar het HTML bestand. Kan relatief of absoluut zijn.

.PARAMETER PdfPath
  Optioneel: pad voor de output PDF. Standaard: zelfde naam als HTML maar .pdf

.EXAMPLE
  .\generate-pdf.ps1 -HtmlPath "C:\projects\quotations\offerte-Klant-2026-04-12.html"

.EXAMPLE
  .\generate-pdf.ps1 "offerte-Klant-2026-04-12.html"

.NOTES
  Chrome print bug: gebruik <div> ipv <li> voor bullet points — anders blauw in PDF.
  Bewezen werkende command: --print-to-pdf-no-header --no-pdf-header-footer
#>

param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$HtmlPath,

    [Parameter(Mandatory=$false)]
    [string]$PdfPath = ""
)

# Resolve absolute paths
$HtmlPath = Resolve-Path $HtmlPath -ErrorAction Stop | Select-Object -ExpandProperty Path

if ($PdfPath -eq "") {
    $PdfPath = [System.IO.Path]::ChangeExtension($HtmlPath, ".pdf")
}

# Find Chrome
$chromePaths = @(
    "C:\Program Files\Google\Chrome\Application\chrome.exe",
    "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
)
$chrome = $chromePaths | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $chrome) {
    Write-Error "Chrome niet gevonden. Installeer Google Chrome of pas `$chromePaths aan."
    exit 1
}

$url = "file:///" + $HtmlPath.Replace("\", "/")
$printArg = "--print-to-pdf=$PdfPath"

Write-Host "Genereren PDF..." -ForegroundColor Cyan
Write-Host "  Input:  $HtmlPath"
Write-Host "  Output: $PdfPath"

& $chrome `
    --headless=new `
    --disable-gpu `
    --no-sandbox `
    --run-all-compositor-stages-before-draw `
    --print-to-pdf-no-header `
    --no-pdf-header-footer `
    $printArg `
    $url

if (Test-Path $PdfPath) {
    $size = (Get-Item $PdfPath).Length
    Write-Host "PDF aangemaakt: $PdfPath ($([math]::Round($size/1KB)) KB)" -ForegroundColor Green
} else {
    Write-Error "PDF niet aangemaakt — controleer Chrome installatie."
    exit 1
}
