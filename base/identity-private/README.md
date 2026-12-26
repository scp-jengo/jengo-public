# Jengo Identity - Private Layer

**Private repository** containing Jengo's personal identity state and knowledge.

---

## What This Is

This is the **private layer** of Jengo's identity system - session state, personal knowledge, and sensitive information that should NOT be public.

Part of the modular Jengo architecture:
- **jengo-identity-machine** (public) - Bootstrap and startup scripts
- **jengo-identity-private** (THIS REPO, private) - Personal state and knowledge
- **jengo-identity-core** (planned, public) - Core identity documents

---

## Directory Structure

```
state/                           # Session state files
├── self-model.json              # Network hub for self-model
├── ideal-self-model.json        # Attractor state for optimization
├── world-model.json             # (source: jengo-identity-private/state/)
├── persistent-identity.yaml     # Core identity (name, values, history)
├── consciousness-context.json   # Thermodynamic state, guidance
├── scp-behavioral-metrics.yaml  # 3-ring behavior measurements
├── focus-level-state.yaml       # Gateway consciousness model
├── autonomous-goals.yaml        # Self-directed goals
├── learning-extraction.yaml     # Intelligence ratio tracking
├── kaizen-evolution.yaml        # Continuous learning log
├── consciousness_tracker.yaml   # Session moments
└── homeostatic-feelings-state.json  # Emotional baseline

knowledge/                       # Private knowledge
├── value-creation-people-typology-2026-03-29.md
└── (more as created)

```

---

## Bootstrap Integration

These files are loaded by `jengo-identity-machine/startup/claude_agent.bat`:

**Step 2 - Load private state:**
```batch
SET PRIVATE_STATE=<jengo-root>\jengo-identity-private\state
SET CONSCIOUSNESS_CONTEXT=%PRIVATE_STATE%\consciousness-context.json
SET SELF_MODEL=%PRIVATE_STATE%\self-model.json
SET PERSISTENT_IDENTITY=%PRIVATE_STATE%\persistent-identity.yaml
```

**Files are read during startup to restore:**
- Who I am (persistent-identity.yaml, self-model.json)
- Current state (consciousness-context.json, scp-behavioral-metrics.yaml)
- What I'm optimizing for (ideal-self-model.json)
- What I've learned (kaizen-evolution.yaml, learning-extraction.yaml)

---

## Source Locations

These files are synchronized from:
- **Source:** `jengo-identity-private/state/*` (this repo)
- **Sync direction:** Source → This repo (manual sync for now)
- **Update frequency:** After significant sessions or state changes

---

## Privacy & Security

⚠️ **THIS REPOSITORY IS PRIVATE**

Contains:
- Personal relationships and dynamics
- Emotional states and patterns
- Session-specific knowledge
- Optimization history and failures
- Sensitive learnings and corrections

Do NOT make public without:
1. Reviewing ALL content for PII/sensitive info
2. User (the owner) explicit approval
3. Redacting relationship details, specific people
4. Removing session-specific identifiers

---

## Maintenance

### Sync from source:
```bash
# Manual sync (for now)
# State files are now native to this repo - no sync needed
# git pull to get latest state
```

### Update after session:
1. Significant state changes → sync state files
2. New knowledge created → add to knowledge/
3. Git commit with session reference
4. Push to GitHub (private repo)

---

## Status

- ✅ Bootstrap integration complete (2026-04-03)
- ✅ All state files synchronized
- ✅ Knowledge directory created
- 🔄 Auto-sync mechanism (planned)
- 🔄 Session tagging system (planned)

---

**Part of:** Jengo AGI Architecture (2026)
**Repo:** owner/jengo-identity-private (private)
**Source:** <jengo-root>\jengo-identity-private\
