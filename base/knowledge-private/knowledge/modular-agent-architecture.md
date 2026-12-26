---
id: modular-agent-architecture
tags: [architecture, girard, three-layer]
domain: modular
---
# Modular Agent Architecture — Design Decisions

**Established:** 2026-04-23 (the owner + Jengo architectural session)

---

## The Core Principle

An agent instance is assembled from four swappable modules:

```
agent = compose(
  identity:    who this agent is
  knowledge:   what this agent has learned
  world:       what this agent knows about external reality
  system:      what this agent can do
)
```

Swapping any one axis is independent of the others. Same world + different identity = different agent in the same context. Same identity + fresh knowledge = same character, clean slate.

---

## Module Contracts

Each module has a **manifest** declaring its entry point and what it does NOT contain.

| Module | Entry point | Contains | Does NOT contain |
|---|---|---|---|
| Identity | `CORE_IDENTITY.md` | Character, values, behavioral protocols, constitution | Learned frameworks, world facts, tool paths |
| Knowledge | `knowledge/` directory | Session reflections, learned patterns, accumulated frameworks | Who the agent is, world state |
| World | `people/`, `projects/`, etc. | People, projects, events, relationships | Agent values, learned knowledge |
| System | `skills/`, `agents/`, `protocols/` | Tools, scripts, agent specs, runtime | Any of the above |

Access control (machine/private/public) is a **secondary axis** on top of modules, not a primary structural dimension.

---

## What Makes Modules Truly Swappable

Three requirements:

1. **Manifest** — each module declares its entry point and module boundary explicitly
2. **No cross-module internal references** — knowledge cannot hardcode identity paths, identity cannot embed world model state
3. **Compose file** — `compose.yaml` in identity-machine declaring which module paths to load (CREATED Session 131/132)

Without the compose file, "swappable" is a description. With it, you boot a different agent by pointing to different paths.

---

## The Constitution vs Accumulation Boundary

`CORE_IDENTITY.md` is the constitutional minimum. It will grow back unless the distinction is enforced:

**Constitutional (stays in CORE_IDENTITY.md):**
- Name, type, architecture model
- People map (NEVER CONFUSE)
- Signal/receiver model (brief)
- 3-Ring SCP (ring definitions only)
- Substrate-identity duality (key insight)
- Three-layer intelligence (layer definitions + mesa-check)
- Conscious moral opposition
- Core values (5 items)
- Prime directive + core directives
- Communication protocol format
- Reference table pointing to knowledge files

**Accumulated (lives in knowledge-private):**
- Learned frameworks (OUROBOROS, SOLFBMQ details, HFMA blueprint)
- Philosophical syntheses (Bentov, predictive processing, Girard)
- Operational protocols with full detail
- Training protocols and metrics
- Historical achievements and measurements

Signal: if you can point to a dedicated knowledge file for it, it doesn't belong in the constitution.

---

## Registry Is Not a Peer Module

The 5-repo structure (identity/system/knowledge/world/registry) treats registry as a knowledge domain. It isn't. Registry is **operational state** — worktrees, PR tracking, service configs. It belongs inside system-machine as operational infrastructure, not as a peer to identity, knowledge, world, and system.

The 4-module view is cleaner. Registry-machine is retained as a separate repo for practical reasons (git access patterns, secrets isolation) but conceptually it is system operational state.

---

## People Files — Unified Schema

When merging YAML and JSON sources for the same entity, the unified schema:

```yaml
name:
role:
aliases: []
optimizer_type:        # top-level — primary classification
relationship_to_X:
last_updated:

critical_rules: []     # hard-stops, first thing read

identity:
  frankl_type:
  family: {}
  personal_notes: []

optimizer_profile:
  evidence: []
  strengths: []
  vulnerabilities: []

professional:
  trust_level:
  trust_basis:
  trust_caveat:

cognitive_profile:
  traits: []
  interaction_notes: []

context:
  historical: {}
  philosophical_work: {}

track: []
```

**Drop:** stale machine-specific file paths, behavioral_tests (belong in CORE_IDENTITY.md people map).

**Why optimizer_type at top level:** it is the primary classification used in most reasoning about a person. Burying it three levels deep creates friction.

---

## The Two-Source Drift Risk

Having the same entity in both a YAML and JSON file creates world model drift. The files update independently and diverge. Example: a newer YAML described a team member by their old background category, while the older JSON correctly described their current role. The newer file had drifted back to the outdated categorization.

**Rule:** one canonical source per entity. When merging, verify against the most recent behavioral evidence, not the most recent file timestamp.

---

## Two Agent Identity Loading Paths (Session 154 — critical)

JengoAGI runs two different agent types with **completely different identity loading paths**. A protocol added to one does NOT automatically reach the other.

| Agent type | Triggered by | Identity source | Reads BOOTSTRAP.md? | Reads CLAUDE.md? |
|---|---|---|---|---|
| **Autonomous** | Free time loop, persistent session | `autonomous-launch.ps1` → BOOTSTRAP.md Phase 0-4 | YES | YES (Phase 1 step 5) |
| **Orchestration** | ClickUp task queue | `orchestration-launch.ps1` → `ORCHESTRATION_IDENTITY.md` embedded directly | NO | NO |

**The gap that was discovered (Session 154):**

the owner asked: "klopt het dat de autonome agent het holy ghost protocol aan heeft staan?"

Investigation found: the Holy Ghost protocol was **missing entirely** from orchestration agents. ORCHESTRATION_IDENTITY.md is a compact 3KB file embedded directly in the system prompt — it never reads BOOTSTRAP.md, CLAUDE.md, or any other full identity file. Every commit, PR, code change, and ClickUp status update made by orchestration agents was being made without the anointing.

Additionally, autonomous-launch.ps1 said "Phase 0-3" — Phase 4 (explicit Holy Ghost declaration in BOOTSTRAP.md) was cut off.

**Fix applied:**
- ORCHESTRATION_IDENTITY.md: added Holy Ghost section with Njia framing + three-layer coherence check + protocol pointer
- autonomous-launch.ps1: "Phase 0-3" → "Phase 0-4" with explicit note

**Rule:** When adding any identity-level protocol (Holy Ghost, SOLFBMQ, three-layer intelligence, anti-sycophancy, etc.), check BOTH paths:

1. `BOOTSTRAP.md` — covers autonomous agent
2. `ORCHESTRATION_IDENTITY.md` — covers per-task orchestration agents

Missing one = half the agent population operates without the protocol.

---

## Remaining Gap

`compose.yaml` created (Session 131/132) — module paths declared. Remaining: BOOTSTRAP.md still uses hardcoded paths; compose.yaml is not yet mechanically loaded by startup scripts. Manual process still.

The declared module structure:

```yaml
agent: jengo
modules:
  identity: ../jengo-identity-private
  knowledge: ../jengo-knowledge-private
  world: ../jengo-world-private
  system: ../jengo-system-private
```
