#!/usr/bin/env pwsh
<#
.SYNOPSIS
Install Claude Health Monitor as Windows Service

.DESCRIPTION
Builds, publishes, and installs the Claude Health Monitor as a Windows Service.
Silent background operation - no popups, no console windows.

.EXAMPLE
.\install-service.ps1

.EXAMPLE
.\install-service.ps1 -Uninstall
#>

param(
    [switch]$Uninstall
)

$ErrorActionPreference = "Stop"

# Check if running as Administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Error "This script must be run as Administrator"
    exit 1
}

$ServiceName = "ClaudeHealthMonitor"
$ProjectPath = Join-Path $PSScriptRoot "ClaudeHealthMonitor"
$PublishPath = Join-Path $PSScriptRoot "publish"
$ExePath = Join-Path $PublishPath "ClaudeHealthMonitor.exe"

if ($Uninstall) {
    Write-Host "Uninstalling $ServiceName service..." -ForegroundColor Yellow

    $service = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
    if ($service) {
        if ($service.Status -eq 'Running') {
            Write-Host "Stopping service..."
            Stop-Service -Name $ServiceName -Force
            Start-Sleep -Seconds 2
        }

        Write-Host "Removing service..."
        sc.exe delete $ServiceName | Out-Null

        Write-Host "Service uninstalled successfully!" -ForegroundColor Green
    } else {
        Write-Host "Service not found (already uninstalled)" -ForegroundColor Gray
    }

    exit 0
}

Write-Host "Installing Claude Health Monitor Service..." -ForegroundColor Cyan
Write-Host ""

# Step 1: Build and publish
Write-Host "Step 1: Building and publishing service..." -ForegroundColor Yellow
if (Test-Path $PublishPath) {
    Remove-Item -Path $PublishPath -Recurse -Force
}

dotnet publish $ProjectPath -c Release -o $PublishPath --self-contained false | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Error "Build failed"
    exit 1
}

Write-Host "[OK] Build completed" -ForegroundColor Green
Write-Host ""

# Step 2: Ensure log directory exists
Write-Host "Step 2: Creating log directory..." -ForegroundColor Yellow
$logDir = "C:\scripts\logs"
if (-not (Test-Path $logDir)) {
    New-Item -Path $logDir -ItemType Directory -Force | Out-Null
    Write-Host "[OK] Log directory created: $logDir" -ForegroundColor Green
} else {
    Write-Host "[OK] Log directory exists: $logDir" -ForegroundColor Green
}
Write-Host ""

# Step 3: Check if service already exists
Write-Host "Step 3: Checking for existing service..." -ForegroundColor Yellow
$existingService = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
if ($existingService) {
    Write-Host "[WARN] Service already exists. Stopping and removing..." -ForegroundColor Yellow

    if ($existingService.Status -eq 'Running') {
        Stop-Service -Name $ServiceName -Force
        Start-Sleep -Seconds 2
    }

    sc.exe delete $ServiceName | Out-Null
    Start-Sleep -Seconds 2
    Write-Host "[OK] Old service removed" -ForegroundColor Green
} else {
    Write-Host "[OK] No existing service found" -ForegroundColor Green
}
Write-Host ""

# Step 4: Install service
Write-Host "Step 4: Installing Windows Service..." -ForegroundColor Yellow
$binPath = "`"$ExePath`""
sc.exe create $ServiceName binPath=$binPath start=auto DisplayName="Claude Health Monitor" | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to create service"
    exit 1
}

sc.exe description $ServiceName "Monitors Claude Code health and prevents crashes from HTTP 429 rate limiting. Runs silently in background." | Out-Null
Write-Host "[OK] Service installed" -ForegroundColor Green
Write-Host ""

# Step 5: Start service
Write-Host "Step 5: Starting service..." -ForegroundColor Yellow
Start-Sleep -Seconds 1
sc.exe start $ServiceName | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Warning "Service created but failed to start. Check logs: C:\scripts\logs\claude-health-monitor.log"
} else {
    Write-Host "[OK] Service started successfully" -ForegroundColor Green
}
Write-Host ""

# Step 6: Verify
Write-Host "Step 6: Verifying installation..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
$service = Get-Service -Name $ServiceName
Write-Host "Service Status: $($service.Status)" -ForegroundColor Cyan
Write-Host "Startup Type: $($service.StartType)" -ForegroundColor Cyan
Write-Host ""

# Summary
Write-Host "=====================================" -ForegroundColor Green
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Service Details:" -ForegroundColor White
Write-Host "  Name: $ServiceName" -ForegroundColor Gray
Write-Host "  Status: $($service.Status)" -ForegroundColor Gray
Write-Host "  Startup: Automatic" -ForegroundColor Gray
Write-Host "  Log File: C:\scripts\logs\claude-health-monitor.log" -ForegroundColor Gray
Write-Host ""
Write-Host "Configuration:" -ForegroundColor White
Write-Host "  File: $PublishPath\appsettings.json" -ForegroundColor Gray
Write-Host "  Check Interval: 300 seconds" -ForegroundColor Gray
Write-Host "  Auto-Rotate: Enabled" -ForegroundColor Gray
Write-Host "  Warning Threshold: 5000 events" -ForegroundColor Gray
Write-Host "  Critical Threshold: 10000 events" -ForegroundColor Gray
Write-Host ""
Write-Host "Commands:" -ForegroundColor White
Write-Host "  Check status: Get-Service $ServiceName" -ForegroundColor Gray
Write-Host "  View logs: Get-Content C:\scripts\logs\claude-health-monitor.log -Tail 50" -ForegroundColor Gray
Write-Host "  Stop service: Stop-Service $ServiceName" -ForegroundColor Gray
Write-Host "  Start service: Start-Service $ServiceName" -ForegroundColor Gray
Write-Host "  Uninstall: .\install-service.ps1 -Uninstall" -ForegroundColor Gray
Write-Host ""
Write-Host "The service is now running silently in the background." -ForegroundColor Green
Write-Host "No popups or console windows will appear." -ForegroundColor Green
Write-Host "Check the log file for monitoring activity." -ForegroundColor Green
