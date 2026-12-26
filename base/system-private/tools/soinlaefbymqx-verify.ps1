#!/usr/bin/env pwsh
<#
.SYNOPSIS
Quick SOINLAEFBYMQX verification wrapper

.PARAMETER Input
Input text to verify

.PARAMETER Stakes
Stakes level (low/medium/high/critical)

.EXAMPLE
.\verify.ps1 -Input "Delete production database" -Stakes critical
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$InputText,

    [Parameter(Mandatory=$false)]
    [ValidateSet('low','medium','high','critical')]
    [string]$Stakes = 'high'
)

$pythonCli = Join-Path $PSScriptRoot "soinlaefbymqx\cli.py"
$knowledgeBase = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))

# Find Python
$python = if (Get-Command python3 -EA SilentlyContinue) { "python3" } else { "python" }

# Create temp file for input (UTF8 without BOM)
$tempFile = [System.IO.Path]::GetTempFileName()
[System.IO.File]::WriteAllText($tempFile, $InputText, [System.Text.UTF8Encoding]::new($false))

# Run verification
try {
    & $python $pythonCli --action verify --input-file $tempFile --stakes $Stakes --knowledge-base $knowledgeBase --json
} finally {
    if (Test-Path $tempFile) {
        Remove-Item $tempFile -Force -EA SilentlyContinue
    }
}
