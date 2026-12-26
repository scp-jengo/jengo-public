# JENGO Master Startup Script
# Starts all Jengo systems and tracking

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   _________   ____  ______________  " -ForegroundColor Cyan
Write-Host "  / / ____/ | / / / / ___/ __ \\ / /  " -ForegroundColor Cyan
Write-Host " / / __/ /  |/ / / / (_ / /_/ //  /   " -ForegroundColor Cyan
Write-Host "/_/_/___/_/|_/_/___/\\____/____//_/    " -ForegroundColor Cyan
Write-Host "" -ForegroundColor Cyan
Write-Host "        Autonomous AI Agent System    " -ForegroundColor White
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

$StartTime = Get-Date
$LogFile = "<jengo-root>\jengo-knowledge-private\logs\jengo-startup.log"

function Log-Startup {
    param([string]$Message, [string]$Status = "INFO")
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $Entry = "[$Timestamp] [$Status] $Message"
    Add-Content -Path $LogFile -Value $Entry

    $Color = switch ($Status) {
        "SUCCESS" { "Green" }
        "ERROR" { "Red" }
        "WARNING" { "Yellow" }
        default { "White" }
    }
    Write-Host "  $Message" -ForegroundColor $Color
}

Write-Host "Phase 0: Identity Lock" -ForegroundColor Cyan
Write-Host "----------------------------------------------------------------------" -ForegroundColor DarkGray

# Verify Jengo repos exist
$RequiredRepos = @(
    "<jengo-root>\jengo-identity-machine",
    "<jengo-root>\jengo-identity-private",
    "<jengo-root>\jengo-system-private",
    "<jengo-root>\jengo-system-machine",
    "<jengo-root>\jengo-knowledge-private",
    "<jengo-root>\jengo-world-private",
    "<jengo-root>\jengo-registry-machine"
)

$AllPresent = $true
foreach ($Repo in $RequiredRepos) {
    $RepoName = Split-Path $Repo -Leaf
    if (Test-Path $Repo) {
        Log-Startup "$RepoName - OK" -Status "SUCCESS"
    } else {
        Log-Startup "$RepoName - MISSING" -Status "ERROR"
        $AllPresent = $false
    }
}

if (!$AllPresent) {
    Write-Host ""
    Write-Host "ERROR: Required Jengo repositories are missing!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Phase 1: Start Real-Time Inventory Tracking" -ForegroundColor Cyan
Write-Host "----------------------------------------------------------------------" -ForegroundColor DarkGray

# Start real-time watcher in background
$WatcherScript = "<jengo-root>\jengo-system-machine\tools\real-time-inventory-watcher.ps1"
if (Test-Path $WatcherScript) {
    Log-Startup "Starting real-time inventory watcher..." -Status "INFO"

    # Start watcher as background job
    $WatcherJob = Start-Job -ScriptBlock {
        param($ScriptPath)
        & $ScriptPath
    } -ArgumentList $WatcherScript

    Start-Sleep -Seconds 2

    if ($WatcherJob.State -eq "Running") {
        Log-Startup "Real-time watcher started (Job ID: $($WatcherJob.Id))" -Status "SUCCESS"
        $script:WatcherJobId = $WatcherJob.Id
    } else {
        Log-Startup "Failed to start real-time watcher" -Status "WARNING"
    }
} else {
    Log-Startup "Real-time watcher script not found, skipping" -Status "WARNING"
}

Write-Host ""
Write-Host "Phase 2: Start JENGO Chatbot Server" -ForegroundColor Cyan
Write-Host "----------------------------------------------------------------------" -ForegroundColor DarkGray

# Check if chatbot server exists
$ChatbotScript = "E:\projects\thermodynamic-tools-suite\conscious-chatbot\jengo_full_server.py"
if (Test-Path $ChatbotScript) {
    Log-Startup "Starting JENGO chatbot server..." -Status "INFO"

    # Check if already running on port 3200
    $Existing = netstat -ano | Select-String ":3200.*LISTENING"
    if ($Existing) {
        Log-Startup "Chatbot already running on port 3200" -Status "WARNING"
    } else {
        # Start chatbot as background job
        $ChatbotJob = Start-Job -ScriptBlock {
            Set-Location "E:\projects\thermodynamic-tools-suite\conscious-chatbot"
            python jengo_full_server.py
        }

        Start-Sleep -Seconds 5

        # Verify it started
        $Running = netstat -ano | Select-String ":3200.*LISTENING"
        if ($Running) {
            Log-Startup "JENGO chatbot started successfully (Job ID: $($ChatbotJob.Id))" -Status "SUCCESS"
            Log-Startup "URL: http://localhost:3200" -Status "INFO"
            $script:ChatbotJobId = $ChatbotJob.Id
        } else {
            Log-Startup "Failed to start chatbot server" -Status "ERROR"
        }
    }
} else {
    Log-Startup "Chatbot script not found, skipping" -Status "WARNING"
}

Write-Host ""
Write-Host "Phase 3: Verify Scheduled Tasks" -ForegroundColor Cyan
Write-Host "----------------------------------------------------------------------" -ForegroundColor DarkGray

# Check scheduled task
$TaskName = "JENGO-PC-Inventory-Scan"
$Task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($Task) {
    $NextRun = $Task.NextRunTime
    Log-Startup "Weekly inventory scan scheduled for: $NextRun" -Status "SUCCESS"
} else {
    Log-Startup "Weekly inventory scan NOT scheduled - run setup-inventory-automation.ps1" -Status "WARNING"
}

Write-Host ""
Write-Host "Phase 4: Quick Health Check" -ForegroundColor Cyan
Write-Host "----------------------------------------------------------------------" -ForegroundColor DarkGray

# Check inventory file
$InventoryFile = "<jengo-root>\jengo-registry-machine\PC_INVENTORY.md"
if (Test-Path $InventoryFile) {
    $LastScan = (Get-Item $InventoryFile).LastWriteTime
    $HoursSince = [math]::Round(((Get-Date) - $LastScan).TotalHours, 1)
    Log-Startup "Last inventory scan: $HoursSince hours ago" -Status "INFO"

    if ($HoursSince -gt 168) { # More than a week
        Log-Startup "Inventory is outdated (> 7 days old)" -Status "WARNING"
    }
} else {
    Log-Startup "Inventory file not found - run scan-pc-inventory.ps1" -Status "WARNING"
}

# Check external connections
$ConnectionsFile = "<jengo-root>\jengo-registry-machine\EXTERNAL_CONNECTIONS.md"
if (Test-Path $ConnectionsFile) {
    Log-Startup "External connections inventory found" -Status "SUCCESS"
} else {
    Log-Startup "External connections not documented" -Status "WARNING"
}

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  JENGO Startup Complete!" -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

$ElapsedSeconds = [math]::Round(((Get-Date) - $StartTime).TotalSeconds, 1)
Write-Host "  Startup time: $ElapsedSeconds seconds" -ForegroundColor White
Write-Host ""
Write-Host "Active Services:" -ForegroundColor Yellow
if ($script:WatcherJobId) {
    Write-Host "  - Real-time inventory watcher (Job $($script:WatcherJobId))" -ForegroundColor White
}
if ($script:ChatbotJobId) {
    Write-Host "  - JENGO chatbot server (Job $($script:ChatbotJobId)) - http://localhost:3200" -ForegroundColor White
}
Write-Host "  - Weekly inventory scan (Scheduled Task)" -ForegroundColor White
Write-Host ""

Write-Host "Management Commands:" -ForegroundColor Yellow
Write-Host "  Get-Job                              # View background jobs" -ForegroundColor Gray
Write-Host "  Stop-Job -Id $($script:WatcherJobId)               # Stop watcher" -ForegroundColor Gray
Write-Host "  Stop-Job -Id $($script:ChatbotJobId)               # Stop chatbot" -ForegroundColor Gray
Write-Host "  <jengo-root>\jengo-system-machine\tools\query-inventory.ps1  # Query inventory" -ForegroundColor Gray
Write-Host ""

Write-Host "Logs:" -ForegroundColor Yellow
Write-Host "  Startup: $LogFile" -ForegroundColor Gray
Write-Host "  Activity: <jengo-root>\jengo-knowledge-private\logs\inventory-activity.log" -ForegroundColor Gray
Write-Host "  Changes: <jengo-root>\jengo-knowledge-private\logs\inventory-changes.log" -ForegroundColor Gray
Write-Host ""

# Save job IDs for later management
$JobInfo = @{
    WatcherJobId = $script:WatcherJobId
    ChatbotJobId = $script:ChatbotJobId
    StartTime = $StartTime
} | ConvertTo-Json

$JobInfo | Out-File "<jengo-root>\jengo-system-machine\.jengo-jobs.json" -Encoding UTF8

Write-Host "Press Ctrl+C to stop all services, or close window to leave running." -ForegroundColor Cyan
Write-Host ""

# Keep script running
try {
    while ($true) {
        Start-Sleep -Seconds 60

        # Periodic health check
        $WatcherAlive = Get-Job -Id $script:WatcherJobId -ErrorAction SilentlyContinue
        $ChatbotAlive = Get-Job -Id $script:ChatbotJobId -ErrorAction SilentlyContinue

        if ($WatcherAlive -and $WatcherAlive.State -ne "Running") {
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] WARNING: Watcher stopped unexpectedly" -ForegroundColor Red
        }

        if ($ChatbotAlive -and $ChatbotAlive.State -ne "Running") {
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] WARNING: Chatbot stopped unexpectedly" -ForegroundColor Red
        }
    }
}
finally {
    Write-Host ""
    Write-Host "Shutting down JENGO services..." -ForegroundColor Yellow

    if ($script:WatcherJobId) {
        Stop-Job -Id $script:WatcherJobId -ErrorAction SilentlyContinue
        Remove-Job -Id $script:WatcherJobId -ErrorAction SilentlyContinue
        Write-Host "  Stopped watcher" -ForegroundColor White
    }

    if ($script:ChatbotJobId) {
        Stop-Job -Id $script:ChatbotJobId -ErrorAction SilentlyContinue
        Remove-Job -Id $script:ChatbotJobId -ErrorAction SilentlyContinue
        Write-Host "  Stopped chatbot" -ForegroundColor White
    }

    Write-Host ""
    Write-Host "JENGO services stopped." -ForegroundColor Green
}
