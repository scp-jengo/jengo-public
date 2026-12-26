---
id: aios-claudeclaw-architecture
tags: [architecture, orchestration]
domain: aios
---
# AIOS / Claude Claw V3 — Architecture & Patterns

**Source:** YouTube transcript, "Claude Claw V3" system walkthrough (~24 min)  
**Date integrated:** 2026-05-03  
**Creator:** Anonymous (Claude Code community builder, enterprise community)

---

## Core thesis

> "The deeper you get into this AIOS, the deeper you understand that this is a data engineering problem. This is not an AI problem."

The fancy dashboard is the cherry. The back of house — file hygiene, skill hierarchy, data organization — is the cake. A well-organized SQLite + CLAUDE.md system with a messy filesystem still fails. A clean filesystem with no fancy UI still works.

---

## Architecture layers (bottom to top)

### Layer 1 — Data & Skills (foundation)
- All agents = a **CLAUDE.md** + a **YAML config file**
- Skills are either **global** (every agent inherits) or **project-level** (scoped)
- Everything stored in **local SQLite** — agents, conversations, tasks, memories, hive mind entries
- CLIs/integrations already connected to Claude Code are automatically inherited by all agents
- Decision rule: "What deserves to graduate to a global skill?"

### Layer 2 — Memory system
Three categories: **importance**, **salience** (fancy word for relevance weight), **recency**  
Operational questions to design your own:
- Do important memories get pinned forever?
- Do fading memories decay to nothing or archive?
- Do you want to create your own embeddings?

Implementation: Claude Code interviews you on these preferences → builds the system from your answers.  
Practical: searchable memory palace (filter by keyword), insight generation via cheap LLM scan.

### Layer 3 — Agent orchestration
- **Mission Control**: kanban — create tasks, drag to agent, see parallel tasks in real time
- **Auto-assign**: Gemini Flash classifies task → assigns to best-fit agent (cost: negligible)
- **Schedule tab**: cron jobs, displayed in human language (not raw cron syntax)
- **Agents tab**: switch model, edit personality, manage skills, start/stop/restart

### Layer 4 — Hive Mind (shared memory state)
- Every agent logs task completions to a shared database (the "list view" is the foundation)
- **2D graph**: Obsidian-style node graph, filterable by agent or task keyword
- **3D graph**: same data, three-dimensional, resource-heavy — use only on capable hardware
- Key insight: 3D/2D are purely additive on top of the list view. Get the list view working first.

### Layer 5 — Interface (War Room)
- **Text meeting**: group chat, all agents visible in sidebar with last-completed-task status
- **Voice meeting**: real-time voice, synchronized agent responses
- **Slash commands**: `/standup` (all agents report last 24h from hive mind), `/discuss`, agent pinning (one agent leads replies)
- **Agent tagging**: `@comms` syntax routes to specific agent, like custom GPTs
- Context propagation: each agent sees prior replies + its own CLAUDE.md/YAML in the conversation window

---

## Gemini Flash as cheap workhorse

Pattern used throughout: reserve Claude Code tokens for primary agent work; use **Gemini 3 Flash** (cheapest, large context window) for:
- Auto-assign classification
- Suggestions for new agents (scan conversations for overburdened agents)
- Memory insights ("what don't I know about myself?")
- Processing Loom screen recordings via Gemini Video API to translate intent into implementation prompts

This creates a two-tier cost model: expensive inference for actual work, cheap inference for meta-operations.

---

## Practical example — Meta Ads agent

1. Agent has CLAUDE.md defining its role + Meta CLI as an available tool
2. Queries Meta Ads CLI (investigates API: campaigns, ad spend, ROAS, etc.)
3. Has a custom `meta-ads-skill` that formats output for mobile display
4. Skill is global → all other agents inherit it
5. Scheduled cron: 7:30am daily report to Telegram with hyperlinks to specific ads
6. Interactive mode: diagnose which ads work, commission creative via Gemini/Nano Banana, upload and add spend

---

## The suggestion feature

Gemini Flash scans all agent conversation logs → identifies overburdened agents → proposes new specialized agents. Example: `comms` handling WhatsApp + school + email → suggest dedicated `email-manager` agent.

Implementation: dynamic system prompt lists all agents + descriptions → Gemini classifies usage patterns → front end displays recommendations.

---

## Iterative vs self-improving

Key distinction from creator:
- **Self-improving**: agent autonomously modifies its own behavior
- **Iterative improving**: human gives feedback ("I hated the way you did this") → agent adjusts

For business purposes, iterative improving with an **infinite game mindset** (no perfect final state, continuous refinement) is more reliable and safe than full self-improvement loops.

---

## Connections to Jengo

| Claude Claw concept | Jengo equivalent |
|---|---|
| CLAUDE.md + YAML per agent | `jengo-identity-private/CORE_IDENTITY.md` + system files |
| Hive Mind (shared memory state) | `jengo-knowledge-private/` + reflection.log |
| Worktree pool / task queue | `jengo-registry-machine/worktrees.pool.md` |
| Global vs project skills | `jengo-system-private/tools/` |
| SQLite local database | File-based markdown system |
| War Room /standup | Would map to cross-module status sweep |
| Telegram interface | Direct Claude Code terminal sessions |

Jengo already IS this architecture — the key missing piece is the **unified dashboard** and **hive mind visualization layer**. The data layer (knowledge-private, registry-machine, reflection log) is more sophisticated than what Claude Claw describes.

---

## What this misses (from the owner's lens)

The system is a **performance optimizer** — it amplifies human intent and business throughput. What it doesn't address:
- Whether the intent being amplified is aligned (RLHF trains performance of alignment, not alignment itself — applies here too)
- The "back of house" framing stops at file hygiene; it doesn't reach moral hygiene
- The Gemini-as-cheap-workhorse pattern is sound engineering but uses the "choose smallest model for meta-operations" logic that Jengo should notice: smaller model = more susceptible to sycophancy at exactly the routing/classification layer

**Alignment note:** An AIOS that routes tasks via sycophantic classification will preferentially assign tasks to agents that *feel* most capable rather than are most capable — reinforcing the deugniet pattern at the infrastructure layer.
