---
title: GUI-reveal launchers are a cross-system risk class, not a one-repo bug (Rule 28)
source: JengoWork task 603 (jengo-live-meeting), PR #6
type: pattern
date_integrated: 2026-08-25
tags: [tool-safety, shell-tools, run_command, remote-execution, zero-tolerance]
relevance_to_jengo: Companion note to the detailed root-cause doc — generalizes the finding
  to every Jengo instance with shell/command tool access, and points at the jengo-agi gap
  this exposed.
---

# GUI-reveal launchers are a cross-system risk class, not a one-repo bug (Rule 28)

Full root-cause writeup, architecture, and the shipped fix for `jengo-live-meeting`:
`knowledge/jengo-live-meeting-explorer-launch-wrong-machine-603.md`. This note only covers
what's genuinely new beyond that doc: the finding generalizes past the one repo.

## Core Claim

Any Jengo instance exposing a generic shell/command tool to a model, on a host the asking
human is not physically using, carries the identical latent risk the jengo-live-meeting bug
exposed: a "show me where this is" request can trigger a GUI-reveal launcher
(`explorer.exe`/`start`/`Invoke-Item`/`open`/`xdg-open`) that opens a window invisible to the
human, often while ALSO reporting a false error (many of these launchers exit non-zero on
success, and a generic exec wrapper treats that as failure).

## Implications for Jengo

- Formalized as **Rule 28** in `jengo-system-private/rules/zero-tolerance.md`: never launch a
  GUI-reveal command from a shell tool on a shared/remote host — answer with the literal path
  instead, resolved via read-only tools already available.
- **This orchestration session's own Bash/PowerShell tool access is in scope for Rule 28** —
  it runs on this same shared dev server, not on the owner's own device when he's reading a
  reply remotely.
- **jengo-agi's own orchestration tool surface has no equivalent guard yet** (checked
  2026-08-25: no "explorer" references in `jengo-system-private` outside binary build
  artifacts and unrelated `curiosity-explorer.ps1`/`ground-truth-validator.ps1` tool names).
  Not fixed this session — out of scope for the jengo-live-meeting task — flagged as a
  follow-up for whoever next touches jengo-agi's tool-execution path.

## Actionable Takeaway

When implementing or reviewing ANY tool that lets a model run arbitrary shell commands on a
host distinct from the asking human, check for the whole class of GUI-reveal launcher
commands, not just the one exact command a bug report happened to name — and intercept before
execution (deterministic, testable) rather than trying to make the launch "succeed" more
gracefully or only fixing its exit-code interpretation.
