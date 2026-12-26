# PROJECT ACTIVITY TRACKER
# Version: 1.0
# Created: 2026-06-07
# Purpose: Track project activity via git commits, PRs, and agent sessions

<#
.SYNOPSIS
    Tracks project activity and generates activity scores.

.DESCRIPTION
    Analyzes multiple activity signals:
    - Git commits (last 30 days)
    - Merged PRs (last 30 days)
    - Agent sessions (from reflection.log.md mentions)
    - Updates PROJECT_MASTER_MAP.md with activity metadata
    - Sorts projects by activity score (most active first)

.PARAMETER Days
    Number of days to look back (default: 30)

.PARAMETER UpdateMap
    Update PROJECT_MASTER_MAP.md with activity scores and sort

.EXAMPLE
    .\track-project-activity.ps1
    # Analyze and display activity

.EXAMPLE
    .\track-project-activity.ps1 -UpdateMap
    # Analyze, update, and sort PROJECT_MASTER_MAP
#>

param(
    [int]$Days = 30,
    [switch]$UpdateMap
)

# Ensure bootstrap has run
if (-not $global:JENGO_PROJECTS_INDEX) {
    Write-Host "⚠️  Bootstrap not run. Loading..." -ForegroundColor Yellow
    . "$PSScriptRoot/jengo-bootstrap.ps1"
}

function Get-GitCommitCount {
    param(
        [string]$Path,
        [int]$Days
    )

    if (-not (Test-Path (Join-Path $Path ".git"))) {
        return 0
    }

    Push-Location $Path
    try {
        $since = (Get-Date).AddDays(-$Days).ToString("yyyy-MM-dd")
        $count = git rev-list --count --since=$since HEAD 2>$null
        return [int]$count
    } catch {
        return 0
    } finally {
        Pop-Location
    }
}

function Get-MergedPRCount {
    param(
        [string]$Path,
        [int]$Days
    )

    if (-not (Test-Path (Join-Path $Path ".git"))) {
        return 0
    }

    Push-Location $Path
    try {
        # Get GitHub remote
        $remote = git remote get-url origin 2>$null
        if (-not $remote) { return 0 }

        # Extract owner/repo from GitHub URL
        if ($remote -match 'github\.com[:/](.+)/(.+?)(\.git)?$') {
            $owner = $Matches[1]
            $repo = $Matches[2]

            # Use gh CLI to count merged PRs
            $since = (Get-Date).AddDays(-$Days).ToString("yyyy-MM-dd")
            $prs = gh pr list --repo "$owner/$repo" --state merged --limit 100 --json mergedAt 2>$null |
                   ConvertFrom-Json |
                   Where-Object { $_.mergedAt -ge $since }

            return $prs.Count
        }

        return 0
    } catch {
        return 0
    } finally {
        Pop-Location
    }
}

function Get-AgentSessionCount {
    param(
        [string]$ProjectName,
        [int]$Days
    )

    if (-not (Test-Path $global:JENGO_REFLECTION_LOG)) {
        return 0
    }

    $since = (Get-Date).AddDays(-$Days)
    $content = Get-Content $global:JENGO_REFLECTION_LOG -Raw

    # Look for mentions of project name in reflection log
    # Format: "## YYYY-MM-DD HH:mm UTC - {Title mentioning project}"
    $pattern = "## (\d{4}-\d{2}-\d{2}) .+$ProjectName"
    $matches = [regex]::Matches($content, $pattern, [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)

    $recentSessions = $matches | Where-Object {
        $dateStr = $_.Groups[1].Value
        $sessionDate = [datetime]::ParseExact($dateStr, "yyyy-MM-dd", $null)
        $sessionDate -ge $since
    }

    return $recentSessions.Count
}

function Calculate-ActivityScore {
    param(
        [int]$Commits,
        [int]$PRs,
        [int]$Sessions
    )

    # Weighted scoring
    $commitWeight = 0.4
    $prWeight = 0.4
    $sessionWeight = 0.2

    # Normalize (cap at reasonable maximums)
    $maxCommits = 100
    $maxPRs = 20
    $maxSessions = 10

    $normalizedCommits = [Math]::Min($Commits / $maxCommits, 1.0)
    $normalizedPRs = [Math]::Min($PRs / $maxPRs, 1.0)
    $normalizedSessions = [Math]::Min($Sessions / $maxSessions, 1.0)

    $score = ($normalizedCommits * $commitWeight) +
             ($normalizedPRs * $prWeight) +
             ($normalizedSessions * $sessionWeight)

    return [Math]::Round($score, 2)
}

function Get-LastCommitDate {
    param([string]$Path)

    if (-not (Test-Path (Join-Path $Path ".git"))) {
        return $null
    }

    Push-Location $Path
    try {
        $date = git log -1 --format=%cI 2>$null
        if ($date) {
            return [datetime]::Parse($date)
        }
        return $null
    } catch {
        return $null
    } finally {
        Pop-Location
    }
}

# Main Execution
Write-Host ""
Write-Host "╔════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     PROJECT ACTIVITY TRACKER                   ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""
Write-Host "   Analyzing activity for last $Days days..." -ForegroundColor Gray
Write-Host ""

# Read PROJECT_MASTER_MAP to get project list
if (-not (Test-Path $global:JENGO_PROJECTS_INDEX)) {
    Write-Host "❌ PROJECT_MASTER_MAP.md not found at: $global:JENGO_PROJECTS_INDEX" -ForegroundColor Red
    exit 1
}

$mapContent = Get-Content $global:JENGO_PROJECTS_INDEX -Raw

# Extract project paths using regex
# Looking for: - **Local Path:** `{path}`
$pathPattern = '\*\*Local Path:\*\* `([^`]+)`'
$matches = [regex]::Matches($mapContent, $pathPattern)

$projects = @()

foreach ($match in $matches) {
    $path = $match.Groups[1].Value

    if (-not (Test-Path $path)) {
        continue
    }

    $projectName = Split-Path $path -Leaf

    Write-Host "📊 Analyzing: $projectName" -ForegroundColor Cyan

    $commits = Get-GitCommitCount -Path $path -Days $Days
    $prs = Get-MergedPRCount -Path $path -Days $Days
    $sessions = Get-AgentSessionCount -ProjectName $projectName -Days $Days
    $score = Calculate-ActivityScore -Commits $commits -PRs $prs -Sessions $sessions
    $lastCommit = Get-LastCommitDate -Path $path

    Write-Host "   Commits: $commits | PRs: $prs | Sessions: $sessions | Score: $score" -ForegroundColor Gray

    $projects += [PSCustomObject]@{
        Name = $projectName
        Path = $path
        Commits = $commits
        PRs = $prs
        Sessions = $sessions
        Score = $score
        LastCommit = $lastCommit
    }
}

# Sort by score descending
$projects = $projects | Sort-Object Score -Descending

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host "🏆 Activity Rankings (Last $Days Days)" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host ""

$rank = 1
foreach ($proj in $projects) {
    $medal = switch ($rank) {
        1 { "🥇" }
        2 { "🥈" }
        3 { "🥉" }
        default { "  " }
    }

    $scoreBar = "█" * [Math]::Floor($proj.Score * 20) # 20 chars = 100%
    $lastCommitStr = if ($proj.LastCommit) { $proj.LastCommit.ToString("yyyy-MM-dd") } else { "N/A" }

    Write-Host "   $medal #$rank - $($proj.Name)" -ForegroundColor White
    Write-Host "      Score: $($proj.Score) $scoreBar" -ForegroundColor Cyan
    Write-Host "      Activity: $($proj.Commits) commits, $($proj.PRs) PRs, $($proj.Sessions) sessions" -ForegroundColor Gray
    Write-Host "      Last commit: $lastCommitStr" -ForegroundColor Gray
    Write-Host ""

    $rank++
}

if ($UpdateMap) {
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Yellow
    Write-Host "📝 Updating PROJECT_MASTER_MAP.md..." -ForegroundColor Yellow
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "   ⚠️  This feature is planned for Phase 3" -ForegroundColor Yellow
    Write-Host "   Manual sorting recommended for now" -ForegroundColor Gray
    Write-Host ""
    # TODO: Implement automatic PROJECT_MASTER_MAP reordering
    # Will require parsing, restructuring, and rewriting the file
    # while preserving all metadata and comments
}

Write-Host "✅ Activity tracking complete" -ForegroundColor Green
Write-Host ""

# Export results as JSON for programmatic use
$exportPath = Join-Path $global:JENGO_REGISTRY "activity-scores.json"
$projects | ConvertTo-Json -Depth 10 | Out-File $exportPath -Encoding UTF8
Write-Host "💾 Activity data exported to: $exportPath" -ForegroundColor Gray
Write-Host ""
