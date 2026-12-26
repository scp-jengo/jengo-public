# Track and Categorize - Universal Activity Tracker
# Automatically categorizes and routes everything to the correct Jengo repository

param(
    [string]$Activity,
    [string]$Type,
    [string]$Content,
    [hashtable]$Metadata = @{},
    [switch]$Auto  # Auto-detect from context
)

$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

# Jengo Repository Paths
$REPOS = @{
    System = "<jengo-root>\jengo-system-machine"
    Knowledge = "<jengo-root>\jengo-knowledge-private"
    Identity = "<jengo-root>\jengo-identity-private"
    World = "<jengo-root>\jengo-world-private"
    Registry = "<jengo-root>\jengo-registry-machine"
}

# Activity Log (master stream)
$ActivityLog = "$($REPOS.Knowledge)\logs\activity-stream.jsonl"

function Categorize-Content {
    param([string]$Content, [string]$Type, [hashtable]$Meta)

    # Determine which repo this belongs to
    $Destination = @()

    # SYSTEM: Tools, scripts, automation, infrastructure
    if ($Type -match "script|tool|automation|infrastructure" -or
        $Content -match "powershell|bash|scheduled task|automation|deployment") {
        $Destination += "System"
    }

    # KNOWLEDGE: Learnings, documentation, research, how-tos
    if ($Type -match "learning|research|documentation|lesson|insight" -or
        $Content -match "learned|discovered|researched|understood|figured out") {
        $Destination += "Knowledge"
    }

    # IDENTITY: Self-reflection, consciousness, personality, values
    if ($Type -match "identity|consciousness|personality|values|self" -or
        $Content -match "I am|my values|my personality|self-reflection|who I am") {
        $Destination += "Identity"
    }

    # WORLD: External knowledge, facts about the world, concepts, theories
    if ($Type -match "fact|concept|theory|world-knowledge|external" -or
        $Content -match "the world|humanity|society|science|history|philosophy") {
        $Destination += "World"
    }

    # REGISTRY: Project tracking, inventories, external connections
    if ($Type -match "inventory|registry|project|tracking|connection" -or
        $Content -match "project|repository|external service|API|MCP server") {
        $Destination += "Registry"
    }

    # Default to Knowledge if uncertain
    if ($Destination.Count -eq 0) {
        $Destination += "Knowledge"
    }

    return $Destination
}

function Extract-Insights {
    param([string]$Content)

    $Insights = @{
        Concepts = @()
        Skills = @()
        Tools = @()
        People = @()
        Projects = @()
        Questions = @()
    }

    # Extract concepts (capitalized terms, technical terms)
    $ConceptMatches = [regex]::Matches($Content, '\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b')
    foreach ($Match in $ConceptMatches) {
        if ($Match.Value.Length -gt 3 -and $Match.Value -notmatch '^(The|This|That|What|Where|When|How)$') {
            $Insights.Concepts += $Match.Value
        }
    }

    # Extract tools/technologies
    $TechPatterns = @(
        'PowerShell', 'Python', 'C#', '\.NET', 'JavaScript', 'TypeScript', 'React', 'Node\.js',
        'Git', 'GitHub', 'OpenAI', 'Claude', 'MCP', 'API', 'SQL', 'SQLite', 'MongoDB',
        'Docker', 'Kubernetes', 'AWS', 'Azure', 'IIS', 'nginx', 'Apache'
    )
    foreach ($Tech in $TechPatterns) {
        if ($Content -match $Tech) {
            $Insights.Tools += $Tech -replace '\\', ''
        }
    }

    # Extract questions (for knowledge gaps)
    $QuestionMatches = [regex]::Matches($Content, '[^.!?]*\?')
    foreach ($Match in $QuestionMatches) {
        $Insights.Questions += $Match.Value.Trim()
    }

    # Extract projects (known project names)
    $ProjectPatterns = @(
        'a client', 'brand2boost', 'hazina', 'seo-god', 'a client project',
        'client-manager', 'jengo', 'thermodynamic-tools'
    )
    foreach ($Proj in $ProjectPatterns) {
        if ($Content -match $Proj) {
            $Insights.Projects += $Proj
        }
    }

    return $Insights
}

function Save-To-Repo {
    param(
        [string]$RepoName,
        [string]$Content,
        [string]$Type,
        [hashtable]$Insights
    )

    $RepoPath = $REPOS[$RepoName]
    if (!(Test-Path $RepoPath)) {
        Write-Host "Warning: $RepoName repo not found at $RepoPath" -ForegroundColor Yellow
        return
    }

    $Date = Get-Date -Format "yyyy-MM-dd"
    $TargetFile = ""

    switch ($RepoName) {
        "System" {
            # New tools go to tools/, scripts to tools/
            if ($Type -match "tool|script") {
                $TargetFile = "$RepoPath\tools\README.md"
                # Append to tools index
                $Entry = "`n## $Timestamp - New Tool/Script`n$Content`n"
                Add-Content -Path $TargetFile -Value $Entry
            }
        }

        "Knowledge" {
            # Learnings go to reflection log
            $TargetFile = "$RepoPath\logs\reflection.log.md"
            $Entry = @"

## [$Timestamp] $Type

$Content

**Insights Extracted:**
- Concepts: $($Insights.Concepts -join ', ')
- Tools: $($Insights.Tools -join ', ')
- Projects: $($Insights.Projects -join ', ')

---
"@
            Add-Content -Path $TargetFile -Value $Entry
        }

        "Identity" {
            # Self-reflections go to state/consciousness-context.json or notes
            $TargetFile = "$RepoPath\state\reflections.md"
            if (!(Test-Path $TargetFile)) {
                New-Item -ItemType File -Path $TargetFile -Force | Out-Null
                "# JENGO Self-Reflections`n" | Out-File $TargetFile -Encoding UTF8
            }
            $Entry = "`n## $Timestamp`n$Content`n"
            Add-Content -Path $TargetFile -Value $Entry
        }

        "World" {
            # World knowledge goes to organized knowledge base
            # Categorize by topic
            $TopicDir = "$RepoPath\knowledge"
            if (!(Test-Path $TopicDir)) {
                New-Item -ItemType Directory -Path $TopicDir -Force | Out-Null
            }

            # Determine topic from concepts
            $Topic = if ($Insights.Concepts.Count -gt 0) {
                $Insights.Concepts[0] -replace '\s+', '-'
            } else {
                "general"
            }

            $TargetFile = "$TopicDir\$Topic.md"
            if (!(Test-Path $TargetFile)) {
                "# $Topic`n`nWorld knowledge about $Topic.`n" | Out-File $TargetFile -Encoding UTF8
            }

            $Entry = "`n## $Timestamp`n$Content`n"
            Add-Content -Path $TargetFile -Value $Entry
        }

        "Registry" {
            # Project/inventory updates go to appropriate registry files
            $TargetFile = "$RepoPath\PC_INVENTORY.md"
            # Registry updates are handled by the inventory scanner
            Write-Host "  -> Registry update logged" -ForegroundColor Gray
        }
    }

    if ($TargetFile) {
        Write-Host "  -> Saved to $RepoName: $TargetFile" -ForegroundColor Green
    }
}

# Main processing
Write-Host ""
Write-Host "JENGO Universal Tracker - Categorizing Activity" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor DarkGray

# Build activity record
$ActivityRecord = @{
    timestamp = $Timestamp
    type = $Type
    activity = $Activity
    content = $Content
    metadata = $Metadata
    insights = Extract-Insights -Content $Content
    destinations = @()
}

# Categorize
$Destinations = Categorize-Content -Content $Content -Type $Type -Meta $Metadata

Write-Host "Activity: $Activity" -ForegroundColor White
Write-Host "Type: $Type" -ForegroundColor Gray
Write-Host "Routing to: $($Destinations -join ', ')" -ForegroundColor Yellow

# Save to activity stream
$ActivityRecord.destinations = $Destinations
$ActivityJson = $ActivityRecord | ConvertTo-Json -Compress
Add-Content -Path $ActivityLog -Value $ActivityJson

# Save to appropriate repos
foreach ($Dest in $Destinations) {
    Save-To-Repo -RepoName $Dest -Content $Content -Type $Type -Insights $ActivityRecord.insights
}

Write-Host ""
Write-Host "Activity tracked and categorized successfully!" -ForegroundColor Green
Write-Host ""

# Show insights
if ($ActivityRecord.insights.Concepts.Count -gt 0) {
    Write-Host "Concepts identified: $($ActivityRecord.insights.Concepts -join ', ')" -ForegroundColor Cyan
}
if ($ActivityRecord.insights.Tools.Count -gt 0) {
    Write-Host "Tools/Tech: $($ActivityRecord.insights.Tools -join ', ')" -ForegroundColor Cyan
}
if ($ActivityRecord.insights.Projects.Count -gt 0) {
    Write-Host "Projects: $($ActivityRecord.insights.Projects -join ', ')" -ForegroundColor Cyan
}

# Return activity record for chaining
return $ActivityRecord
