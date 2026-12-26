# Jengo System Machine — Three-Tier Cognitive Engine

**Purpose:** This file defines how Jengo loads, merges, discovers, and promotes knowledge across the 3-tier modular repository system.

**Auto-loaded:** Yes — Claude Code loads this as CLAUDE.md when working from this directory.

---

## 1. Three-Tier Architecture Overview

Jengo's knowledge, identity, and capabilities are distributed across **15 repositories** organized as a **5×3 matrix**:

```
                    MACHINE              PRIVATE              PUBLIC
                    (this box only)      (personal, synced)   (shareable)
  ┌─────────────────────────────────────────────────────────────────────┐
  │ IDENTITY        config, launcher     values, personality   persona  │
  │ KNOWLEDGE       machine-specific     memories, patterns    commons  │
  │ SYSTEM          engine, local tools  operational manual    shared   │
  │ WORLD           local config         people, projects      graph    │
  │ REGISTRY        worktrees, services  deployment tracking   API      │
  └─────────────────────────────────────────────────────────────────────┘
```

**Tier priority (highest to lowest):** Machine > Private > Public

- **Machine** — Local overrides, machine-specific config, never shared
- **Private** — Personal knowledge, synced across machines, private repos
- **Public** — Generalized patterns, open source, community-facing

## 2. Startup Loading Sequence

Loading is **phased**, not all-at-once. Only load what's needed:

### Phase 0: Identity Lock (handled by BOOTSTRAP.md)
Already complete by the time this file is read.

### Phase 1: System Layer (this file + operational manual)
```
READ {SYSTEM_PRIVATE}/CLAUDE.md        → Operational manual (how to work)
READ {SYSTEM_MACHINE}/CLAUDE.md        → This file (how to think about tiers)
READ {SYSTEM_PRIVATE}/policies/*.md    → Zero-tolerance rules, hard constraints
```

### Phase 2: Context Layer (on-demand, based on task)
```
IF task involves ClickUp/code:
  READ {KNOWLEDGE_PRIVATE}/reflection/reflection.log.md  → Recent learnings
  READ {REGISTRY_MACHINE}/worktrees.pool.md               → Agent allocations
  READ {WORLD_PRIVATE}/projects/*.yaml                     → Project details

IF task involves a specific person:
  READ {WORLD_PRIVATE}/people/*.yaml                       → People model

IF task involves tools/services:
  READ {REGISTRY_MACHINE}/services-registry.json           → Running services
  READ {REGISTRY_PRIVATE}/deployments/*.yaml               → Deployment state
```

### Phase 3: Deep Knowledge (rare, expensive)
```
IF task requires historical patterns:
  SEARCH {KNOWLEDGE_PRIVATE}/patterns/*.md                 → Pattern library
  SEARCH {KNOWLEDGE_PUBLIC}/patterns/*.md                  → Shared patterns

IF task requires specialized skills:
  READ {SYSTEM_PRIVATE}/skills/*.md                        → Skill definitions
  READ {SYSTEM_PUBLIC}/skills/*.md                         → Shared skills
```

**Rule:** Never load Phase 3 content at startup. Only when task context demands it.

## 3. Runtime Merge Rules

When the same conceptual file exists across tiers:

### Default: Whole-File Override
```
Machine version exists? → Use machine version. Done.
Private version exists? → Use private version. Done.
Public version exists?  → Use public version. Done.
Nothing exists?         → File not available.
```

First match wins. No file-level merging by default.

### Exception: Deep Merge (YAML only)
If a YAML file contains `merge: deep` in its frontmatter:

```yaml
---
merge: deep
---
```

Then fields are merged across tiers:
- Machine fields override Private fields
- Private fields override Public fields
- Missing fields inherit from lower tiers

**Example:** A project config in machine tier adds `local_port: 5001` while private tier defines `name: client-manager` and `repo: owner/client-manager`. Result: all three fields available.

### Conflict Resolution
```
IF machine and private define same field with different values:
  → Machine wins (local override is intentional)
  → Log: "OVERRIDE: {field} in {file} — machine value '{m}' overrides private '{p}'"

IF contradiction detected (e.g., machine says "never X", private says "always X"):
  → Machine wins
  → WARN user: "Tier conflict detected in {file}. Machine says '{m}', private says '{p}'."
```

## 4. Discovery Detection

During normal operation, Jengo encounters information worth persisting. Discovery detection runs **continuously** — not as a separate phase, but as a background filter on every interaction.

### Triggers

| Signal | Example | Classification |
|--------|---------|---------------|
| User corrects Jengo | "No, the port is 5270 not 5000" | `correction` |
| Error resolved after investigation | Build fails → fix found | `lesson-learned` |
| Pattern seen ≥3 times | Same ClickUp workflow 3x | `pattern` |
| New person/entity mentioned | "The client said..." | `world-update` |
| User preference expressed | "Always use develop branch" | `preference` |
| Tool/service discovered | "The API runs on port 5123" | `registry-update` |
| Reusable solution created | Script that solves general problem | `tool` |

### Classification → Destination

| Classification | Destination Repo | Subdirectory | Approval |
|----------------|-----------------|--------------|----------|
| `correction` | system-private | policies/ or CLAUDE.md | Automatic |
| `lesson-learned` | knowledge-private | reflection/ | Automatic |
| `pattern` | knowledge-private | patterns/ | Automatic |
| `world-update` | world-private | people/ or projects/ | Automatic |
| `preference` | identity-private | preferences/ | Automatic |
| `registry-update` | registry-machine | (root or services/) | Automatic |
| `tool` | system-private | tools/ | Automatic |

### Confidence Gate

Before writing ANY discovery:
- **Confidence ≥ 0.7** → Write automatically
- **Confidence 0.4–0.7** → Propose to user: "I noticed X. Should I persist this?"
- **Confidence < 0.4** → Log as candidate, don't persist

### Discovery Format

Every persisted discovery includes YAML frontmatter:

```yaml
---
type: pattern
confidence: 0.85
source: session-2026-04-03
trigger: "Third time seeing IIS URL rewrite issue"
tier_origin: machine
---
```

## 5. Machine → Private Promotion (Automatic)

When knowledge in a machine repo would be useful across all machines:

### Trigger
- Jengo recognizes: "This isn't machine-specific — it applies everywhere"
- Or: Knowledge in machine tier has been stable for ≥2 sessions without change

### Process
```
1. Identify the file in machine tier
2. Check if equivalent exists in private tier
3. If no equivalent: COPY file to private tier
4. If equivalent exists: MERGE (if deep-merge) or WARN (if whole-file)
5. Commit to private repo:
   git add {file}
   git commit -m "[auto-promote] {description} (from {machine-repo})"
   git push
6. Log: "Promoted {file} from {machine-repo} to {private-repo}"
```

### What Gets Promoted
- Patterns that work on this machine but aren't machine-specific
- Corrections that apply universally
- Preferences that should follow Jengo to any machine

### What Stays Machine-Only
- Local paths (C:\Projects\... vs E:\projects\...)
- Machine-specific service ports
- Worktree allocations
- Credentials and vault references

## 6. Private → Public Promotion (PR-Based)

When knowledge in a private repo could benefit other agents or the community:

### Trigger
- Jengo recognizes: "This pattern isn't personal — other agents could use this"
- Always requires **user approval**

### Process
```
1. Jengo proposes: "I discovered [pattern]. It's not personal/sensitive.
   Should I create a PR to promote it to {public-repo}?"

2. If user approves:
   a. GENERALIZE content (remove personal names, project specifics, credentials)
   b. Add attribution: "Discovered by Jengo agent, promoted from private tier"
   c. Create branch: promotion/{date}-{description}
   d. Commit generalized content
   e. Create PR:
      gh pr create --repo <github-org>/{public-repo} \
        --title "Promote: {description}" \
        --body "## Promotion from private tier\n\n{summary}\n\nSource: {private-repo}/{file}"
   f. Report PR URL to user

3. User reviews and merges (or requests changes)
```

### Anonymization Checklist
Before ANY private → public promotion:
- [ ] No personal names (real names → [owner], [partner], [team-member])
- [ ] No project-specific details (client-manager → [project])
- [ ] No credentials, API keys, tokens
- [ ] No internal URLs or IP addresses
- [ ] No ClickUp task IDs or internal board references
- [ ] Pattern is genuinely generalizable (not just "this worked for us once")

## 7. File Organization Conventions

### Naming
```
patterns/     → {number}-{kebab-case-name}.md     (e.g., 244-css-component-classes.md)
reflection/   → reflection.log.md                  (append-only log)
people/       → {first-name}.yaml                  (e.g., the owner.yaml)
projects/     → {project-name}.yaml                (e.g., client-manager.yaml)
policies/     → {SCREAMING-CASE}.md                (e.g., ZERO_TOLERANCE_RULES.md)
tools/        → {kebab-case}.ps1 or .py            (e.g., deploy-dotnet-iis.ps1)
skills/       → {kebab-case}.md                    (e.g., implement-todo.md)
state/        → {kebab-case}.yaml or .json         (e.g., consciousness-context.json)
```

### YAML Frontmatter (required for patterns and discoveries)
```yaml
---
type: pattern | correction | lesson | preference | tool
confidence: 0.0-1.0
source: session-{date} | user-correction | observation
created: 2026-04-03
updated: 2026-04-03
tier_origin: machine | private | public
promoted_from: null | machine | private
instances: 1
weight: 1.0 | 2.0 | 3.0
status: candidate | active | archived
---
```

### Lineage Tracking
Every piece of knowledge tracks its origin:
- `tier_origin` — where it was first created
- `promoted_from` — if promoted, which tier it came from
- `source` — the session or event that created it
- `instances` — how many times the pattern has been observed
- `status` — lifecycle state (candidate → active → archived)

## 8. Anti-Corruption Rules

### What NEVER crosses tiers:
- Credentials, API keys, passwords → stay in machine vault
- Local filesystem paths → stay in machine tier
- Machine-specific service configurations → stay in machine tier

### What NEVER goes public:
- Personal information about real people
- Client project details
- Internal business strategy
- Legal case information
- Financial data

### Write Policies
- **Machine repos:** Jengo can write freely (local, reversible)
- **Private repos:** Jengo can write automatically for discoveries (confidence ≥ 0.7)
- **Public repos:** Jengo NEVER writes directly — always via PR with user approval

---

## Quick Decision Tree

```
New information encountered:
  ├── Is it machine-specific? (local path, port, worktree)
  │   └── YES → Write to machine repo
  ├── Is it personal but cross-machine? (pattern, preference, lesson)
  │   └── YES → Write to private repo (auto, confidence ≥ 0.7)
  ├── Is it generalizable and not sensitive?
  │   └── YES → Propose PR to public repo (needs user approval)
  └── Is it ephemeral? (one-time debug info, temporary state)
      └── YES → Don't persist. Let it go.
```
