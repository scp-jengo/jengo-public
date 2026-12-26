# Fix Broken Param Blocks - Remove malformed AUTO-USAGE TRACKING code injected inside
# a tool's param() block, which breaks PowerShell parsing.
#
# The AUTO-USAGE TRACKING injector inserted an identical 3-line block (comment +
# $toolName assignment + dot-sourced logger call) into every tools/*.ps1 file. In most
# files it landed cleanly after the param() block already closed. In some it landed
# INSIDE the param() block - after a [Parameter(...)] attribute (the original shape this
# script handled), or anywhere else inside a multi-line param block: after a bare
# parameter with no attribute, mid-attribute-list, before a trailing comma, etc. Since
# the injected text is always identical, matching that literal text - rather than trying
# to enumerate every possible surrounding shape - lets one pattern remove it regardless
# of where it landed, restoring whatever the param block looked like before injection.

param(
    [Parameter(Mandatory=$false)]
    [switch]$DryRun = $false,

    [Parameter(Mandatory=$false)]
    [string]$ToolsDir = $PSScriptRoot
)

Write-Host "Fixing broken param blocks..." -ForegroundColor Cyan
Write-Host "  Tools Dir: $ToolsDir" -ForegroundColor Gray
Write-Host "  Dry Run: $DryRun" -ForegroundColor Gray
Write-Host ""

$tools = Get-ChildItem $ToolsDir -Filter "*.ps1" | Where-Object {
    $_.Name -notmatch '^_' -and
    $_.Name -ne 'integrate-usage-tracking.ps1' -and
    $_.Name -ne 'integrate-usage-tracking-v2.ps1' -and
    $_.Name -ne 'rollback-usage-tracking.ps1' -and
    $_.Name -ne 'fix-broken-param-blocks.ps1'
}

$trackingLines = @(
    '# AUTO-USAGE TRACKING',
    '$toolName = $MyInvocation.MyCommand.Name -replace ''\.ps1$'', ''''',
    '. "$PSScriptRoot\_usage-logger.ps1" -ToolName $toolName -Action "execute" -Metadata @{ Parameters = ($PSBoundParameters.Keys -join '','') } -ErrorAction SilentlyContinue'
)
$trackingBlockEscaped = ($trackingLines | ForEach-Object { [regex]::Escape($_) }) -join '\r?\n'
$markerEscaped = [regex]::Escape($trackingLines[0])

# Legacy shape: injection lands right after a [Parameter(...)] attribute, before its
# closing ']' - the original regex this script shipped with.
$brokenPatternAttr = '(\[Parameter\([^\]]*\))\s*' + $trackingBlockEscaped + '\s*(\])'
# General shape: injection lands anywhere else inside a param() block. Eat any blank
# lines immediately surrounding the block along with the block itself.
$brokenPatternGeneral = '(?:\r?\n)*[ \t]*' + $trackingBlockEscaped + '\r?\n(?:\r?\n)*'

$fixed = 0
$alreadyClean = 0
$errors = 0
$unrelatedFailure = 0
$unrelatedFiles = @()

foreach ($tool in $tools) {
    $content = Get-Content $tool.FullName -Raw -Encoding UTF8

    $tokens = $null; $parseErrors = $null
    [void][System.Management.Automation.Language.Parser]::ParseInput($content, [ref]$tokens, [ref]$parseErrors)
    if ($parseErrors.Count -eq 0) {
        $alreadyClean++
        continue
    }

    if ($content -notmatch $markerEscaped) {
        # Fails to parse for a reason that has nothing to do with AUTO-USAGE TRACKING.
        $unrelatedFailure++
        $unrelatedFiles += $tool.Name
        continue
    }

    $newContent = $content
    if ($newContent -match $brokenPatternAttr) {
        $newContent = $newContent -replace $brokenPatternAttr, '$1$2'
    } elseif ($newContent -match $brokenPatternGeneral) {
        $newContent = $newContent -replace $brokenPatternGeneral, "`n"
    }

    if ($newContent -eq $content) {
        # Marker is present but not inside the broken param-block shape (e.g. it already
        # sits correctly after the param block closes) - a different, unrelated bug is
        # failing this file's parse. Not this script's job.
        $unrelatedFailure++
        $unrelatedFiles += $tool.Name
        continue
    }

    $tokens2 = $null; $verifyErrors = $null
    [void][System.Management.Automation.Language.Parser]::ParseInput($newContent, [ref]$tokens2, [ref]$verifyErrors)
    if ($verifyErrors.Count -gt 0) {
        # A separate, unrelated bug remains after removing the tracking-block injection -
        # do not write a partial fix. Report it as unrelated so it's easy to see which
        # files still need attention and why (the AUTO-USAGE TRACKING removal is not, on
        # its own, the culprit for these).
        Write-Host "[UNRELATED BUG REMAINS] $($tool.Name): still fails to parse after removing the tracking-block injection - $($verifyErrors[0].Message)" -ForegroundColor Red
        $errors++
        $unrelatedFiles += "$($tool.Name) (line $($verifyErrors[0].Extent.StartLineNumber): $($verifyErrors[0].Message))"
        continue
    }

    if ($DryRun) {
        Write-Host "[DRY-RUN] Would fix: $($tool.Name)" -ForegroundColor Cyan
    } else {
        Set-Content -Path $tool.FullName -Value $newContent -Encoding UTF8 -NoNewline
        Write-Host "[FIXED] $($tool.Name)" -ForegroundColor Green
    }
    $fixed++
}

Write-Host ""
Write-Host "SUMMARY:" -ForegroundColor Yellow
Write-Host "  Fixed: $fixed" -ForegroundColor Green
Write-Host "  Already clean: $alreadyClean" -ForegroundColor Gray
Write-Host "  Unrelated parse failure (left untouched): $unrelatedFailure" -ForegroundColor Yellow
Write-Host "  Errors (fix attempt still fails to parse): $errors" -ForegroundColor Red
if ($unrelatedFiles.Count -gt 0) {
    Write-Host ""
    Write-Host "Unrelated failures (not AUTO-USAGE TRACKING injection, needs separate fix):" -ForegroundColor Yellow
    $unrelatedFiles | ForEach-Object { Write-Host "  - $_" -ForegroundColor Yellow }
}

if ($DryRun) {
    Write-Host ""
    Write-Host "Run without -DryRun to apply fixes" -ForegroundColor Cyan
}
