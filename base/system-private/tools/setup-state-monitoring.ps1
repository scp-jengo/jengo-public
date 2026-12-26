<#
.SYNOPSIS
    Setup automated state file monitoring
.DESCRIPTION
    Creates a Windows scheduled task to run state-file-health-monitor.py every hour
    Prevents crashes from unbounded state file growth (Pattern 157-159)
.NOTES
    Created: 2026-03-22
    Part of: Autonomous State Management System
#>

# Path resolver for legacy C:\scripts paths
function Resolve-JengoPath {
    param([string]$LegacyPath)
    & "$PSScriptRoot\resolve-jengo-path.ps1" -LegacyPath $LegacyPath
}


param(
    [switch]$Uninstall
)

$TaskName = "StateFileHealthMonitor"
$ScriptPath = "$(Resolve-JengoPath "tools/state-file-health-monitor.py")"
$LogPath = "$(Resolve-JengoPath "_machine/state-health-monitor.log")"

if ($Uninstall) {
    Write-Host "Uninstalling StateFileHealthMonitor..."
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "Uninstalled."
    exit 0
}

# Create scheduled task
$Action = New-ScheduledTaskAction -Execute "python" -Argument "$ScriptPath --auto-rotate > $LogPath 2>&1"
$Trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1)
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive

# Register task
Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Force | Out-Null

Write-Host "=================================================" -ForegroundColor Green
Write-Host "  STATE FILE HEALTH MONITORING - INSTALLED" -ForegroundColor Green
Write-Host "=================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Task Name: $TaskName" -ForegroundColor White
Write-Host "Schedule: Every 1 hour" -ForegroundColor White
Write-Host "Action: Auto-rotate files >500 KB" -ForegroundColor White
Write-Host "Log: $LogPath" -ForegroundColor White
Write-Host ""
Write-Host "Manual Run: python $ScriptPath --report" -ForegroundColor Gray
Write-Host "Uninstall: .\setup-state-monitoring.ps1 -Uninstall" -ForegroundColor Gray
Write-Host ""
Write-Host "[OK] Monitoring active!" -ForegroundColor Green
