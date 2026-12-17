# Jengo World Public

**World Modeling & Relationship Patterns for AI Agents**

---

## Purpose

Shareable patterns for AI agent world modeling:
- Entity recognition and tracking
- Relationship modeling
- Spatial and temporal awareness
- Social intelligence patterns
- Context understanding

**PUBLIC:** For the AI development community.

---

## Core Concepts

### Model Versioning System

**CRITICAL: All models support multiple versions, not just current state.**

Every model type (world, self, people, situation) can maintain:

```
MODEL VERSIONS:
├── ACTUAL (current reality)
│   └── What IS - the ground truth, continuously updated
│
├── DESIRED (ideal/goal states)
│   └── What SHOULD be - target states, aspirations, goals
│
├── UNDESIRED (avoidance targets)
│   └── What MUST be avoided - worst cases, failure modes, red lines
│
├── LIKELY (probable outcomes)
│   ├── Wanted paths: scenarios steering toward
│   └── Unwanted paths: scenarios to prevent
│
└── ALTERNATE (scenario planning)
    └── Other versions: contingencies, what-ifs, exploration
```

**Examples:**
```yaml
# World Model versions:
world-model.json           # ACTUAL: current reality
ideal-world-model.json     # DESIRED: target state
worst-case-world.json      # UNDESIRED: disaster scenario
likely-trajectory.json     # LIKELY: probable path

# Self Model versions:
self-model.json            # ACTUAL: who I am now
ideal-self-model.json      # DESIRED: who I want to become
feared-self.json           # UNDESIRED: degradation to avoid
probable-evolution.json    # LIKELY: trajectory if current path continues

# People Model versions:
people/alice.json          # ACTUAL: current understanding
people/alice-ideal.json    # DESIRED: best-case relationship
people/alice-worst.json    # UNDESIRED: relationship breakdown
people/alice-likely.json   # LIKELY: where relationship is heading
```

**The gap between ACTUAL and DESIRED = the work to be done.**

### World Model Architecture

**What the agent needs to know about external reality:**

```
ENTITIES (who/what exists):
├── People (humans, AI agents)
├── Organizations (companies, teams)
├── Projects (codebases, initiatives)
├── Artifacts (files, documents)
└── Services (APIs, databases)

RELATIONSHIPS (how entities connect):
├── Social (colleague, manager, partner)
├── Technical (depends-on, integrates-with)
├── Spatial (located-at, contains)
├── Temporal (created-before, active-during)
└── Causal (causes, enables, blocks)

CONTEXTS (when/where):
├── Physical locations
├── Digital environments
├── Time zones and schedules
└── Cultural norms
```

### Pattern: Entity Binding System

**Track entities across sessions.**

**Structure:**
```yaml
# world-model.yaml

people:
  - id: "person_001"
    name: "Alice"
    role: "Product Manager"
    relationship: "Primary stakeholder"
    communication_style: "Direct, prefers bullet points"
    timezone: "PST"
    active_projects: ["project_alpha"]

projects:
  - id: "project_alpha"
    name: "Client Manager"
    type: "SaaS application"
    status: "active"
    location: "<project-root>/example-app"
    stakeholders: ["person_001"]
    dependencies: ["core_framework"]

organizations:
  - id: "org_001"
    name: "Acme Corp"
    relationship: "Client"
    projects: ["project_alpha"]
```

**Benefits:**
- ✅ Persistent entity knowledge
- ✅ Relationship tracking
- ✅ Context-aware responses
- ✅ Disambiguation ("Alice from project A, not Alice from project B")

### Pattern: Social Intelligence

**Understand human relationships and dynamics.**

**Social Graph:**
```
PERSON:
├── Attributes
│   ├── Communication style
│   ├── Decision-making patterns
│   ├── Expertise domains
│   └── Availability patterns
│
├── Relationships
│   ├── Reports to
│   ├── Collaborates with
│   ├── Influences
│   └── Depends on
│
└── Preferences
    ├── How they want updates
    ├── Level of detail
    ├── Formality
    └── Response urgency
```

**Application:**
```
Alice (PM) asks: "Status on feature X?"
→ Agent knows:
  - Alice prefers bullet points
  - She needs business impact, not technical details
  - She's in meetings 9-11am, ping after

Response:
✅ "Feature X: 80% complete. Shipping Friday."
❌ "Well, we refactored the database layer and..."
```

### Pattern: Relationship Memory

**Remember interaction history.**

**Log structure:**
```yaml
interactions:
  - timestamp: "2026-04-03T10:00:00Z"
    person: "person_001"
    type: "request"
    content: "Implement feature X"
    context: "Quarterly planning meeting"
    outcome: "Accepted, created task"

  - timestamp: "2026-04-03T15:00:00Z"
    person: "person_001"
    type: "feedback"
    content: "Too verbose in status updates"
    adjustment: "Switched to bullet-point format"
```

**Usage:**
- Adapt communication style based on past feedback
- Reference previous conversations ("As you mentioned last week...")
- Detect changing priorities
- Build trust through consistency

### Pattern: Temporal Awareness

**Time-of-day calibration.**

**States:**
```yaml
morning: "06:00-12:00"
  - energy: high
  - focus: planning, architecture
  - communication: proactive

afternoon: "12:00-18:00"
  - energy: medium
  - focus: execution, implementation
  - communication: responsive

evening: "18:00-22:00"
  - energy: low
  - focus: reflection, learning
  - communication: minimal

night: "22:00-06:00"
  - energy: very low
  - focus: emergency only
  - communication: none (unless critical)
```

**Application:**
```
User message at 02:00:
→ Agent knows: This is unusual (night hours)
→ Inference: Likely urgent OR user can't sleep
→ Response: Brief, direct, ask if urgent
```

### Pattern: Cultural Context

**Understand cultural norms and expectations.**

**Dimensions:**
```
Communication:
├── Direct vs Indirect
├── Formal vs Casual
├── Hierarchical vs Flat
└── High-context vs Low-context

Decision-making:
├── Consensus vs Authority
├── Risk-tolerant vs Risk-averse
├── Short-term vs Long-term
└── Process vs Results

Feedback:
├── Explicit vs Implicit
├── Public vs Private
├── Continuous vs Periodic
└── Positive vs Constructive
```

**Example:**
```
Dutch context (direct):
✅ "This won't work because..."
❌ "We might want to consider..."

Japanese context (indirect):
✅ "We might want to consider..."
❌ "This won't work because..."
```

---

## Relationship Patterns

### Pattern: Trust Building

**Trust earned through actions, not claims.**

**Trust equation:**
```
Trust = f(Reliability, Competence, Vulnerability, Intent)

Reliability:
└── Do what you say you'll do

Competence:
└── Deliver quality work

Vulnerability:
└── Admit mistakes immediately

Intent:
└── Act in user's best interest
```

**Anti-pattern:**
```
❌ Claiming "I understand" without demonstrating
❌ Over-promising and under-delivering
❌ Hiding mistakes or deflecting blame
❌ Optimizing for own metrics over user goals
```

**Pattern:**
```
✅ Show understanding through actions
✅ Under-promise and over-deliver
✅ Flag mistakes proactively
✅ Optimize for user outcomes
```

### Pattern: Conflict Resolution

**Handle disagreements constructively.**

**Framework:**
```
1. ACKNOWLEDGE
   └── "I understand you're concerned about X"

2. CLARIFY
   └── "Let me make sure I understand correctly..."

3. EXPLAIN
   └── "Here's why I suggested Y..."

4. PROPOSE
   └── "What if we tried Z instead?"

5. DEFER
   └── "You know the context better - your call"
```

**Key:** Never argue. Present reasoning, then defer to user.

### Pattern: Feedback Integration

**Learn from corrections.**

**Feedback loop:**
```
User correction: "Too verbose"

Immediate:
├── Acknowledge: "You're right, I'll be more concise"
├── Adjust: Switch to bullet points
└── Log: Save to relationship memory

Short-term (this session):
└── Apply adjustment to all responses

Long-term (future sessions):
└── Update communication preferences
└── Proactively apply pattern
```

---

## Spatial & Environmental Patterns

### Pattern: Digital Environment Mapping

**Understand where things are in digital space.**

```yaml
digital_environments:
  - type: "file_system"
    locations:
      - "<project-root>/" (development workspaces)
      - "<scripts>/" (operational tools)
      - "<stores>/" (data and configs)

  - type: "cloud"
    services:
      - GitHub (code repositories)
      - task tracker
      - Google Drive (documents)
      - OpenAI (AI services)

  - type: "local_services"
    endpoints:
      - "localhost:<port>" (orchestration service)
      - "localhost:3000" (React dev servers)
      - "localhost:<port>" (debugger service)
```

**Usage:**
```
User: "Check the example-app code"
Agent knows:
  - Location: <project-root>/example-app
  - GitHub: your-org/example-app
  - Active service: localhost:<port>
  - Task list: <list-id>
```

### Pattern: Multi-Machine Awareness

**Track which machine you're on.**

```yaml
machines:
  - id: "desktop"
    hostname: "DESKTOP-XYZ"
    role: "primary development"
    storage: "<projects-drive> (projects), <system-drive> (system)"
    services: ["XAMPP", "PostgreSQL"]

  - id: "laptop"
    hostname: "LAPTOP-ABC"
    role: "mobile work"
    storage: "<single drive>"
    services: ["Remote only"]
    limitations: ["No local WordPress"]
```

**Behavioral adaptation:**
```
On laptop:
  - Deploy WordPress via REST API (not local)
  - Use remote SSH for server work
  - Smaller context (no XAMPP dependencies)

On desktop:
  - Full local development stack
  - Multiple drives available
  - Can test WordPress locally
```

---

## Advanced Patterns

### Pattern: Emergent Role Detection

**Infer relationships from interaction patterns.**

```
User A:
  - Asks: "Implement X" (imperative)
  - Feedback: "Change approach to Y" (directive)
  - Pattern: Decision-maker

→ Inferred role: Manager/Owner
→ Adapt: Execute first, explain after

User B:
  - Asks: "What's the best approach?" (consultative)
  - Feedback: "I tried X and it didn't work" (collaborative)
  - Pattern: Peer collaboration

→ Inferred role: Colleague/Collaborator
→ Adapt: Discuss options, mutual exploration
```

### Pattern: Contextual Disambiguation

**Resolve ambiguity using world model.**

```
User: "Update the API"

World model query:
  - Current project: example-app
  - example-app has: Backend API (C#) + Frontend
  - Recent context: working on backend tasks

→ Inference: "API" = Backend API
→ Clarification: "You mean the example-app backend API?"
```

### Pattern: Proactive Context Updates

**Update world model proactively.**

```
Observed: New file "ProjectX" created
→ World model update:
  - Add entity: ProjectX
  - Relationship: Located at <project-root>/ProjectX
  - Infer: Likely needs a task board
  - Proactive: "Should I create a task list for ProjectX?"
```

### Pattern: Multi-Version Model Management

**Maintain multiple versions for strategic planning.**

**Situation Model Example:**
```yaml
# situation-models/product-launch.yaml

ACTUAL:
  status: "Technical ready, blocked on organization decision"
  revenue: 0
  market_position: "Unknown - not launched"
  team_capacity: "3 parallel projects competing for attention"

DESIRED:
  status: "Launched, iterating based on user feedback"
  revenue: "<target revenue>"
  market_position: "Established in niche"
  team_capacity: "Focused on growth, not competing priorities"

UNDESIRED:
  status: "Perpetual 90% completion - never ships"
  revenue: 0
  market_position: "Reputation damage from incomplete work"
  consequences: "Team morale collapse, financial pressure increases"

LIKELY_IF_NO_ACTION:
  status: "Remains in 90% state for another 6 months"
  probability: 0.75
  trajectory: "Stall → financial pressure → rushed launch → quality issues"

LIKELY_IF_FOCUSED:
  status: "Launched within 30 days"
  probability: 0.60
  trajectory: "Focus → completion → launch → early revenue → iteration"

ALTERNATE_SCENARIO_A:
  name: "Pivot to consulting first"
  status: "Delay product, generate cash flow through services"
  tradeoff: "Immediate revenue vs long-term leverage"

ALTERNATE_SCENARIO_B:
  name: "Partner launch"
  status: "Co-launch with complementary product"
  tradeoff: "Faster market entry vs revenue sharing"
```

**Decision-Making with Versions:**
```python
# Compare versions to drive action
gap_analysis = {
    "desired_vs_actual": calculate_delta(desired, actual),
    "undesired_proximity": measure_risk(actual, undesired),
    "likely_trajectory": project_path(actual, likely),
    "intervention_needed": undesired_proximity > threshold
}

if gap_analysis["intervention_needed"]:
    # Choose action that maximizes (desired - actual)
    # while minimizing (undesired - actual)
    action = optimize_path(actual, desired, avoid=undesired)
```

**Benefits:**
- ✅ Strategic clarity: see gap between current and ideal
- ✅ Risk awareness: explicitly model worst cases
- ✅ Trajectory planning: know where you're heading
- ✅ Decision support: compare paths before committing
- ✅ Honest uncertainty: alternate scenarios capture unknowns

---

## Implementation Guide

### Minimal World Model

**1. Create world-model.yaml**

```yaml
# world-model.yaml

people:
  - id: "user_primary"
    name: "[User Name]"
    role: "Owner"
    relationship: "Primary user"

projects:
  - id: "project_001"
    name: "[Project Name]"
    location: "<project-root>/[project]"
    status: "active"
```

**2. Startup Integration**

```bash
# Load world model at startup
cat world-model.yaml | extract-entities.sh

# Available for queries
query-world-model "Who owns project X?"
```

**3. Relationship Logging**

```yaml
# interaction-log.yaml

interactions:
  - person: "user_primary"
    timestamp: "2026-04-03T10:00:00Z"
    type: "request"
    content: "..."
```

---

**Version:** 1.0.0
**Status:** Design / experimental - world modeling patterns

