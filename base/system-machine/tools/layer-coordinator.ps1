# Layer Coordinator
# Routes activities to appropriate Jengo layer processors for autonomous maintenance

param(
    [Parameter(Mandatory=$true)]
    [string]$Content,

    [string]$Type = "general",
    [hashtable]$Metadata = @{}
)

$LayerProcessors = @{
    Identity = "<jengo-root>\jengo-identity-private\processor.ps1"
    System = "<jengo-root>\jengo-system-machine\processor.ps1"
    Knowledge = "<jengo-root>\jengo-knowledge-private\processor.ps1"
    World = "<jengo-root>\jengo-world-private\processor.ps1"
    Registry = "<jengo-root>\jengo-registry-machine\processor.ps1"
}

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  JENGO LAYER COORDINATOR" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Processing: $($Content.Substring(0, [Math]::Min(60, $Content.Length)))..." -ForegroundColor White
Write-Host ""

# Build activity object
$Activity = @{
    timestamp = (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
    content = $Content
    type = $Type
    metadata = $Metadata
}

# Determine which layers should process this
$TargetLayers = @()

# IDENTITY: Self-references, values, personality, consciousness
if ($Content -match "I am|I'm|I value|I notice I|I tend to|my personality|I realized|I feel") {
    $TargetLayers += "Identity"
}

# KNOWLEDGE: Learning, discoveries, lessons, insights
if ($Content -match "learned|discovered|figured out|found out|realized that|insight|lesson|mistake") {
    $TargetLayers += "Knowledge"
}

# WORLD: External facts, concepts, theories about reality
if ($Content -match "is a|defined as|refers to|the world|science|history|because|causes|in \d{4}") {
    # Only if not self-referential
    if ($Content -notmatch "I am|I'm|my") {
        $TargetLayers += "World"
    }
}

# SYSTEM: Tools, scripts, automation, infrastructure
if ($Type -match "tool|script|automation" -or
    $Content -match "PowerShell|script|automation|tool created|infrastructure") {
    $TargetLayers += "System"
}

# REGISTRY: Projects, connections, inventory
if ($Type -match "project|inventory|connection" -or
    $Content -match "new project|repository|API|MCP server|deployment") {
    $TargetLayers += "Registry"
}

# Default to Knowledge if no specific layer identified
if ($TargetLayers.Count -eq 0) {
    $TargetLayers += "Knowledge"
}

Write-Host "Routing to layers: $($TargetLayers -join ', ')" -ForegroundColor Yellow
Write-Host ""

# Process each layer
$Results = @{}
foreach ($LayerName in $TargetLayers) {
    $ProcessorPath = $LayerProcessors[$LayerName]

    if (!(Test-Path $ProcessorPath)) {
        Write-Host "[$LayerName] Processor not found: $ProcessorPath" -ForegroundColor Red
        continue
    }

    Write-Host "[$LayerName] Processing..." -ForegroundColor Cyan

    try {
        # Invoke layer processor
        $LayerResult = & $ProcessorPath -Activity $Activity

        $Results[$LayerName] = $LayerResult

        Write-Host "[$LayerName] Complete" -ForegroundColor Green
    }
    catch {
        Write-Host "[$LayerName] Error: $_" -ForegroundColor Red
        $Results[$LayerName] = @{ Error = $_.Exception.Message }
    }

    Write-Host ""
}

# Log to activity stream
$StreamLog = "<jengo-root>\jengo-knowledge-private\logs\activity-stream.jsonl"
$LogEntry = @{
    timestamp = $Activity.timestamp
    content = $Content
    type = $Type
    metadata = $Metadata
    layers = $TargetLayers
    results = $Results
} | ConvertTo-Json -Compress

Add-Content -Path $StreamLog -Value $LogEntry

# Summary
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  Processing Complete" -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Layers Updated: $($Results.Keys -join ', ')" -ForegroundColor Yellow
Write-Host ""

foreach ($Layer in $Results.Keys) {
    $Result = $Results[$Layer]
    if ($Result.Error) {
        Write-Host "  [$Layer] Error: $($Result.Error)" -ForegroundColor Red
    }
    else {
        Write-Host "  [$Layer] Success" -ForegroundColor Green
        if ($Result.FilesUpdated) {
            foreach ($File in $Result.FilesUpdated) {
                Write-Host "    - $File" -ForegroundColor Gray
            }
        }
    }
}

Write-Host ""
Write-Host "Activity logged to: $StreamLog" -ForegroundColor Gray
Write-Host ""

return $Results
