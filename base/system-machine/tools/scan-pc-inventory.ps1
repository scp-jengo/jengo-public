# PC Inventory Scanner
# Scans all projects on C:\Projects and E:\projects
# Outputs comprehensive inventory to jengo-registry-machine

param(
    [switch]$Full,
    [switch]$Quick
)

$OutputPath = "<jengo-root>\jengo-registry-machine\PC_INVENTORY.md"
$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

Write-Host "==================================================================="
Write-Host "  JENGO PC Inventory Scanner"
Write-Host "==================================================================="
Write-Host ""
Write-Host "Scanning C:\Projects and E:\projects..."
Write-Host ""

# Initialize output
$Output = @"
# PC INVENTORY - Complete Project Registry
**Last Scanned:** $Timestamp
**Purpose:** Comprehensive inventory of all projects on this PC

---

## STATISTICS

"@

# Scan directories
$Paths = @("C:\Projects", "E:\projects")
$AllProjects = @()
$Stats = @{
    Total = 0
    GitRepos = 0
    NonGit = 0
    Active = 0
    Stale = 0
}

foreach ($BasePath in $Paths) {
    if (!(Test-Path $BasePath)) {
        Write-Host "[SKIP] $BasePath does not exist" -ForegroundColor Yellow
        continue
    }

    Write-Host "[SCAN] $BasePath..." -ForegroundColor Cyan
    $Dirs = Get-ChildItem $BasePath -Directory -ErrorAction SilentlyContinue

    foreach ($Dir in $Dirs) {
        $Stats.Total++
        $DirPath = $Dir.FullName
        $DirName = $Dir.Name

        Write-Host "  [CHECK] $DirName" -ForegroundColor Gray

        # Check if git repo
        $IsGit = Test-Path (Join-Path $DirPath ".git")
        $GitRemote = $null
        $GitBranch = $null
        $LastCommit = $null

        if ($IsGit) {
            $Stats.GitRepos++
            try {
                Push-Location $DirPath
                $GitRemote = (git remote get-url origin 2>$null) -replace "`n", ""
                # Strip embedded credentials (PATs / user:pass) from remote URLs. Some
                # checkouts carry https://[email removed]/... remotes; the raw URL in
                # this report tripped the registry secret-scan on 2026-08-12. The report
                # only needs the repo location, never the credential.
                if ($GitRemote) { $GitRemote = $GitRemote -replace '(?<=://)[^/@]+@', '' }
                $GitBranch = (git branch --show-current 2>$null) -replace "`n", ""
                $LastCommitRaw = (git log -1 --format="%ai" 2>$null)
                if ($LastCommitRaw) {
                    $LastCommit = ([DateTime]$LastCommitRaw).ToString("yyyy-MM-dd")
                }
                Pop-Location
            } catch {
                Pop-Location
            }
        } else {
            $Stats.NonGit++
        }

        # Get last modified date
        $LastModified = $Dir.LastWriteTime.ToString("yyyy-MM-dd")

        # Determine if active (modified in last 90 days)
        $DaysSinceModified = (New-TimeSpan -Start $Dir.LastWriteTime -End (Get-Date)).Days
        $IsActive = $DaysSinceModified -lt 90
        if ($IsActive) { $Stats.Active++ } else { $Stats.Stale++ }

        # Get size (MB)
        try {
            $SizeMB = [math]::Round((Get-ChildItem $DirPath -Recurse -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum / 1MB, 2)
        } catch {
            $SizeMB = 0
        }

        # Detect project type
        $ProjectType = "Unknown"
        if (Test-Path (Join-Path $DirPath "package.json")) { $ProjectType = "Node.js" }
        elseif (Test-Path (Join-Path $DirPath "*.csproj")) { $ProjectType = ".NET" }
        elseif (Test-Path (Join-Path $DirPath "*.sln")) { $ProjectType = ".NET Solution" }
        elseif (Test-Path (Join-Path $DirPath "requirements.txt")) { $ProjectType = "Python" }
        elseif (Test-Path (Join-Path $DirPath "Cargo.toml")) { $ProjectType = "Rust" }
        elseif (Test-Path (Join-Path $DirPath "go.mod")) { $ProjectType = "Go" }
        elseif ((Test-Path (Join-Path $DirPath "style.css")) -and (Test-Path (Join-Path $DirPath "functions.php"))) { $ProjectType = "WordPress Theme" }
        elseif (Test-Path (Join-Path $DirPath "wp-config.php")) { $ProjectType = "WordPress Site" }

        $AllProjects += [PSCustomObject]@{
            Name = $DirName
            Path = $DirPath
            IsGit = $IsGit
            GitRemote = $GitRemote
            GitBranch = $GitBranch
            LastCommit = $LastCommit
            LastModified = $LastModified
            DaysSinceModified = $DaysSinceModified
            IsActive = $IsActive
            SizeMB = $SizeMB
            ProjectType = $ProjectType
            BasePath = $BasePath
        }
    }
}

# Build statistics
$Output += @"
- **Total Projects:** $($Stats.Total)
- **Git Repositories:** $($Stats.GitRepos)
- **Non-Git Directories:** $($Stats.NonGit)
- **Active (< 90 days):** $($Stats.Active)
- **Stale (> 90 days):** $($Stats.Stale)

---

## PROJECTS BY LOCATION

### C:\Projects
"@

# Group by base path
$CProjects = $AllProjects | Where-Object { $_.BasePath -eq "C:\Projects" } | Sort-Object Name
$EProjects = $AllProjects | Where-Object { $_.BasePath -eq "E:\projects" } | Sort-Object Name

foreach ($Proj in $CProjects) {
    $GitBadge = if ($Proj.IsGit) { "[GIT]" } else { "[DIR]" }
    $ActiveBadge = if ($Proj.IsActive) { "[ACTIVE]" } else { "[STALE]" }

    $Output += @"

#### $($GitBadge) $($Proj.Name) $($ActiveBadge)
- **Path:** ``$($Proj.Path)``
- **Type:** $($Proj.ProjectType)
- **Last Modified:** $($Proj.LastModified) ($($Proj.DaysSinceModified) days ago)
- **Size:** $($Proj.SizeMB) MB
"@

    if ($Proj.IsGit) {
        $Output += @"

- **Git Remote:** $($Proj.GitRemote)
- **Branch:** $($Proj.GitBranch)
- **Last Commit:** $($Proj.LastCommit)
"@
    }
}

$Output += @"


---

### E:\projects
"@

foreach ($Proj in $EProjects) {
    $GitBadge = if ($Proj.IsGit) { "[GIT]" } else { "[DIR]" }
    $ActiveBadge = if ($Proj.IsActive) { "[ACTIVE]" } else { "[STALE]" }

    $Output += @"

#### $($GitBadge) $($Proj.Name) $($ActiveBadge)
- **Path:** ``$($Proj.Path)``
- **Type:** $($Proj.ProjectType)
- **Last Modified:** $($Proj.LastModified) ($($Proj.DaysSinceModified) days ago)
- **Size:** $($Proj.SizeMB) MB
"@

    if ($Proj.IsGit) {
        $Output += @"

- **Git Remote:** $($Proj.GitRemote)
- **Branch:** $($Proj.GitBranch)
- **Last Commit:** $($Proj.LastCommit)
"@
    }
}

$Output += @"


---

## ACTION RECOMMENDATIONS

### Active Projects (require review)
"@

$ActiveProjects = $AllProjects | Where-Object { $_.IsActive } | Sort-Object DaysSinceModified
foreach ($Proj in $ActiveProjects) {
    $Output += @"

- **$($Proj.Name)** - Last modified $($Proj.DaysSinceModified) days ago
"@
}

$Output += @"


### Stale Projects (candidates for archival)
"@

$StaleProjects = $AllProjects | Where-Object { !$_.IsActive } | Sort-Object DaysSinceModified -Descending | Select-Object -First 20
foreach ($Proj in $StaleProjects) {
    $Output += @"

- **$($Proj.Name)** - Last modified $($Proj.DaysSinceModified) days ago
"@
}

$Output += @"


---

*Scan completed: $Timestamp*
*Scanner: <jengo-root>\jengo-system-machine\tools\scan-pc-inventory.ps1*
"@

# Write output
$Output | Out-File -FilePath $OutputPath -Encoding UTF8

Write-Host ""
Write-Host "==================================================================="
Write-Host "  Scan Complete!"
Write-Host "==================================================================="
Write-Host ""
Write-Host "Total Projects: $($Stats.Total)" -ForegroundColor Green
Write-Host "Git Repos: $($Stats.GitRepos)" -ForegroundColor Cyan
Write-Host "Active (< 90 days): $($Stats.Active)" -ForegroundColor Yellow
Write-Host "Stale (> 90 days): $($Stats.Stale)" -ForegroundColor Gray
Write-Host ""
Write-Host "Inventory saved to: $OutputPath" -ForegroundColor Green
Write-Host ""
