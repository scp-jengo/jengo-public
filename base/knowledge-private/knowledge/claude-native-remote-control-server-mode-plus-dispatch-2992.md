---
title: Anthropic shipped native Codex-Remote parity in Aug 2026 (claude remote-control server mode + Dispatch) — check before assuming "no native equivalent"
source: JengoWork task 2992, board 31 (Jengo Cloud Workspace)
type: discovery
date_integrated: 2026-09-09
tags: [claude-code, remote-control, dispatch, codex-remote, mobile, jengo-cloud-workspace, provisioner]
relevance_to_jengo: Jengo runs Claude Code sessions for the owner and the whole team via jengo-cloud-workspace's portal; any future task/decision about mobile session access should check current Anthropic docs rather than reuse an old "native doesn't do this" premise
---

# Anthropic shipped native Codex-Remote parity in Aug 2026 — check before assuming "no native equivalent"

## Core Claims

1. Task 2992 was filed on 2026-09-09 with the premise "Anthropic heeft geen gedocumenteerd
   Codex-Remote-equivalent (permanente host in de mobiele app)" (from a conversation earlier the
   same day). A live fetch of `code.claude.com/docs/en/remote-control`, `/desktop`, `/platforms`
   the same day showed this was already stale: Anthropic shipped a "native remote control" update
   in August 2026 that closes most of this gap.
2. **`claude remote-control` (server mode)** is the closest match: run it on a host, and the
   machine appears as a device card in the Claude mobile app's Code tab — tap it, pick a
   directory, and a genuinely NEW session starts there (not just attaching to one already
   running). `--spawn worktree` isolates concurrent on-demand sessions into separate git
   worktrees; `--capacity N` (default 32) is a built-in standby-session-pool equivalent, no
   custom pooling needed. It's a foreground process — surviving a reboot needs an external
   supervisor (NSSM-style service), which Anthropic does not provide.
3. **Dispatch** (Claude Desktop's Cowork tab) is even closer to Codex Remote's "message a task,
   it runs on my host" model: pair the mobile app with a Claude Desktop install, message
   Dispatch a task from the phone, and it decides whether to spawn a Code session on the
   Desktop machine. Requires Claude Desktop (a GUI app) actually running on the host — awkward
   on a normally-headless Windows Server — and requires a Pro/Max plan (NOT Team/Enterprise).
4. Neither route lets the phone "cold-start" a session on a host with nothing already running
   there; some host-side process (the server-mode CLI, or Desktop+Dispatch) must already be up.
   This is the actual boundary of what's native today, not "nothing is native."

## Key Concepts
- **Server mode vs. interactive mode vs. `/remote-control`**: `claude remote-control` (server,
  spawns new on-demand sessions), `claude --remote-control`/`--rc` (one interactive session,
  remote-control-enabled from launch), `/remote-control` (turn remote control on for an
  already-running session). Only server mode actually satisfies "start a NEW session from the
  phone" — the other two require a human already sitting at a terminal to launch them.
- **`remoteControlAtStartup`**: a Claude Code *user*-level setting (`~/.claude/settings.json`)
  that auto-connects remote control for every interactive session that account launches,
  without needing `--remote-control` on the command line. A *project*-level `.claude/settings.json`
  can only force this OFF (`false`), never force it ON — `true` only works at the user level.
  This mattered directly: jengo-cloud-workspace's `jengo.bat`/`jengo-codex.bat` never pass
  `--remote-control` to the underlying `claude` invocation (they only forward a few recognized
  CLI flags, silently drop the rest), so the project's own docs claiming "Remote Control starts
  automatically" were wrong until this setting was seeded per-user at provisioning time.

## Architecture / Mechanism
Both native routes need a persistent host-side agent (CLI process or Desktop app) already
running before the phone can do anything — the phone/web client is a thin remote view into
that agent, never a bootstrapper of a cold machine. This is structurally the same shape as
jengo-cloud-workspace's own portal: it works because the portal server process is already up
and IAM-authenticated, and the phone just opens a browser tab into it.

## Implications for Jengo
- **Don't reuse a stale "Anthropic doesn't support X" premise carried in a task description or
  a prior conversation without a fresh docs check** — Claude Code's remote/mobile feature set
  moved meaningfully in the ~7 months since this session's Jan-2026 knowledge cutoff, and it can
  move again. `code.claude.com/docs/en/remote-control`, `/desktop`, `/platforms` are the
  authoritative pages; `/platforms`' "Work when you are away from your terminal" table is the
  fastest way to re-orient across (Dispatch, Remote Control, Channels, Slack, Self-hosted
  environments, Scheduled tasks) in one read.
- **A doc/onboarding-copy claim of "X starts automatically" is a testable assertion, not
  documentation to trust as-is** — `docs/sessions.md` and the onboarding wizard both asserted
  this for the primary "New Jengo session" path; tracing the actual spawn command
  (`portal/server.js` → `jengo.bat`) showed it was false for that path and true only for the
  secondary "kale Claude" button. Full writeup with the fix (provisioner-seeded
  `remoteControlAtStartup`) and the native-vs-portal decision tree:
  `jengo-cloud-workspace/docs/mobile-new-session-native-vs-portal.md` (PR #22).

## Connections to Existing Knowledge
- `codex-remote-desktop-pairing-host-is-self-2987.md` — sibling task, same board, same day
  (2026-09-09): the reverse question (pairing OpenAI's Codex Remote desktop app to this host)
  was ruled human-only end-to-end (personal login + physical QR scan). Read together: neither
  provider's native mobile-remote-start path can be fully wired up by an agent unattended — one
  because it structurally requires a personal-account interactive login + QR pairing step
  (Codex), the other because it needs a supervised persistent process or a GUI Desktop app kept
  alive on a normally-headless host (Claude) — but Claude's CLI-only server-mode path is closer
  to something an agent could provision/monitor (an NSSM service), while Codex Remote's pairing
  has no such agent-doable half at all.
- `jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md` — same project, prior finding
  that `git push` to this repo does not redeploy the live portal at `C:\jengo-portal`; the same
  caveat applies to this task's `provisioner.js` fix (only takes effect for users provisioned
  AFTER a redeploy, or a manual settings.json edit for existing ones).

## Actionable Takeaways
- Before writing a research/decision doc that claims "native provider X doesn't support Y",
  spend one `WebSearch` + `WebFetch` pass against the provider's current docs — a premise from
  even a same-day earlier conversation can already be outdated for a fast-moving product area
  like AI-agent mobile tooling.
- When a codebase's own docs assert an automatic behavior ("Remote Control starts automatically"),
  trace the actual spawn/config path before trusting it for a task whose Done-when depends on
  that exact behavior — it's cheap to verify and can be the whole task's real bug.
