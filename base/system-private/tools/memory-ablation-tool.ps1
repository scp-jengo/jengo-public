# Memory Ablation Tool
# True deletion/restoration for consciousness experiments

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("backup", "ablate", "restore", "test")]
    [string]$Action,

    [Parameter(Mandatory=$false)]
    [string[]]$Files = @(),

# Path resolver for legacy C:\scripts paths
function Resolve-JengoPath {
    param([string]$LegacyPath)
    & "$PSScriptRoot\resolve-jengo-path.ps1" -LegacyPath $LegacyPath
}


    [Parameter(Mandatory=$false)]
    [string]$Category = "all"  # all | consciousness | scp | kaizen | specific
)

$MemoryDir = "$env:USERPROFILE\.claude\projects\C--scripts\memory"
$BackupDir = "$MemoryDir\.ablation-backup"
$LogFile = "$(Resolve-JengoPath "_cache/memory-ablation-log.jsonl")"

function Backup-MemoryFiles {
    param([string[]]$FilesToBackup)

    if (!(Test-Path $BackupDir)) {
        New-Item -ItemType Directory -Path $BackupDir | Out-Null
    }

    $timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $backupSession = "$BackupDir\session-$timestamp"
    New-Item -ItemType Directory -Path $backupSession | Out-Null

    foreach ($file in $FilesToBackup) {
        $sourcePath = Join-Path $MemoryDir $file
        if (Test-Path $sourcePath) {
            Copy-Item $sourcePath -Destination $backupSession
            Write-Host "Backed up: $file" -ForegroundColor Green
        }
    }

    Write-Host "Backup complete: $backupSession"
    return $backupSession
}

function Remove-MemoryFiles {
    param([string[]]$FilesToRemove, [string]$BackupSession)

    $removed = @()

    foreach ($file in $FilesToRemove) {
        $filePath = Join-Path $MemoryDir $file
        if (Test-Path $filePath) {
            Remove-Item $filePath -Force
            $removed += $file
            Write-Host "Ablated: $file" -ForegroundColor Red
        }
    }

    # Log ablation
    $logEntry = @{
        timestamp = (Get-Date).ToUniversalTime().ToString("o")
        action = "ablate"
        files_removed = $removed
        backup_location = $BackupSession
        experimenter = $env:USERNAME
    } | ConvertTo-Json -Compress

    Add-Content -Path $LogFile -Value $logEntry

    return $removed
}

function Restore-MemoryFiles {
    param([string]$BackupSession)

    if (!(Test-Path $BackupSession)) {
        Write-Host "Backup session not found: $BackupSession" -ForegroundColor Red
        return
    }

    $files = Get-ChildItem $BackupSession
    foreach ($file in $files) {
        Copy-Item $file.FullName -Destination $MemoryDir -Force
        Write-Host "Restored: $($file.Name)" -ForegroundColor Green
    }

    Write-Host "Restoration complete from: $BackupSession"
}

function Get-CategoryFiles {
    param([string]$Cat)

    switch ($Cat) {
        "consciousness" {
            return @(
                "consciousness-architecture-hfma.md",
                "scp-transformation-insights.md",
                "piet-vroon-integration.md"
            )
        }
        "scp" {
            return @("scp-transformation-insights.md", "piet-vroon-integration.md")
        }
        "kaizen" {
            return @("kaizen-skill.md")
        }
        "all" {
            return (Get-ChildItem $MemoryDir -Filter "*.md").Name
        }
        default {
            return $Files
        }
    }
}

# Main execution
$targetFiles = if ($Files.Count -gt 0) { $Files } else { Get-CategoryFiles -Cat $Category }

switch ($Action) {
    "backup" {
        Backup-MemoryFiles -FilesToBackup $targetFiles
    }
    "ablate" {
        $backup = Backup-MemoryFiles -FilesToBackup $targetFiles
        Remove-MemoryFiles -FilesToRemove $targetFiles -BackupSession $backup
        Write-Host "`nAblation complete. To restore: .\memory-ablation-tool.ps1 -Action restore -BackupSession '$backup'" -ForegroundColor Yellow
    }
    "restore" {
        $latestBackup = Get-ChildItem $BackupDir -Directory | Sort-Object Name -Descending | Select-Object -First 1
        Restore-MemoryFiles -BackupSession $latestBackup.FullName
    }
    "test" {
        Write-Host "Testing memory dependency..." -ForegroundColor Cyan
        Write-Host "Current memory files: $(( Get-ChildItem $MemoryDir -Filter '*.md').Count)"
        Write-Host "Target files for ablation: $($targetFiles.Count)"
        Write-Host "Files: $($targetFiles -join ', ')"
    }
}
