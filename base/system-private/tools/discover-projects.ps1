# PROJECT DISCOVERY TOOL
# Version: 1.0
# Created: 2026-06-07
# Purpose: Auto-discover projects in C:\projects and E:\projects, register new ones

<#
.SYNOPSIS
    Discovers projects and registers them in PROJECT_MASTER_MAP.

.DESCRIPTION
    Scans known project directories for:
    - Git repositories (.git folder)
    - Project type indicators (.sln, package.json, composer.json, etc.)
    - Checks against PROJECT_MASTER_MAP for registration status
    - Prompts to register new projects
    - Creates skeleton PROJECT_CONTEXT.md for new projects

.PARAMETER ScanOnly
    Only scan and report, don't prompt for registration

.PARAMETER AutoRegister
    Automatically register all found projects without prompting (use with caution)

.EXAMPLE
    .\discover-projects.ps1
    # Interactive discovery and registration

.EXAMPLE
    .\discover-projects.ps1 -ScanOnly
    # Just report what's found, don't register
#>

param(
    [switch]$ScanOnly,
    [switch]$AutoRegister
)

# Ensure bootstrap has run
if (-not $global:JENGO_PROJECTS_INDEX) {
    Write-Host "⚠️  Bootstrap not run. Loading..." -ForegroundColor Yellow
    . "$PSScriptRoot/jengo-bootstrap.ps1"
}

function Get-ProjectType {
    param([string]$Path)

    $indicators = @{
        'dotnet' = @('*.sln', '*.csproj')
        'node' = @('package.json')
        'wordpress' = @('wp-config.php', 'wp-content')
        'python' = @('requirements.txt', 'pyproject.toml', 'setup.py')
        'php' = @('composer.json')
        'react' = @('package.json') # Will check further
        'vue' = @('package.json')   # Will check further
    }

    $detectedTypes = @()

    # Check .NET
    if ((Get-ChildItem -Path $Path -Filter "*.sln" -ErrorAction SilentlyContinue).Count -gt 0 -or
        (Get-ChildItem -Path $Path -Recurse -Filter "*.csproj" -Depth 2 -ErrorAction SilentlyContinue).Count -gt 0) {
        $detectedTypes += 'dotnet'
    }

    # Check Node.js / React / Vue
    $packageJson = Join-Path $Path "package.json"
    if (Test-Path $packageJson) {
        try {
            $pkg = Get-Content $packageJson | ConvertFrom-Json
            if ($pkg.dependencies.react -or $pkg.devDependencies.react) {
                $detectedTypes += 'react'
            } elseif ($pkg.dependencies.vue -or $pkg.devDependencies.vue) {
                $detectedTypes += 'vue'
            } else {
                $detectedTypes += 'node'
            }
        } catch {
            $detectedTypes += 'node'
        }
    }

    # Check WordPress
    if ((Test-Path (Join-Path $Path "wp-config.php")) -or (Test-Path (Join-Path $Path "wp-content"))) {
        $detectedTypes += 'wordpress'
    }

    # Check Python
    if ((Test-Path (Join-Path $Path "requirements.txt")) -or
        (Test-Path (Join-Path $Path "pyproject.toml")) -or
        (Test-Path (Join-Path $Path "setup.py"))) {
        $detectedTypes += 'python'
    }

    # Check PHP
    if (Test-Path (Join-Path $Path "composer.json")) {
        $detectedTypes += 'php'
    }

    if ($detectedTypes.Count -eq 0) {
        return 'unknown'
    }

    return $detectedTypes -join ', '
}

function Get-GitRemote {
    param([string]$Path)

    Push-Location $Path
    try {
        $remote = git remote get-url origin 2>$null
        return $remote
    } catch {
        return $null
    } finally {
        Pop-Location
    }
}

function Test-ProjectRegistered {
    param([string]$Path)

    if (-not (Test-Path $global:JENGO_PROJECTS_INDEX)) {
        return $false
    }

    $content = Get-Content $global:JENGO_PROJECTS_INDEX -Raw
    $normalizedPath = $Path.Replace('\', '/').ToLower()

    # Check if path appears in PROJECT_MASTER_MAP.md
    return $content.ToLower() -match [regex]::Escape($normalizedPath)
}

function Find-Projects {
    param([string[]]$SearchPaths)

    Write-Host "🔍 Scanning for projects..." -ForegroundColor Cyan
    Write-Host ""

    $projects = @()

    foreach ($searchPath in $SearchPaths) {
        if (-not (Test-Path $searchPath)) {
            Write-Host "   ⚠️  Path not found: $searchPath" -ForegroundColor Yellow
            continue
        }

        Write-Host "   Scanning: $searchPath" -ForegroundColor Gray

        # Get all directories with .git folder (indicating a git repo)
        $gitRepos = Get-ChildItem -Path $searchPath -Directory -ErrorAction SilentlyContinue |
            Where-Object { Test-Path (Join-Path $_.FullName ".git") }

        foreach ($repo in $gitRepos) {
            $projectType = Get-ProjectType -Path $repo.FullName
            $gitRemote = Get-GitRemote -Path $repo.FullName
            $isRegistered = Test-ProjectRegistered -Path $repo.FullName

            $projects += [PSCustomObject]@{
                Name = $repo.Name
                Path = $repo.FullName
                Type = $projectType
                GitRemote = $gitRemote
                IsRegistered = $isRegistered
            }

            $status = if ($isRegistered) { "✅ Registered" } else { "❓ New" }
            Write-Host "      $status - $($repo.Name) ($projectType)" -ForegroundColor $(if ($isRegistered) { "Green" } else { "Yellow" })
        }
    }

    return $projects
}

function Register-NewProject {
    param(
        [PSCustomObject]$Project,
        [switch]$Auto
    )

    Write-Host ""
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
    Write-Host "📦 New Project Found" -ForegroundColor Cyan
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
    Write-Host "   Name: $($Project.Name)" -ForegroundColor White
    Write-Host "   Path: $($Project.Path)" -ForegroundColor Gray
    Write-Host "   Type: $($Project.Type)" -ForegroundColor Gray
    Write-Host "   Git:  $($Project.GitRemote)" -ForegroundColor Gray
    Write-Host ""

    if (-not $Auto) {
        $response = Read-Host "Register this project? (y/n)"
        if ($response -ne 'y') {
            Write-Host "   ⏭️  Skipped" -ForegroundColor Yellow
            return $false
        }
    }

    # Create PROJECT_CONTEXT.md if it doesn't exist
    $contextFile = Join-Path $Project.Path "PROJECT_CONTEXT.md"
    if (-not (Test-Path $contextFile)) {
        Write-Host "   📝 Creating PROJECT_CONTEXT.md..." -ForegroundColor Cyan

        $template = Get-Content "$global:JENGO_SYSTEM/templates/PROJECT_CONTEXT.md" -Raw
        $content = $template.Replace('{PROJECT_NAME}', $Project.Name).
                            Replace('{DATE}', (Get-Date -Format "yyyy-MM-dd")).
                            Replace('{ACTIVE|MAINTENANCE|ARCHIVED}', 'ACTIVE').
                            Replace('{OWNER}', 'the owner').
                            Replace('{One-line description}', 'TODO: Add project description').
                            Replace('{Technology stack}', $Project.Type).
                            Replace('{Absolute path to project}', $Project.Path).
                            Replace('{Repository URL}', $Project.GitRemote)

        $content | Out-File $contextFile -Encoding UTF8
        Write-Host "      ✅ Created skeleton PROJECT_CONTEXT.md" -ForegroundColor Green
        Write-Host "      ⚠️  Please edit and complete: $contextFile" -ForegroundColor Yellow
    }

    # Add entry to PROJECT_MASTER_MAP.md
    Write-Host "   📋 Adding to PROJECT_MASTER_MAP.md..." -ForegroundColor Cyan

    $entry = @"

### $($Project.Name)
- **Local Path:** ``$($Project.Path)``
- **GitHub:** $($Project.GitRemote)
- **Branch:** main
- **ClickUp Board:** TBD
- **Type:** $($Project.Type)
- **Status:** Active development
- **Auto-discovered:** $(Get-Date -Format "yyyy-MM-dd")

"@

    Add-Content -Path $global:JENGO_PROJECTS_INDEX -Value $entry
    Write-Host "      ✅ Registered in PROJECT_MASTER_MAP.md" -ForegroundColor Green

    return $true
}

# Main Execution
Write-Host ""
Write-Host "╔════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     JENGO PROJECT DISCOVERY SYSTEM             ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

$searchPaths = @(
    "C:\projects",
    "E:\projects"
)

$projects = Find-Projects -SearchPaths $searchPaths

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📊 Discovery Summary" -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "   Total projects found: $($projects.Count)" -ForegroundColor White
Write-Host "   Registered: $($projects | Where-Object IsRegistered | Measure-Object | Select-Object -ExpandProperty Count)" -ForegroundColor Green
Write-Host "   New (unregistered): $($projects | Where-Object { -not $_.IsRegistered } | Measure-Object | Select-Object -ExpandProperty Count)" -ForegroundColor Yellow
Write-Host ""

$newProjects = $projects | Where-Object { -not $_.IsRegistered }

if ($newProjects.Count -eq 0) {
    Write-Host "✅ All projects are registered. No action needed." -ForegroundColor Green
    exit 0
}

if ($ScanOnly) {
    Write-Host "🔍 Scan-only mode. Listing unregistered projects:" -ForegroundColor Yellow
    Write-Host ""
    foreach ($proj in $newProjects) {
        Write-Host "   - $($proj.Name) ($($proj.Type))" -ForegroundColor Yellow
        Write-Host "     Path: $($proj.Path)" -ForegroundColor Gray
    }
    exit 0
}

Write-Host "📝 Processing new projects..." -ForegroundColor Cyan

$registeredCount = 0
foreach ($proj in $newProjects) {
    $registered = Register-NewProject -Project $proj -Auto:$AutoRegister
    if ($registered) {
        $registeredCount++
    }
}

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host "✅ Discovery Complete" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host "   Projects registered: $registeredCount / $($newProjects.Count)" -ForegroundColor White
Write-Host ""
