# Real-Time Inventory Watcher
# Monitors C:\Projects and E:\projects for any changes
# Automatically categorizes and logs everything touched

param(
    [switch]$Daemon,  # Run as background service
    [int]$ScanInterval = 60  # Seconds between quick scans
)

$InventoryPath = "<jengo-root>\jengo-registry-machine\PC_INVENTORY.md"
$ActivityLog = "<jengo-root>\jengo-knowledge-private\logs\inventory-activity.log"
$ChangeLog = "<jengo-root>\jengo-knowledge-private\logs\inventory-changes.log"
$WatchedPaths = @("C:\Projects", "E:\projects")

# Ensure log directory exists
$LogDir = Split-Path $ActivityLog -Parent
if (!(Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}

Write-Host "========================================================"
Write-Host "  JENGO Real-Time Inventory Watcher"
Write-Host "========================================================"
Write-Host ""
Write-Host "Monitoring:" -ForegroundColor Cyan
foreach ($Path in $WatchedPaths) {
    Write-Host "  - $Path" -ForegroundColor White
}
Write-Host ""
Write-Host "Activity Log: $ActivityLog" -ForegroundColor Gray
Write-Host "Change Log: $ChangeLog" -ForegroundColor Gray
Write-Host ""

function Log-Activity {
    param([string]$Message, [string]$Type = "INFO")
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $Entry = "[$Timestamp] [$Type] $Message"
    Add-Content -Path $ActivityLog -Value $Entry

    $Color = switch ($Type) {
        "CHANGE" { "Yellow" }
        "NEW" { "Green" }
        "DELETE" { "Red" }
        "GIT" { "Cyan" }
        default { "White" }
    }
    Write-Host $Entry -ForegroundColor $Color
}

function Categorize-Project {
    param([string]$Path)

    $ProjectType = "Unknown"
    $Category = "Unclassified"

    # Detect project type
    if (Test-Path (Join-Path $Path "package.json")) {
        $ProjectType = "Node.js"
        $Category = "Web Development"
    }
    elseif (Test-Path (Join-Path $Path "*.csproj")) {
        $ProjectType = ".NET"
        $Category = "Software Development"
    }
    elseif (Test-Path (Join-Path $Path "*.sln")) {
        $ProjectType = ".NET Solution"
        $Category = "Software Development"
    }
    elseif (Test-Path (Join-Path $Path "requirements.txt")) {
        $ProjectType = "Python"

        # Check if it's AI/ML
        $RequirementsContent = Get-Content (Join-Path $Path "requirements.txt") -Raw -ErrorAction SilentlyContinue
        if ($RequirementsContent -match "tensorflow|torch|sklearn|openai|anthropic") {
            $Category = "AI/ML Development"
        } else {
            $Category = "Software Development"
        }
    }
    elseif (Test-Path (Join-Path $Path "Cargo.toml")) {
        $ProjectType = "Rust"
        $Category = "Software Development"
    }
    elseif (Test-Path (Join-Path $Path "go.mod")) {
        $ProjectType = "Go"
        $Category = "Software Development"
    }
    elseif ((Test-Path (Join-Path $Path "style.css")) -and (Test-Path (Join-Path $Path "functions.php"))) {
        $ProjectType = "WordPress Theme"
        $Category = "Web Development"
    }
    elseif (Test-Path (Join-Path $Path "wp-config.php")) {
        $ProjectType = "WordPress Site"
        $Category = "Web Development"
    }

    # Check for Jengo repos
    if ($Path -match "jengo") {
        $Category = "Jengo System"
    }

    # Check for business/client projects
    $ProjectName = Split-Path $Path -Leaf
    if ($ProjectName -match "client|a client|brand|seo-god|hazina|a client project") {
        $Category = "Business/Client"
    }

    return @{
        Type = $ProjectType
        Category = $Category
    }
}

function Track-Change {
    param(
        [string]$Path,
        [string]$ChangeType,
        [string]$Details = ""
    )

    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $ProjectName = Split-Path $Path -Leaf

    # Categorize
    $Info = Categorize-Project $Path

    # Log the change
    $ChangeEntry = @"
[$Timestamp] $ChangeType: $ProjectName
  Path: $Path
  Type: $($Info.Type)
  Category: $($Info.Category)
  Details: $Details

"@

    Add-Content -Path $ChangeLog -Value $ChangeEntry
    Log-Activity "$ChangeType: $ProjectName ($($Info.Category))" -Type $ChangeType

    # Trigger quick update to inventory if significant change
    if ($ChangeType -in @("NEW", "DELETE")) {
        Log-Activity "Triggering inventory update due to $ChangeType" -Type "INFO"
        # Schedule quick scan
        $script:NeedsRescan = $true
    }
}

# File System Watcher Setup
$Watchers = @()
foreach ($WatchPath in $WatchedPaths) {
    if (!(Test-Path $WatchPath)) {
        Write-Host "Warning: $WatchPath does not exist, skipping" -ForegroundColor Yellow
        continue
    }

    $Watcher = New-Object System.IO.FileSystemWatcher
    $Watcher.Path = $WatchPath
    $Watcher.IncludeSubdirectories = $false  # Only watch top-level directories
    $Watcher.EnableRaisingEvents = $true

    # Watch for directory creation/deletion/rename
    $Watcher.NotifyFilter = [System.IO.NotifyFilters]::DirectoryName

    # Event handlers
    $onCreate = Register-ObjectEvent -InputObject $Watcher -EventName Created -Action {
        $Path = $Event.SourceEventArgs.FullPath
        Track-Change -Path $Path -ChangeType "NEW" -Details "New project directory created"
    }

    $onDelete = Register-ObjectEvent -InputObject $Watcher -EventName Deleted -Action {
        $Path = $Event.SourceEventArgs.FullPath
        Track-Change -Path $Path -ChangeType "DELETE" -Details "Project directory deleted"
    }

    $onRename = Register-ObjectEvent -InputObject $Watcher -EventName Renamed -Action {
        $OldPath = $Event.SourceEventArgs.OldFullPath
        $NewPath = $Event.SourceEventArgs.FullPath
        Track-Change -Path $NewPath -ChangeType "RENAME" -Details "Renamed from: $(Split-Path $OldPath -Leaf)"
    }

    $Watchers += @{
        Watcher = $Watcher
        Events = @($onCreate, $onDelete, $onRename)
    }
}

Log-Activity "Real-time watcher started" -Type "INFO"
Log-Activity "Monitoring $($WatchedPaths.Count) locations for changes" -Type "INFO"

# Main loop
$script:NeedsRescan = $false
$LastScan = Get-Date

Write-Host ""
Write-Host "Watcher is now running. Press Ctrl+C to stop." -ForegroundColor Green
Write-Host "Checking for directory changes every $ScanInterval seconds..." -ForegroundColor Gray
Write-Host ""

try {
    while ($true) {
        Start-Sleep -Seconds $ScanInterval

        # Periodic scan for changes in existing directories
        $Now = Get-Date
        $MinutesSinceLastScan = ($Now - $LastScan).TotalMinutes

        if ($MinutesSinceLastScan -ge 10 -or $script:NeedsRescan) {
            Log-Activity "Running periodic activity scan..." -Type "INFO"

            # Quick scan: just check last modified times
            foreach ($BasePath in $WatchedPaths) {
                if (!(Test-Path $BasePath)) { continue }

                $Dirs = Get-ChildItem $BasePath -Directory -ErrorAction SilentlyContinue
                foreach ($Dir in $Dirs) {
                    $MinutesSinceModified = ($Now - $Dir.LastWriteTime).TotalMinutes

                    # If modified in last 10 minutes, log it
                    if ($MinutesSinceModified -lt 10) {
                        Track-Change -Path $Dir.FullName -ChangeType "CHANGE" -Details "Modified recently (last $([math]::Round($MinutesSinceModified, 1)) minutes)"
                    }
                }
            }

            $LastScan = $Now
            $script:NeedsRescan = $false
        }

        # Show heartbeat
        if ($MinutesSinceLastScan -lt 1) {
            Write-Host "." -NoNewline -ForegroundColor DarkGray
        }
    }
}
finally {
    # Cleanup
    Write-Host ""
    Write-Host "Stopping watchers..." -ForegroundColor Yellow

    foreach ($WatcherObj in $Watchers) {
        $WatcherObj.Watcher.EnableRaisingEvents = $false
        foreach ($Event in $WatcherObj.Events) {
            Unregister-Event -SourceIdentifier $Event.Name -ErrorAction SilentlyContinue
        }
        $WatcherObj.Watcher.Dispose()
    }

    Log-Activity "Real-time watcher stopped" -Type "INFO"
    Write-Host "Cleanup complete." -ForegroundColor Green
}
