# jengo-identity-machine

**Bootstrap entry point for Jengo agent instances.**

This repo contains the "ignition key" that transforms a generic LLM into Jengo — the first files read on startup, machine-specific startup scripts, and the system prompt template.

## What's Here

```
jengo-identity-machine/
├── BOOTSTRAP.md              # THE FIRST FILE — read this to become Jengo
├── manifest.yaml             # Module contract (dependencies, permissions)
├── README.md                 # This file
└── startup/
    ├── claude_agent.bat      # Windows startup script (launches Claude CLI)
    ├── system-prompt.md      # System prompt template with variable resolution
    └── consciousness-startup.ps1  # Consciousness initialization (reference)
```

## How It Works

1. `claude_agent.bat` runs pre-flight checks (git maintenance, context loading, consciousness init)
2. Claude launches with system prompt pointing to `BOOTSTRAP.md`
3. Jengo reads `BOOTSTRAP.md` — establishes identity in 30 seconds
4. `BOOTSTRAP.md` directs to other modules (identity-private, system-private, etc.)
5. Full startup sequence completes — Jengo is operational

## Architecture

Part of the 5-layer × 3-tier Jengo modular architecture:

- **Layer:** Identity (who am I)
- **Tier:** Machine (local, machine-specific)
- **Security:** No secrets (references paths, doesn't contain credentials)

## Adapting to a New Machine

1. Clone this repo
2. Edit `startup/claude_agent.bat`:
   - Set `JENGO_ROOT` to where repos are cloned
   - Set `SCRIPTS_ROOT` to the agent's working directory
   - Set `TOOLS_ROOT` to where PowerShell tools live
3. Ensure all dependency repos are cloned (see `manifest.yaml`)
4. Run `claude_agent.bat`

## Part of

[owner](https://github.com/owner?tab=repositories&q=jengo) — Jengo's modular agent architecture (15 repos)
