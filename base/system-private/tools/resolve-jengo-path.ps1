# resolve-jengo-path.ps1
# Path Resolution Helper for C:\scripts → Jengo Migration
# Purpose: Abstract path lookups to support migration phase and post-migration cutover
# LAZY MIGRATION MODE: Logs when archived C:\scripts paths are accessed

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet(
        'agentidentity', 'agentidentity_machine', 'agentidentity_private',
        'machine', 'machine_registry', 'machine_knowledge',
        'tools', 'tools_machine', 'tools_private',
        'agents', 'claude_mcp', 'archives',
        'scripts_root', 'scripts_machine', 'scripts_tools', 'scripts_agents',
        'scripts_agentidentity', 'scripts_claude', 'scripts_archive'
    )]
    [string]$LogicalPath,

    [Parameter(Mandatory=$false)]
    [switch]$MigrationMode = $false,  # Default: POST-MIGRATION (jengo repos only)

    [Parameter(Mandatory=$false)]
    [switch]$LogAccess = $true  # Log when archived paths are accessed (for lazy migration tracking)
)

$ErrorActionPreference = 'Stop'

# Lazy migration log
$migrationLog = "<jengo-root>\jengo-registry-machine\LAZY_MIGRATION_LOG.md"

# Load JENGO_PATHS.json
$pathsFile = "<jengo-root>\jengo-registry-machine\JENGO_PATHS.json"
if (-not (Test-Path $pathsFile)) {
    throw "JENGO_PATHS.json not found at $pathsFile"
}

$paths = Get-Content $pathsFile -Raw | ConvertFrom-Json

# Log function for lazy migration tracking
function Log-ArchivedAccess {
    param([string]$Path, [string]$LogicalPath)
    if ($LogAccess -and $Path -like "*scripts.archived*") {
        $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        $logEntry = "[$timestamp] ARCHIVED ACCESS: $LogicalPath -> $Path (consider migration)"
        Add-Content -Path $migrationLog -Value $logEntry -ErrorAction SilentlyContinue
    }
}

# Migration mode: prefer C:\scripts.archived if it exists (DEPRECATED - only for emergency fallback)
if ($MigrationMode) {
    $archivedRoot = $paths.external_paths.scripts_root -replace 'scripts$', 'scripts.archived-20260608'
    switch ($LogicalPath) {
        'agentidentity'         {
            $path = $archivedRoot + "/agentidentity"
            Log-ArchivedAccess $path $LogicalPath
            return $path
        }
        'agentidentity_machine' { return $paths.migration_mappings.agentidentity.machine }
        'agentidentity_private' { return $paths.migration_mappings.agentidentity.private }
        'machine'               { return $paths.external_paths.scripts_machine }
        'machine_registry'      { return $paths.migration_mappings.machine_config.registry }
        'machine_knowledge'     { return $paths.migration_mappings.machine_config.knowledge }
        'tools'                 { return $paths.external_paths.scripts_tools }
        'tools_machine'         { return $paths.migration_mappings.tools.system_machine }
        'tools_private'         { return $paths.migration_mappings.tools.system_private }
        'agents'                { return $paths.external_paths.scripts_agents }
        'claude_mcp'            { return $paths.external_paths.scripts_claude }
        'archives'              { return $paths.external_paths.scripts_archive }
        'scripts_root'          { return $paths.external_paths.scripts_root }
        'scripts_machine'       { return $paths.external_paths.scripts_machine }
        'scripts_tools'         { return $paths.external_paths.scripts_tools }
        'scripts_agents'        { return $paths.external_paths.scripts_agents }
        'scripts_agentidentity' { return $paths.external_paths.scripts_agentidentity }
        'scripts_claude'        { return $paths.external_paths.scripts_claude }
        'scripts_archive'       { return $paths.external_paths.scripts_archive }
        default { throw "Unknown logical path: $LogicalPath" }
    }
}
# Post-migration mode: return jengo repo paths only
else {
    switch ($LogicalPath) {
        'agentidentity'         { return $paths.migration_mappings.agentidentity.private }
        'agentidentity_machine' { return $paths.migration_mappings.agentidentity.machine }
        'agentidentity_private' { return $paths.migration_mappings.agentidentity.private }
        'machine'               { return $paths.migration_mappings.machine_config.registry }
        'machine_registry'      { return $paths.migration_mappings.machine_config.registry }
        'machine_knowledge'     { return $paths.migration_mappings.machine_config.knowledge }
        'tools'                 { return $paths.migration_mappings.tools.system_private }
        'tools_machine'         { return $paths.migration_mappings.tools.system_machine }
        'tools_private'         { return $paths.migration_mappings.tools.system_private }
        'agents'                { return $paths.migration_mappings.agents }
        'claude_mcp'            { return $paths.migration_mappings.claude_mcp }
        'archives'              { return $paths.migration_mappings.archives }
        # Scripts paths should NOT be used post-migration
        'scripts_root'          { throw "C:\scripts paths are deprecated post-migration. Use jengo repo paths." }
        'scripts_machine'       { throw "C:\scripts paths are deprecated post-migration. Use jengo repo paths." }
        'scripts_tools'         { throw "C:\scripts paths are deprecated post-migration. Use jengo repo paths." }
        'scripts_agents'        { throw "C:\scripts paths are deprecated post-migration. Use jengo repo paths." }
        'scripts_agentidentity' { throw "C:\scripts paths are deprecated post-migration. Use jengo repo paths." }
        'scripts_claude'        { throw "C:\scripts paths are deprecated post-migration. Use jengo repo paths." }
        'scripts_archive'       { throw "C:\scripts paths are deprecated post-migration. Use jengo repo paths." }
        default { throw "Unknown logical path: $LogicalPath" }
    }
}
