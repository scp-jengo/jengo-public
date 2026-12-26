# Setup Inventory Automation
# Creates scheduled tasks and hooks for maintaining PC inventory

Write-Host "========================================================"
Write-Host "  JENGO Inventory Automation Setup"
Write-Host "========================================================"
Write-Host ""

# 1. Create weekly scheduled task for inventory scan
Write-Host "[1/3] Creating weekly scheduled task..." -ForegroundColor Cyan

$TaskName = "JENGO-PC-Inventory-Scan"
$ScriptPath = "<jengo-root>\jengo-system-machine\tools\scan-pc-inventory.ps1"
$LogPath = "<jengo-root>\jengo-knowledge-private\logs\inventory-scan.log"

# Check if task already exists
$ExistingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($ExistingTask) {
    Write-Host "  Task already exists. Removing..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# Create task action
$Action = New-ScheduledTaskAction -Execute "PowerShell.exe" `
    -Argument "-ExecutionPolicy Bypass -File `"$ScriptPath`" > `"$LogPath`" 2>&1"

# Create task trigger (every Sunday at 2 AM)
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 2am

# Create task settings
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable:$false

# Register task
Register-ScheduledTask -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "Weekly scan of all projects on PC for Jengo inventory" `
    -User $env:USERNAME

Write-Host "  Task created: $TaskName" -ForegroundColor Green
Write-Host "  Schedule: Every Sunday at 2:00 AM" -ForegroundColor Green

# 2. Create git hook template
Write-Host ""
Write-Host "[2/3] Creating git hook template..." -ForegroundColor Cyan

$GitHookPath = "<jengo-root>\jengo-system-machine\tools\git-hooks\post-commit-inventory-update.ps1"
$GitHookDir = Split-Path $GitHookPath -Parent
if (!(Test-Path $GitHookDir)) {
    New-Item -ItemType Directory -Path $GitHookDir -Force | Out-Null
}

$GitHookContent = @'
# Git Post-Commit Hook: Update Inventory
# This hook updates the project inventory when commits are made

$RepoPath = git rev-parse --show-toplevel
$RepoName = Split-Path $RepoPath -Leaf
$InventoryPath = "<jengo-root>\jengo-registry-machine\PC_INVENTORY.md"

# Quick update: just update timestamp for this specific repo
if (Test-Path $InventoryPath) {
    $Content = Get-Content $InventoryPath -Raw
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

    # Log the commit
    $LogEntry = "[$Timestamp] Commit detected in: $RepoName"
    Add-Content -Path "<jengo-root>\jengo-knowledge-private\logs\inventory-updates.log" -Value $LogEntry

    # Optionally trigger full scan if significant changes
    $ChangedFiles = git diff-tree --no-commit-id --name-only -r HEAD | Measure-Object | Select-Object -ExpandProperty Count
    if ($ChangedFiles -gt 10) {
        Add-Content -Path "<jengo-root>\jengo-knowledge-private\logs\inventory-updates.log" -Value "  -> Large commit detected ($ChangedFiles files), full scan recommended"
    }
}
'@

$GitHookContent | Out-File -FilePath $GitHookPath -Encoding UTF8
Write-Host "  Git hook template created: $GitHookPath" -ForegroundColor Green
Write-Host "  Note: Install this hook in specific repos as needed" -ForegroundColor Yellow

# 3. Create quick query script
Write-Host ""
Write-Host "[3/3] Creating quick query script..." -ForegroundColor Cyan

$QueryScriptPath = "<jengo-root>\jengo-system-machine\tools\query-inventory.ps1"
$QueryScriptContent = @'
# Quick Inventory Query Tool
param(
    [string]$Search,
    [switch]$Git,
    [switch]$Active,
    [switch]$Stale
)

$InventoryPath = "<jengo-root>\jengo-registry-machine\PC_INVENTORY.md"

if (!(Test-Path $InventoryPath)) {
    Write-Host "Inventory not found. Run scan-pc-inventory.ps1 first." -ForegroundColor Red
    exit 1
}

$Content = Get-Content $InventoryPath -Raw

if ($Search) {
    Write-Host "Searching for: $Search" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match $Search } | ForEach-Object {
        Write-Host $_ -ForegroundColor Yellow
    }
}
elseif ($Git) {
    Write-Host "Git repositories:" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match "\[GIT\]" } | ForEach-Object {
        Write-Host $_ -ForegroundColor Green
    }
}
elseif ($Active) {
    Write-Host "Active projects:" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match "\[ACTIVE\]" } | ForEach-Object {
        Write-Host $_ -ForegroundColor Green
    }
}
elseif ($Stale) {
    Write-Host "Stale projects:" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match "\[STALE\]" } | ForEach-Object {
        Write-Host $_ -ForegroundColor Gray
    }
}
else {
    # Show summary
    Write-Host "=== INVENTORY SUMMARY ===" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match "^-.*Total Projects" -or $_ -match "^-.*Git Repositories" -or $_ -match "^-.*Active" -or $_ -match "^-.*Stale" } | ForEach-Object {
        Write-Host $_ -ForegroundColor Yellow
    }
    Write-Host ""
    Write-Host "Usage:" -ForegroundColor Cyan
    Write-Host "  query-inventory.ps1 -Search 'jengo'" -ForegroundColor Gray
    Write-Host "  query-inventory.ps1 -Git" -ForegroundColor Gray
    Write-Host "  query-inventory.ps1 -Active" -ForegroundColor Gray
    Write-Host "  query-inventory.ps1 -Stale" -ForegroundColor Gray
}
'@

$QueryScriptContent | Out-File -FilePath $QueryScriptPath -Encoding UTF8
Write-Host "  Query script created: $QueryScriptPath" -ForegroundColor Green

Write-Host ""
Write-Host "========================================================"
Write-Host "  Setup Complete!"
Write-Host "========================================================"
Write-Host ""
Write-Host "Automation configured:" -ForegroundColor Green
Write-Host "  1. Scheduled task: Weekly scan (Sundays 2 AM)" -ForegroundColor White
Write-Host "  2. Git hook template: Available for repos" -ForegroundColor White
Write-Host "  3. Query tool: Quick inventory searches" -ForegroundColor White
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  - Run initial scan: scan-pc-inventory.ps1" -ForegroundColor White
Write-Host "  - Query inventory: query-inventory.ps1" -ForegroundColor White
Write-Host "  - Review: PC_INVENTORY.md and EXTERNAL_CONNECTIONS.md" -ForegroundColor White
Write-Host ""
