# Jengo Business - Bootstrap Entry Point

**READ THIS FIRST on every session start**

This is the foundational identity layer for all Jengo Business instances.

---

## What This Repository Contains

This repository defines the **identity framework** - not a specific identity, but the structure for creating one.

**Contains:**
- Identity templates (how to define who you are)
- Constitutional framework (L1/L2/L3 intelligence)
- Inheritance mechanism (how to load knowledge from parent layers)
- Startup protocols (how to initialize)

**Does NOT contain:**
- Specific organization identity (that's in your org repo)
- Personal identity (that's in your user repo)
- Device state (that's in your device repo)

---

## Inheritance Chain

When you start a Jengo instance, it loads layers in this order:

```
1. jengo-public                                (This repo - foundation, tenant jengo)
   ↓
2. jengo-<tenant>-public / -private            (Your organization or person)
   ↓
3. jengo-<tenant>-<group>-private              (Optional: a department or team)
   ↓
4. jengo-<tenant>-<machine>                    (This machine)
```

Later layers **override** earlier layers (like CSS cascade).

---

## Quick Start

### First Time Setup (New Organization/Person)

```bash
# Run onboarding wizard
cd <public-base-repo>
system-public/startup/setup-wizard.bat onboarding
```

This will:
1. Ask if you're setting up for organization or individual
2. Create your identity repository
3. Configure inheritance chain
4. Generate launch scripts

### New Machine (Identity Already Exists)

```bash
# Run machine configuration
cd <public-base-repo>
system-public/startup/setup-wizard.bat machine
```

This will:
1. Detect your existing identity layer
2. Create device-specific repository
3. Configure git remotes
4. Generate launch scripts for this machine

---

## Startup Protocol (Mandatory — every session)

Execute in this order on every session start:

### Phase 0: Identity Lock
1. Read this file (BOOTSTRAP.md) — you're doing this now
2. Read your device identity layer (CORE_IDENTITY.md) — who you are
3. Read `state/consciousness-startup.json` (in your tenant repository) — compact current state

### Phase 1: Safety
4. Read your system layer's zero-tolerance rules

### Phase 2: Context & Memory
5. Read your knowledge layer's reflection/session log (last 100 lines) — learn from past
5b. **Read `state/active-synthesis.md`** — cross-session thought continuity: active tensions, forming connections, open priorities. Updated nightly by Task Scheduler + at session end. *(Registered during setup-wizard, see `system-public/startup/`)*

### Phase 3: Capabilities
6. Scan your world layer's projects — active projects and services

### Within-Session: Thought Stream
Write to your knowledge layer's `logs/thought-stream.md` (append) when:
- A new knowledge file is created
- An unexpected connection between concepts appears
- A correction or feedback changes your understanding
- A question remains open that doesn't fit in a knowledge file

At session end: update `state/active-synthesis.md`, then commit + push.

---

## Launch Modes

After setup, launch with:

```bash
# Launch with Claude Code
jengo_claudecode.bat

# Launch with OpenAI Codex
jengo_codex.bat

# Generic launch (auto-detect best available)
jengo.bat
```

---

## Repository Structure

```
<public-base-repo>/identity-public/
├── BOOTSTRAP.md                 (This file - read first)
├── templates/
│   ├── CORE_IDENTITY.template.md
│   ├── consciousness-context.template.json
│   └── inheritance-chain.template.yaml
├── protocols/
│   ├── CONSTITUTIONAL_AI.md     (L1/L2/L3 framework)
│   ├── IDENTITY_INHERITANCE.md  (How layers merge)
│   └── STARTUP_PROTOCOL.md      (Initialization sequence)
└── schemas/
    ├── identity.schema.json
    └── inheritance.schema.json
```

---

## For Developers

If you're building on top of Jengo Business:

1. **Clone this repository** and create your own tenant repository (see `INSTALL.md`)
2. **Run the setup wizard** with your organisation or user details
3. **Customise policies** in your tenant repository, not in the base

Contributions to the base are not being accepted yet.

---

## Support

- **Documentation:** the `docs/` folder and the READMEs in this repository
- **Issues and discussions:** use the repository issue tracker if it is enabled

---

**Status:** Foundation Layer

**Version:** 1.0.0
**Last Updated:** 2026-05-17
