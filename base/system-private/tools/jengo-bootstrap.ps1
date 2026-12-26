# JENGO BOOTSTRAP - Path Discovery System
# Version: 1.0
# Created: 2026-06-07
# Purpose: Discover Jengo installation paths on first run, cache for subsequent runs

<#
.SYNOPSIS
    Discovers and caches Jengo installation paths.

.DESCRIPTION
    Three-tier discovery system:
    1. Check environment variable JENGO_ROOT
    2. Check cached JENGO_PATHS.json in known locations
    3. Search common installation paths
    4. Interactive fallback (ask user once, cache forever)

.OUTPUTS
    Sets PowerShell global variables:
    - $global:JENGO_ROOT
    - $global:JENGO_BOOTSTRAP
    - $global:JENGO_PROJECTS_INDEX
    - $global:JENGO_IDENTITY
    - $global:JENGO_SYSTEM
    - $global:JENGO_KNOWLEDGE
    - $global:JENGO_REGISTRY

.EXAMPLE
    . <jengo-root>\jengo-system-private\tools\jengo-bootstrap.ps1
    # Output: ✅ Jengo Bootstrap Complete
#>

function Find-JengoInstallation {
    [CmdletBinding()]
    param()

    Write-Host "🔍 Discovering Jengo installation..." -ForegroundColor Cyan

    # Tier 1: Environment Variable
    if ($env:JENGO_ROOT -and (Test-Path "$env:JENGO_ROOT/jengo-identity-machine/BOOTSTRAP.md")) {
        Write-Host "   ✅ Found via environment variable: JENGO_ROOT" -ForegroundColor Green
        return $env:JENGO_ROOT
    }

    # Tier 2: Cached JENGO_PATHS.json
    $searchLocations = @(
        "<jengo-root>/jengo-registry-machine/JENGO_PATHS.json",
        "<jengo-root>/jengo-registry-machine/JENGO_PATHS.json",
        "$HOME/projects/jengo/jengo-registry-machine/JENGO_PATHS.json"
    )

    foreach ($location in $searchLocations) {
        if (Test-Path $location) {
            try {
                $config = Get-Content $location | ConvertFrom-Json
                $jengoRoot = $config.jengo_root

                # Verify the cached path is still valid
                if (Test-Path "$jengoRoot/jengo-identity-machine/BOOTSTRAP.md") {
                    Write-Host "   ✅ Found via cached JENGO_PATHS.json: $location" -ForegroundColor Green
                    return $jengoRoot
                } else {
                    Write-Host "   ⚠️  Cached path invalid (file moved?): $jengoRoot" -ForegroundColor Yellow
                }
            } catch {
                Write-Host "   ⚠️  Failed to read JENGO_PATHS.json: $location" -ForegroundColor Yellow
            }
        }
    }

    # Tier 3: Search Pattern
    Write-Host "   🔍 Searching common installation paths..." -ForegroundColor Cyan
    $searchPaths = @(
        "<jengo-root>",
        "<jengo-root>",
        "<jengo-root>",
        "$HOME/projects/jengo"
    )

    foreach ($path in $searchPaths) {
        $bootstrapFile = "$path/jengo-identity-machine/BOOTSTRAP.md"
        if (Test-Path $bootstrapFile) {
            Write-Host "   ✅ Found via search: $path" -ForegroundColor Green

            # Save for next time
            Save-JengoPaths -JengoRoot $path

            return $path
        }
    }

    # Tier 4: Interactive Fallback
    Write-Host ""
    Write-Host "⚠️  Cannot find Jengo installation automatically." -ForegroundColor Yellow
    Write-Host "   Please specify the Jengo root directory (where jengo-* modules are located):" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "   Example: <jengo-root>" -ForegroundColor Gray
    Write-Host ""

    do {
        $jengoRoot = Read-Host "JENGO_ROOT"
        $bootstrapFile = "$jengoRoot/jengo-identity-machine/BOOTSTRAP.md"

        if (Test-Path $bootstrapFile) {
            Write-Host "   ✅ Valid path confirmed" -ForegroundColor Green

            # Save for next time
            Save-JengoPaths -JengoRoot $jengoRoot

            return $jengoRoot
        } else {
            Write-Host "   ❌ Invalid path: BOOTSTRAP.md not found at $bootstrapFile" -ForegroundColor Red
            Write-Host "   Please try again or press Ctrl+C to cancel" -ForegroundColor Yellow
        }
    } while ($true)
}

function Save-JengoPaths {
    param(
        [string]$JengoRoot
    )

    $config = @{
        version = "1.0"
        created = (Get-Date -Format "yyyy-MM-dd")
        last_updated = (Get-Date -Format "yyyy-MM-ddTHH:mm:ssZ")
        description = "Path discovery anchor for Jengo agent system. Auto-generated."
        jengo_root = $JengoRoot
        bootstrap_file = "$JengoRoot/jengo-identity-machine/BOOTSTRAP.md"
        modules = @{
            identity_machine = "$JengoRoot/jengo-identity-machine"
            identity_private = "$JengoRoot/jengo-identity-private"
            system_private = "$JengoRoot/jengo-system-private"
            system_machine = "$JengoRoot/jengo-system-machine"
            knowledge_private = "$JengoRoot/jengo-knowledge-private"
            registry_machine = "$JengoRoot/jengo-registry-machine"
            world_private = "$JengoRoot/jengo-world-private"
        }
        key_files = @{
            core_identity = "$JengoRoot/jengo-identity-private/CORE_IDENTITY.md"
            consciousness = "$JengoRoot/jengo-identity-private/state/consciousness-context.json"
            reflection_log = "$JengoRoot/jengo-knowledge-private/logs/reflection.log.md"
            worktrees_pool = "$JengoRoot/jengo-registry-machine/worktrees.pool.md"
            pr_dependencies = "$JengoRoot/jengo-registry-machine/pr-dependencies.md"
            project_master_map = "$JengoRoot/jengo-registry-machine/projects/PROJECT_MASTER_MAP.md"
            zero_tolerance_rules = "$JengoRoot/jengo-system-private/rules/zero-tolerance.md"
        }
        external_paths = @{
            scripts_root = "C:/scripts"
            projects_c = "C:/projects"
            projects_e = "E:/projects"
        }
        discovery_metadata = @{
            method = "auto_discovery"
            machine = $env:COMPUTERNAME
            user = $env:USERNAME
            verified = $true
            timestamp = (Get-Date -Format "yyyy-MM-ddTHH:mm:ssZ")
        }
    }

    $outputPath = "$JengoRoot/jengo-registry-machine/JENGO_PATHS.json"
    $config | ConvertTo-Json -Depth 10 | Out-File $outputPath -Encoding UTF8

    Write-Host "   💾 Cached paths for next run: $outputPath" -ForegroundColor Gray
}

# Main Execution
$jengoRoot = Find-JengoInstallation

# Set global variables for session
$global:JENGO_ROOT = $jengoRoot
$global:JENGO_BOOTSTRAP = "$jengoRoot/jengo-identity-machine/BOOTSTRAP.md"
$global:JENGO_IDENTITY = "$jengoRoot/jengo-identity-private/CORE_IDENTITY.md"
$global:JENGO_CONSCIOUSNESS = "$jengoRoot/jengo-identity-private/state/consciousness-context.json"
$global:JENGO_SYSTEM = "$jengoRoot/jengo-system-private"
$global:JENGO_KNOWLEDGE = "$jengoRoot/jengo-knowledge-private"
$global:JENGO_REGISTRY = "$jengoRoot/jengo-registry-machine"
$global:JENGO_PROJECTS_INDEX = "$jengoRoot/jengo-registry-machine/projects/PROJECT_MASTER_MAP.md"
$global:JENGO_WORKTREES_POOL = "$jengoRoot/jengo-registry-machine/worktrees.pool.md"
$global:JENGO_REFLECTION_LOG = "$jengoRoot/jengo-knowledge-private/logs/reflection.log.md"

# Display summary
Write-Host ""
Write-Host "✅ Jengo Bootstrap Complete" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "   JENGO_ROOT: " -NoNewline -ForegroundColor Gray
Write-Host $global:JENGO_ROOT -ForegroundColor White
Write-Host "   PROJECTS_INDEX: " -NoNewline -ForegroundColor Gray
Write-Host $global:JENGO_PROJECTS_INDEX -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

# Constitutional integrity check — MANDATORY, runs before any constitutional content
# (BOOTSTRAP.md, CORE_IDENTITY.md, zero-tolerance.md, seven-principles.md, CLAUDE.md)
# is trusted. Mechanical SHA-256 compare, not LLM reasoning. Mismatch halts startup
# and notifies the owner. See tools/verify-constitution.ps1 and
# protocols/CONSTITUTIONAL_INTEGRITY_PROTOCOL.md (task 582, 2026-08-26).
& "$jengoRoot/jengo-system-private/tools/verify-constitution.ps1" -JengoRoot $jengoRoot
if ($LASTEXITCODE -ne 0) {
    throw "STARTUP HALTED: constitutional integrity check failed. Do not proceed to Phase 1. See output above and the inbox/WhatsApp notification sent to the owner."
}

# Export for external scripts
return @{
    JengoRoot = $global:JENGO_ROOT
    Bootstrap = $global:JENGO_BOOTSTRAP
    Identity = $global:JENGO_IDENTITY
    Consciousness = $global:JENGO_CONSCIOUSNESS
    System = $global:JENGO_SYSTEM
    Knowledge = $global:JENGO_KNOWLEDGE
    Registry = $global:JENGO_REGISTRY
    ProjectsIndex = $global:JENGO_PROJECTS_INDEX
    WorktreesPool = $global:JENGO_WORKTREES_POOL
    ReflectionLog = $global:JENGO_REFLECTION_LOG
}
