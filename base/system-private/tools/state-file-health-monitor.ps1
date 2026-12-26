<#
.SYNOPSIS
    State File Health Monitor - Prevents crashes from unbounded file growth
.DESCRIPTION
    Scans all state files in agentidentity/state/ directory
    Detects bloat patterns: unbounded growth, decorative accumulation, backup pile-up
    Implements Patterns 157-159 from 2026-03-21 bloat cleanup
.NOTES
    Created: 2026-03-22
    Author: Jengo (Autonomous System Builder)
    Prevents: Crashes from state file bloat (Pattern 157-159)
#>

param(
    [switch]$AutoRotate,     # Automatically rotate files >500KiB
    [switch]$Report,         # Generate report only (no actions)
    [switch]$Verbose
)

$ErrorActionPreference = "Stop"

# Path resolver for legacy C:\scripts paths
function Resolve-JengoPath {
    param([string]$LegacyPath)
    & "$PSScriptRoot\resolve-jengo-path.ps1" -LegacyPath $LegacyPath
}

$StateDir = "$(Resolve-JengoPath "agentidentity/state")"
$ArchiveDir = "$StateDir\archive-$(Get-Date -Format 'yyyy-MM-dd-HHmm')"

# Thresholds (from 2026-03-21 recommendations)
$WARNING_SIZE_KB = 300
$CRITICAL_SIZE_KB = 500
$MAX_BACKUPS = 3
$DECORATIVE_AGE_DAYS = 14  # No modification in 2 weeks = potentially decorative

function Get-FileAgeHours {
    param([string]$Path)
    $file = Get-Item $Path -ErrorAction SilentlyContinue
    if (-not $file) { return 0 }
    return [math]::Round(((Get-Date) - $file.LastWriteTime).TotalHours, 1)
}

function Get-FileSizeKB {
    param([string]$Path)
    $file = Get-Item $Path -ErrorAction SilentlyContinue
    if (-not $file) { return 0 }
    return [math]::Round($file.Length / 1KB, 1)
}

function Get-GrowthRate {
    param([string]$FilePath)

    # Check git history for growth pattern
    $gitLog = git -C C:\scripts log --all --pretty=format:"%h %ai" --name-only -- "agentidentity/state/$($FilePath | Split-Path -Leaf)" 2>$null
    if (-not $gitLog) { return "unknown" }

    $commits = ($gitLog | Measure-Object -Line).Lines
    if ($commits -gt 10) { return "high-churn" }
    if ($commits -gt 5) { return "moderate" }
    return "stable"
}

# Scan all state files
Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  STATE FILE HEALTH MONITOR" -ForegroundColor Cyan
Write-Host "  Pattern 157-159: Bloat Detection & Prevention" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

$stateFiles = Get-ChildItem "$StateDir\*.json", "$StateDir\*.yaml", "$StateDir\*.jsonl" -ErrorAction SilentlyContinue
$totalSizeMB = [math]::Round(($stateFiles | Measure-Object -Property Length -Sum).Sum / 1MB, 2)

Write-Host "Total State Files: $($stateFiles.Count)" -ForegroundColor White
Write-Host "Total Size: $totalSizeMB MB" -ForegroundColor White
Write-Host ""

# Health Analysis
$critical = @()
$warning = @()
$decorative = @()
$backups = @()
$healthy = @()

foreach ($file in $stateFiles) {
    $sizeKiB = Get-FileSizeKB $file.FullName
    $ageHours = Get-FileAgeHours $file.FullName
    $growthRate = Get-GrowthRate $file.FullName
    $isBackup = $file.Name -match '\.(backup|bak|old)'

    $status = @{
        Name = $file.Name
        SizeKB = $sizeKiB
        AgeHours = $ageHours
        GrowthRate = $growthRate
        IsBackup = $isBackup
        Path = $file.FullName
    }

    # Classify
    if ($isBackup) {
        $backups += $status
    }
    elseif ($sizeKiB -gt $CRITICAL_SIZE_KiB) {
        $critical += $status
    }
    elseif ($sizeKiB -gt $WARNING_SIZE_KiB) {
        $warning += $status
    }
    elseif ($ageHours -gt ($DECORATIVE_AGE_DAYS * 24) -and $sizeKiB -gt 100) {
        $decorative += $status
    }
    else {
        $healthy += $status
    }
}

# Report
Write-Host "🚨 CRITICAL (>$CRITICAL_SIZE_KiB KiB - Crash Risk):" -ForegroundColor Red
if ($critical.Count -eq 0) {
    Write-Host "  ✅ None" -ForegroundColor Green
} else {
    foreach ($item in ($critical | Sort-Object -Property SizeKiB -Descending)) {
        Write-Host "  ⚠️  $($item.Name): $($item.SizeKiB) KiB (age: $($item.AgeHours)h, growth: $($item.GrowthRate))" -ForegroundColor Red
    }
}
Write-Host ""

Write-Host "⚠️  WARNING (>$WARNING_SIZE_KiB KiB):" -ForegroundColor Yellow
if ($warning.Count -eq 0) {
    Write-Host "  ✅ None" -ForegroundColor Green
} else {
    foreach ($item in ($warning | Sort-Object -Property SizeKiB -Descending)) {
        Write-Host "  ⚠️  $($item.Name): $($item.SizeKiB) KiB (age: $($item.AgeHours)h)" -ForegroundColor Yellow
    }
}
Write-Host ""

Write-Host "🗑️  DECORATIVE (>$DECORATIVE_AGE_DAYS days old, >100KiB):" -ForegroundColor Magenta
if ($decorative.Count -eq 0) {
    Write-Host "  ✅ None" -ForegroundColor Green
} else {
    foreach ($item in ($decorative | Sort-Object -Property AgeHours -Descending)) {
        $ageDays = [math]::Round($item.AgeHours / 24, 1)
        Write-Host "  🗑️  $($item.Name): $($item.SizeKiB) KiB (age: $ageDays days)" -ForegroundColor Magenta
    }
}
Write-Host ""

Write-Host "💾 BACKUPS:" -ForegroundColor Gray
if ($backups.Count -eq 0) {
    Write-Host "  ✅ None" -ForegroundColor Green
} else {
    $backupCount = $backups.Count
    $backupSizeMB = [math]::Round(($backups | Measure-Object -Property SizeKiB -Sum).Sum / 1024, 2)
    Write-Host "  📦 $backupCount files, $backupSizeMB MB total" -ForegroundColor Gray
    if ($backupCount -gt $MAX_BACKUPS) {
        Write-Host "  ⚠️  Exceeds max backups ($MAX_BACKUPS) - cleanup recommended" -ForegroundColor Yellow
    }
}
Write-Host ""

Write-Host "✅ HEALTHY:" -ForegroundColor Green
Write-Host "  ✅ $($healthy.Count) files (<$WARNING_SIZE_KiB KiB, active)" -ForegroundColor Green
Write-Host ""

# Auto-Rotate if requested
if ($AutoRotate -and $critical.Count -gt 0) {
    Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host "  AUTO-ROTATION ENABLED" -ForegroundColor Cyan
    Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host ""

    if (-not (Test-Path $ArchiveDir)) {
        New-Item -ItemType Directory -Path $ArchiveDir -Force | Out-Null
        Write-Host "Created archive directory: $ArchiveDir" -ForegroundColor Green
    }

    foreach ($item in $critical) {
        $backupName = "$($item.Name).backup-$(Get-Date -Format 'yyyy-MM-dd-HHmm')"
        $backupPath = Join-Path $ArchiveDir $backupName

        $sizeKiB = $item.SizeKiB
        $fileName = $item.Name
        Write-Host "Rotating: $fileName (" -NoNewline -ForegroundColor Yellow
        Write-Host $sizeKiB -NoNewline -ForegroundColor Yellow
        Write-Host " KiB)" -ForegroundColor Yellow
        Copy-Item $item.Path $backupPath -Force

        # Create fresh file (preserve structure)
        $ext = [IO.Path]::GetExtension($item.Name)
        if ($ext -eq ".json") {
            "{}" | Set-Content $item.Path -Force
        } elseif ($ext -eq ".yaml") {
            "# Fresh state file - rotated $(Get-Date -Format 'yyyy-MM-dd HH:mm')" | Set-Content $item.Path -Force
        } elseif ($ext -eq ".jsonl") {
            "" | Set-Content $item.Path -Force  # Empty JSONL
        }

        Write-Host "  ✅ Archived to: $backupName" -ForegroundColor Green
        Write-Host "  ✅ Created fresh: $($item.Name)" -ForegroundColor Green
    }

    # Cleanup old backups (keep last N)
    if ($backups.Count -gt $MAX_BACKUPS) {
        $toDelete = $backups | Sort-Object -Property AgeHours -Descending | Select-Object -Skip $MAX_BACKUPS
        foreach ($old in $toDelete) {
            Remove-Item $old.Path -Force
            Write-Host "  🗑️  Removed old backup: $($old.Name)" -ForegroundColor Gray
        }
    }

    Write-Host ""
    Write-Host "✅ Auto-rotation complete!" -ForegroundColor Green
}

# Summary
Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  SUMMARY" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "Critical: $($critical.Count) | Warning: $($warning.Count) | Decorative: $($decorative.Count) | Healthy: $($healthy.Count)" -ForegroundColor White
Write-Host ""

# Recommendations
if ($critical.Count -gt 0 -and -not $AutoRotate) {
    Write-Host "💡 RECOMMENDATION: Run with -AutoRotate to rotate critical files" -ForegroundColor Yellow
    Write-Host "   Command: .\state-file-health-monitor.ps1 -AutoRotate" -ForegroundColor Gray
}

if ($decorative.Count -gt 0) {
    Write-Host "💡 RECOMMENDATION: Review decorative files - may be safe to archive" -ForegroundColor Yellow
}

# Return status for automation
if ($critical.Count -gt 0) {
    exit 2  # Critical issues
} elseif ($warning.Count -gt 0) {
    exit 1  # Warnings
} else {
    exit 0  # Healthy
}
