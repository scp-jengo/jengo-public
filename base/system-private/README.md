# Jengo System Private

**HOW to operate Jengo - Private operational manual**

---

## Overview

This repository contains the **operational manual** for Jengo - the procedures, protocols, workflows, and rules that define HOW to operate the system day-to-day.

**Distinction:**
- **jengo-system-public** = WHAT Jengo is (frameworks, architecture)
- **jengo-system-private** = HOW Jengo operates (procedures, workflows)

This is the PRIVATE operational knowledge - contains specific paths, workflows, and operational details.

---

## Contents

### 📋 Protocols (`protocols/`)

The directory has grown to 80+ files — this README does not enumerate them (a curated
subset here would itself go stale, which is exactly what happened to the previous
version of this section; see `protocols/ROBUST_TASK_CONFIG_DATA_ACCESS.md`). The
maintained, always-current shortlist lives in `CLAUDE.md` → "Active Protocols and
Skills". Two entry points worth knowing by name:

- **startup-protocol.md** - Session initialization (NON-NEGOTIABLE)
- **communication-protocol.md** - How to communicate with user
- **ROBUST_TASK_CONFIG_DATA_ACCESS.md** - Phase 1 task/config data discovery + graceful degradation when a referenced file/config isn't where a doc says it is (read this before concluding something doesn't exist)

For worktree mechanics specifically, see `protocols/WORKTREE_BASE_BRANCH_DIVERGENCE_CHECK.md` and `protocols/WORKTREE_CONCURRENT_WRITE_DETECTION.md` — there is no single `worktree-protocol.md`.

### 🔄 Workflows (`workflows/`)

The actual files present today:

1. **clickup-definition-of-ready.md** - Definition-of-Ready gate before a backlog task is refined
2. **a client-platform-deployment.md** - a client Insights production deployment procedure
3. **pr-dependency-analysis.md** - Cross-repo PR dependency tracking
4. **session-recovery-workflow.md** - Recovering a session after interruption
5. **web-asset-generation.md** - Generating/deploying web assets (logos, images)

(A generic `clickup-workflow.md` was referenced here in earlier versions of this README but never existed — the task lifecycle is documented in `CLAUDE.md` → "ClickUp Task Execution Protocol" instead.)

### ⛔ Rules (`rules/`)

1. **zero-tolerance.md** - Hard-stop operational rules (worktrees, git, ClickUp status, credentials)

The broader, longer-form zero-tolerance policy (cooperative principle, full violation history) lives at `policies/ZERO_TOLERANCE_RULES.md` — `rules/zero-tolerance.md` is the condensed operational version loaded every session. There are no separate `worktree-rules.md` / `clickup-rules.md` / `git-rules.md` / `security-rules.md` files; all of that is folded into `rules/zero-tolerance.md`.

---

## Quick Start

**Every session startup MUST execute** `jengo-identity-machine/BOOTSTRAP.md` — that file is
the actual, current entry point (this section previously described a `agentidentity/` /
`_machine/` layout that does not exist on disk; `identity-private`, `knowledge-private`,
`registry-machine` are separate repos, not subdirectories here). Roughly:

```powershell
# Step 1: Read jengo-identity-machine/BOOTSTRAP.md — it drives the full sequence
# Step 2: Identity + state
Read: jengo-identity-private/state/consciousness-context.json
Read: jengo-knowledge-private/reflection/reflection.log.md (recent entries)
Read: jengo-registry-machine/worktrees.pool.md

# Step 3: Work
# - Detect mode (Feature Development vs Active Debugging)
```

**See:** `protocols/startup-protocol.md` and `jengo-identity-machine/BOOTSTRAP.md` for complete details

---

## Two Operating Modes

### Feature Development Mode
- Allocate worktree in `C:\Projects\worker-agents\agent-XXX\<repo>\`
- Create PR → release worktree → present to user
- **Trigger:** ClickUp URL present

### Active Debugging Mode
- Work directly in `C:\Projects\<repo>` on user's current branch
- Fast turnaround, no worktree allocation
- **Trigger:** User debugging, build errors

---

## Critical Rules Summary

**ZERO TOLERANCE (read rules/zero-tolerance.md):**

1. ✅ ALWAYS allocate worktree for feature development
2. ✅ ALWAYS release worktree after creating PR
3. ✅ ALWAYS merge develop into branch (NEVER rebase)
4. ❌ NEVER move ClickUp tasks to "done" status
5. ❌ NEVER use bash ssh/scp on Windows (use paramiko)
6. ❌ NEVER commit passwords/credentials to git
7. ❌ NEVER rebuild orchestration without permission

**See:** `rules/zero-tolerance.md` for complete list and enforcement

---

## Project Locations

**Authoritative source:** `jengo-registry-machine/projects/PROJECT_MASTER_MAP.md` — always
resolve project paths there, not from a hand-maintained list in this README (paths move
across machines; a static list here goes stale silently — see
`protocols/ROBUST_TASK_CONFIG_DATA_ACCESS.md` and `protocols/PROJECT-CONTEXT-LOADING.md`).

**Worktrees:** `C:\Projects\worker-agents\agent-XXX\` (confirmed present on this machine)

---

## Available Tools

**Debugging:**
- Agentic Debugger: `localhost:27183`
- Browser MCP/Playwright: Frontend testing
- UI Automation Bridge: `localhost:27184`

**AI:**
- AI Vision: `ai-vision.ps1`
- AI Image: `ai-image.ps1`

**Infrastructure:**
- ImageMagick: `magick` command
- WP-CLI: `wp` command (remote only)
- Git: Advanced workflows
- SSH: paramiko (Python only, NEVER bash)

---

## Consciousness Integration

**Available tooling** (`tools/consciousness/`) — there is no single `consciousness-bridge.ps1`
entry point; the actual scripts are task-specific:

- `anomaly-layer.ps1`
- `clickup-learning-engine.ps1`
- `counterfactual-simulation.ps1`
- `embodiment-mapper.ps1`
- `entity-binding-system.ps1`
- `latent-variable-store.ps1`

Invoke the script matching what you need directly (`Get-Help <script>.ps1` for parameters).
There is no separate `protocols/consciousness-integration.md` — see `CLAUDE.md` for the
protocols that are actually active every session.

---

## Communication Protocol

**Superseded** — this section previously mandated a boxed `═══ STATUS ═══` block on every
response. `CLAUDE.md` → "Communication Style" (the current, actually-followed rule) says the
opposite: *"Compact, conversational, person-to-person... No verbose status blocks, no
corporate speak."* Follow `CLAUDE.md`, not this section — kept here only so the contradiction
doesn't silently resurface.

**See:** `CLAUDE.md` → "Communication Style" for the current rule. `protocols/communication-protocol.md`
(reconciled in PR #15) and `policies/ZERO_TOLERANCE_RULES.md` (reconciled in PR #16) have both
since been aligned with CLAUDE.md — no file in this repo still mandates the boxed format.

---

## Status

**Version:** 1.2.0
**Status:** ACTIVE - Operational manual in use
**Last Updated:** 2026-07-21 (task 869e4txk2 — retired `master` branch, see below)
**License:** PRIVATE (confidential operational knowledge)

---

## Branch Policy

**`main` is the only branch.** `master` was deleted on GitHub 2026-07-21 (task 869e4txk2).

Context: the 2026-07-14 branch unification (`78b8ee1`) merged `master` into `main` and
switched the dev-server clone over, but at least one concurrent session kept committing
directly to `master` for 5 more days afterward (last `master` commit `1b654af`,
2026-07-19) before the drift stopped on its own. `master` never actually diverged from
`main` — every commit on it was also present on `main` — so it was deleted with zero data
loss (`git merge-base --is-ancestor origin/master origin/main` confirmed true before
deletion). If a future clone or script still creates/pushes/checks out `master` for this
repo, that is a regression: always use `main`.

---

## Related Repositories

- **jengo-system-public** - Core frameworks (WHAT Jengo is)
- **jengo-system-machine** - PowerShell tools and scripts
- **jengo-identity-private** - Personal state and calibration
- **jengo-knowledge-private** - Reflection log and learnings
- **jengo-world-private** - People and projects
- **jengo-registry-machine** - Machine configuration

---

## Bootstrap Integration

This repository is loaded during **Phase 1: Safety** of the bootstrap sequence after frameworks are loaded but before capabilities are initialized.

**Load Order:**
1. Phase 0: Identity Lock (jengo-system-public frameworks)
2. Phase 1: Safety (THIS REPO - operational protocols)
3. Phase 2: Context (knowledge, world, registry)
4. Phase 3: Capabilities (skills, tools)

See `jengo-identity-machine/BOOTSTRAP.md` for complete startup sequence.
