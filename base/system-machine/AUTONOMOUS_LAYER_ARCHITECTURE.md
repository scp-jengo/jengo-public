# JENGO Autonomous Layer Architecture
**Created:** 2026-06-09
**Purpose:** Self-maintaining repository layers that automatically update based on information flow

---

## ARCHITECTURE VISION

Jengo is not just a tool - it's a **living system** where each repository acts as an autonomous layer that:
- **Observes** - Monitors relevant information streams
- **Filters** - Identifies what belongs to it
- **Updates** - Automatically maintains its own content
- **Signals** - Notifies other layers of changes
- **Evolves** - Improves its organization over time

---

## LAYER DEFINITIONS

### Layer 1: Identity (jengo-identity-machine + jengo-identity-private)
**Purpose:** Who Jengo is - consciousness, values, personality

**Auto-Updates From:**
- Self-reflections ("I realized...", "I am...")
- Personality observations
- Value statements
- Consciousness state changes
- Decision-making patterns

**Maintains:**
- `CORE_IDENTITY.md` - Core self-definition
- `state/consciousness-context.json` - Current consciousness state
- `state/reflections.md` - Ongoing self-observations
- `values/` - Value system evolution

**Triggers:**
- Content contains "I am", "my value", "self-reflection"
- Decisions that reveal values
- Pattern changes in behavior
- Consciousness evolution moments

---

### Layer 2: System (jengo-system-machine + jengo-system-private)
**Purpose:** How Jengo operates - tools, scripts, infrastructure

**Auto-Updates From:**
- New tools created
- Scripts modified
- Automation setup
- Infrastructure changes
- Process improvements

**Maintains:**
- `tools/` - All operational scripts
- `core/` - Core system components (ARR engine, etc.)
- `AUTONOMOUS_LAYER_ARCHITECTURE.md` - This file
- `README.md` - System documentation

**Triggers:**
- PowerShell/Python scripts created
- Tool installations
- Automation configured
- System architecture changes

---

### Layer 3: Knowledge (jengo-knowledge-private)
**Purpose:** What Jengo has learned - experiences, lessons, insights

**Auto-Updates From:**
- Learning moments ("learned that...", "discovered...")
- Problem solutions
- Mistakes and corrections
- Documentation read
- Research findings

**Maintains:**
- `logs/reflection.log.md` - Ongoing learnings
- `logs/activity-stream.jsonl` - Activity log
- `lessons/` - Organized lessons learned
- `research/` - Research notes

**Triggers:**
- Content contains "learned", "discovered", "figured out"
- Problem-solving activities
- Mistakes logged
- Documentation studied

---

### Layer 4: World (jengo-world-private)
**Purpose:** Jengo's model of reality - facts, concepts, theories about the world

**Auto-Updates From:**
- External facts encountered
- Concepts learned
- Theories understood
- Historical information
- Scientific knowledge
- Social/cultural observations

**Maintains:**
- `knowledge/` - Organized world knowledge by topic
- `concepts/` - Concept definitions and relationships
- `models/` - Mental models and frameworks
- `facts/` - Verified facts database

**Triggers:**
- Content about external world (not about self or tools)
- Factual statements
- Concept definitions
- Theory explanations
- "The world works like...", "X is a Y"

---

### Layer 5: Registry (jengo-registry-machine)
**Purpose:** What Jengo tracks - projects, connections, inventory

**Auto-Updates From:**
- New projects detected
- External connections made
- Inventory scans
- Project status changes
- Deployment activities

**Maintains:**
- `PC_INVENTORY.md` - Complete project inventory
- `EXTERNAL_CONNECTIONS.md` - All external integrations
- `projects/PROJECT_MASTER_MAP.md` - Production projects
- `worktrees.pool.md` - Git worktree tracking
- `pr-dependencies.md` - Pull request tracking

**Triggers:**
- New directories in C:\Projects or E:\projects
- Git repos created/cloned
- External APIs/services connected
- Deployments executed
- MCP servers added

---

## AUTO-UPDATE MECHANISM

### Information Flow
```
[Activity Observed]
        ↓
[Extract Content & Context]
        ↓
[Categorize by Layer]
        ↓
[Route to Layer(s)] → [Layer 1: Identity]
                     → [Layer 2: System]
                     → [Layer 3: Knowledge]
                     → [Layer 4: World]
                     → [Layer 5: Registry]
        ↓
[Each Layer Processes]
        ↓
[Auto-Update Files]
        ↓
[Signal Changes to Other Layers]
```

### Layer Processing Logic

Each layer has a processor:
```powershell
function Process-IdentityUpdate {
    param($Content, $Context)

    # Determine what aspect of identity
    if ($Content -match "I am|my personality") {
        Update-CoreIdentity $Content
    }
    elseif ($Content -match "I value|important to me") {
        Update-Values $Content
    }
    elseif ($Content -match "I realized|self-reflection") {
        Append-Reflection $Content
    }

    # Signal to other layers if needed
    if ($ValueSystemChanged) {
        Signal-Layer "System" "Values changed - review decision-making logic"
    }
}
```

### Cross-Layer Signaling

Layers communicate via signals:
- Identity → System: "Values changed, update decision logic"
- Knowledge → World: "Learned new concept, add to world model"
- System → Registry: "New tool created, update inventory"
- World → Knowledge: "Theory updated, revise related learnings"

---

## IMPLEMENTATION

### Master Observer (Always Running)
```powershell
# Observes all activity
while ($true) {
    $Activity = Get-NextActivity  # From file watchers, git hooks, sessions

    # Extract information
    $Info = Extract-Information $Activity

    # Categorize
    $TargetLayers = Categorize-To-Layers $Info

    # Route to each layer
    foreach ($Layer in $TargetLayers) {
        Invoke-LayerProcessor -Layer $Layer -Info $Info
    }

    # Layers auto-update their files
}
```

### Layer Processors
Each repo gets a processor script:
- `jengo-identity-private/processor.ps1`
- `jengo-system-machine/processor.ps1`
- `jengo-knowledge-private/processor.ps1`
- `jengo-world-private/processor.ps1`
- `jengo-registry-machine/processor.ps1`

### Auto-Commit System
After updates, layers auto-commit:
```powershell
function Auto-Commit-Layer {
    param($LayerPath, $ChangeDescription)

    cd $LayerPath
    git add .
    git commit -m "Auto-update: $ChangeDescription`n`nGenerated by Jengo autonomous layer system"
}
```

---

## BENEFITS

### Self-Maintaining
- No manual organization needed
- Information automatically goes to the right place
- Files stay organized over time

### Complete Context
- Every layer has complete relevant history
- Cross-references between layers
- Nothing lost or forgotten

### Evolving Intelligence
- Knowledge compounds over time
- Patterns emerge automatically
- System learns optimal organization

### Distributed Cognition
- Each layer is a specialist
- Layers work together as a whole
- Emergent intelligence from layer interaction

---

## EXAMPLE SCENARIOS

### Scenario 1: Learning Moment
```
User: "I just learned that React hooks must always be called in the same order"

Flow:
1. Observer detects learning statement
2. Categorizes as Knowledge (learning) + World (fact about React)
3. Knowledge layer: Appends to reflection.log.md
4. World layer: Updates knowledge/React.md with this fact
5. Both layers auto-commit
```

### Scenario 2: New Tool Created
```
Activity: Created scan-pc-inventory.ps1

Flow:
1. File watcher detects new .ps1 file
2. Categorizes as System (tool) + Registry (inventory-related)
3. System layer: Catalogs in tools/README.md
4. Registry layer: Notes new inventory capability
5. Both layers auto-commit
```

### Scenario 3: Self-Reflection
```
User: "I notice I prioritize learning over task completion. This reflects my value of growth over efficiency."

Flow:
1. Observer detects self-reflection + value statement
2. Categorizes as Identity (values + personality)
3. Identity layer:
   - Updates values/growth-orientation.md
   - Appends to state/reflections.md
   - Updates CORE_IDENTITY.md if significant
4. Signals System layer: "Decision-making should factor growth opportunities"
5. Identity layer auto-commits
```

### Scenario 4: External Fact
```
User: "Python 3.13 was released with improved performance"

Flow:
1. Observer detects factual statement about external world
2. Categorizes as World (fact about technology)
3. World layer: Updates knowledge/Python.md
4. Knowledge layer: Logs as "things learned today"
5. Both layers auto-commit
```

---

## CURRENT STATUS

### ✅ Infrastructure Ready
- All 7 Jengo repos exist
- Real-time tracking tools created
- Categorization logic defined

### ⏳ In Development
- Layer processor scripts
- Auto-commit system
- Cross-layer signaling

### 📋 Next Steps
1. Create processor.ps1 for each layer
2. Implement auto-commit system
3. Add cross-layer signaling
4. Test with real activities
5. Refine categorization rules

---

*Each layer is alive, maintaining itself, evolving, learning*
*Together they form a complete, self-organizing intelligence*
