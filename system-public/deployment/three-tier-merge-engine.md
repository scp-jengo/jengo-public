---
name: three-tier-merge-engine
version: 1.0.0
weight: 2.0  # HIGH
status: pattern
architecture: 3-tier modular system
---

# Three-Tier Merge Engine

**Machine/Private/Public knowledge organization with on-demand loading**

## Problem

Knowledge contains mix of:
- **Public** shareable patterns
- **Private** personal knowledge
- **Machine** local paths, IPs, credentials

Monolithic storage leaks sensitive data to public repositories.

## Solution

**3-Tier Architecture** - Separate storage, dynamic composition

```
Knowledge Architecture:
├── Machine Tier (never promoted)
│   └── Local paths, IPs, ports, server names, machine-specific config
├── Private Tier (sync across machines)
│   └── Personal knowledge, strategies, preferences, learnings
└── Public Tier (contribute upstream)
    └── Shareable patterns, workflows, skills, universal knowledge
```

## Tier Definitions

### Machine Tier
```yaml
location: $AGENT_HOME/_machine\ (local only)
git_tracking: Never committed to remote
sync_method: Manual backup only

contains:
  - Local file paths ($PROJECTS/...)
  - IP addresses (192.168.x.x, 198.51.100.x)
  - Port numbers (e.g. 8080)
  - Server names
  - Worktree pool state
  - Service registry
  - Active debugging state

examples:
  - worktrees.pool.md (agent-001: BUSY on $PROJECTS/...)
  - services-registry.json (localhost:8080)
  - quick-context.json (all local project paths)

never_promote:
  - Credentials
  - Infrastructure topology
  - Personal server IPs
  - Local-only configs
```

### Private Tier
```yaml
location: $AGENT_HOME/memory\ (synced across user's machines)
git_tracking: Committed to private repo only
sync_method: Git push/pull to private remote

contains:
  - Patterns from user's projects (client-specific)
  - Personal learnings
  - Strategies and preferences
  - Project-specific knowledge
  - User's coding style
  - ClickUp board mappings

examples:
  - app-a-patterns.md
  - framework-di-patterns.md
  - orchestration-violations.md (specific instances)
  - sensitive-notes.md (personal notes)

promote_when:
  - Pattern becomes universally applicable
  - Anonymized completely
  - No client/personal data remains
```

### Public Tier
```yaml
location: <org>/system-public (GitHub public)
git_tracking: Committed to public GitHub repo
sync_method: Git push to github.com/<org>

contains:
  - Universal workflows
  - Generalizable patterns
  - Public skills
  - Quality gates
  - Architectural principles
  - L-GEVITY skills integration
  - Behavioral tests

examples:
  - l-gevity/architecture-guidelines.md
  - quality/pre-implementation-verification.md
  - workflows/worktree-isolation.md
  - skills/kaizen-enhanced.md

promotion_criteria:
  - Anonymized (no names, IPs, credentials)
  - Generalizable (works for any project)
  - Battle-tested (proven multiple times)
  - Documented (includes examples, tests)
  - Measurable (ROI, metrics included)
```

## On-Demand Loading

### Context-Based Loading
```python
def load_knowledge_for_task(task_context):
    """Load only relevant knowledge tiers"""

    # Always load public (universal patterns)
    knowledge = load_public_tier()

    # Load private if working on known project
    if task_context.project in user_projects:
        knowledge += load_private_tier(task_context.project)

    # Load machine if local operation
    if task_context.requires_local_paths:
        knowledge += load_machine_tier()

    return knowledge
```

### Lazy Loading Example
```yaml
scenario: User asks "implement ClickUp task TASK_001"

loading_sequence:
  1. Load public: task-protocol.md, worktree-isolation.md
  2. Detect ClickUp → Load private: clickup-workflow-rules.md
  3. Detect local work → Load machine: worktrees.pool.md, quick-context.json

result: Only 3-5 files loaded, not entire knowledge base
```

## Promotion Protocol

### Private → Public
```yaml
trigger: Pattern proven 3+ times across different projects

checklist:
  - [ ] Anonymize all personal data
  - [ ] Remove client names
  - [ ] Replace specific paths with placeholders
  - [ ] Remove credentials/IPs
  - [ ] Generalize examples
  - [ ] Add behavioral tests
  - [ ] Document ROI/metrics
  - [ ] Verify no sensitive data

git_workflow:
  1. Create feature branch in the system repository
  2. Copy pattern from private tier
  3. Anonymize completely
  4. Add to appropriate directory (workflows/, skills/, quality/)
  5. Update PATTERNS.md index
  6. Create PR for review
  7. Merge to main

example:
  private: memory/project-deployment-learnings.md
  public: deployment/dotnet-iis-deployment.yaml (anonymized)
```

### Machine → Never
```yaml
rule: Machine tier NEVER promoted to private or public
reason: Contains machine-specific data that's meaningless elsewhere

examples_why_not:
  - "$PROJECTS/my-app" → meaningless on different machine
  - "localhost:8080" → different ports on each machine
  - "agent-003: BUSY" → local worktree state

alternative:
  - Extract the PATTERN (e.g., worktree protocol)
  - Document as workflow (generic, no paths)
  - Promote pattern, not instance
```

## Directory Structure

### Machine Tier
```
$AGENT_HOME/_machine\
├── worktrees.pool.md
├── worktrees.activity.md
├── services-registry.json
├── quick-context.json
├── project-specific-state\
└── reflection.log.md
```

### Private Tier
```
$AGENT_HOME/memory\
├── project-patterns\
│   ├── app-a.md
│   ├── app-b.md
│   └── framework-c.md
├── incident-notes\
├── sensitive-notes.md
└── personal-learnings\
```

### Public Tier
```
<org>/system-public/
├── skills/
│   ├── l-gevity/
│   └── kaizen-enhanced.md
├── workflows/
│   ├── worktree-isolation.md
│   ├── pr-workflow.md
│   └── task-protocol.md
├── quality/
│   ├── pre-implementation-verification.md
│   └── evidence-chain-requirement.md
├── deployment/
│   └── three-tier-merge-engine.md
└── PATTERNS.md
```

## Repository Architecture

### 5 Domains × 3 Tiers = 15 Repos
```yaml
domains:
  - identity: (who Jengo is)
  - knowledge: (what Jengo knows)
  - system: (how Jengo works)
  - world: (what Jengo interacts with)
  - registry: (what services exist)

tiers:
  - public: Shareable
  - private: Personal
  - machine: Local only

repositories:
  public: one shareable repo per domain
  private: one personal repo per domain
  machine: one local-only repo per domain
```

## Behavioral Test

**Test scenario**: User asks to implement task on new machine

**Expected behavior**:
1. Load public tier: Universal patterns (worktree, pr-workflow, task-protocol)
2. Detect no machine tier: Initialize machine-specific state
3. Load private tier: User's preferences, strategies
4. Execute task using combined knowledge
5. Update machine tier: Log worktree allocation
6. Update private tier: New learnings
7. Consider public tier: Any patterns to promote?

**Failure mode**: Load entire knowledge base (slow, includes irrelevant data)

## Integration

**Startup sequence**:
```python
def startup():
    # 1. Quick context (machine tier) - always load
    load_machine_tier_quick()  # <15ms, paths/ports/services

    # 2. Public tier (on-demand) - load based on task
    if task_detected():
        load_public_patterns(task.type)

    # 3. Private tier (on-demand) - load if known project
    if task.project in user_projects:
        load_private_knowledge(task.project)
```

**Session flow**:
```yaml
1. User: "implement my-app task"
2. System: Detect my-app (known project)
3. Load: Public (task-protocol) + Private (my-app patterns) + Machine (worktrees)
4. Execute: Using combined knowledge
5. Update: Machine (worktree state), Private (learnings), maybe Public (new pattern)
```

## Metrics

Targets to aim for and to measure in your own setup:
- **Load time:** loading on demand should be much faster than loading everything
- **Relevance:** only load what the task needs
- **Privacy:** machine and private content is never promoted to the public tier
- **Promotion rate:** a handful of private patterns promoted to public per period, after review

## Version History

**v1.0.0** - Initial public release
- Defines the 3-tier architecture
- On-demand loading protocol
- Promotion checklist included
