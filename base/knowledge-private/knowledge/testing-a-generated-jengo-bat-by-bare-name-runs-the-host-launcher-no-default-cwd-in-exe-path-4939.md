---
title: Testing a generated jengo.bat by bare name runs the HOST's launcher (NoDefaultCurrentDirectoryInExePath=1) - always use the full path
source: task 4939 (OSR-14 documentation set, owner/jengo PR #2), 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [windows, cmd, launcher, jengo-bat, testing, side-effects, orchestration-host, osr]
relevance_to_jengo: any session that verifies a Jengo launcher (distribution installs, OSR-13 clean-environment test, future launcher PRs) on the orchestration host can trigger the real operator launcher and its consciousness/bridge prep scripts without noticing.
---

# A bare `jengo.bat` is not the file in the current folder on this host

## What happened

While verifying the documented launcher flags, I ran scratch instances through `cmd /c "cd /d <instance> && jengo.bat --unsafe ..."` with a stand-in `claude.cmd` first on `PATH`.
The output said `JENGO - Autonomous Development Agent ... Root: <jengo-root>` and `[prep] Initializing consciousness...` - the host's own launcher (`<jengo-root>\jengo.bat`), not the instance's. The stand-in `claude` was what it launched, so no real session started, but the prep phase ran four times.

Cause: the environment variable `NoDefaultCurrentDirectoryInExePath=1` is set on this host. With it, `cmd.exe` does not search the current directory for a bare command name, so `jengo.bat` is resolved through `PATH` and finds `<jengo-root>\jengo.bat`. (`.\jengo.bat` and the full path are unaffected.)

## Side effects (real, small, disclosed)

The host launcher's prep scripts regenerated transient session state in `jengo-identity-private/state/`: `bridge-reset.json`, `consciousness-context.json`, `consciousness_tracker.yaml`, `anomaly-state.json`, `anomaly-log.jsonl` (these are rewritten at every real launch and were last committed in August). I did not revert them: the repo is shared and other sessions write the same files, so a `git checkout` could clobber live work. The "bridge reset" step is the part that could in theory affect a concurrent session.

## How to apply

1. Test any generated launcher by its **full path** (`cmd /c ""C:\path\to\inst\jengo.bat" --flag"`) or `.\jengo.bat` from PowerShell. Never by bare name on this host.
2. Before running any `.bat`/`.cmd` whose name matches something already on `PATH`, check `where <name>` and `$env:NoDefaultCurrentDirectoryInExePath`.
3. A stand-in program first on `PATH` only protects the runtime call. It does not protect against the wrong launcher script running its own prep.
4. If it happens anyway: look at `git status` of the shared identity/knowledge repos, report it in the PR/comment, and do not "clean up" shared state blindly.

This is also user-facing: the distribution's `docs/INSTALL.md` troubleshooting table and `docs/STATUS.md` known issue 10 now say to always start an instance as `.\jengo.bat`.

Related: [[windows-profile-delete-stuck-hive-task-scheduler-force-unload-3782]] (another host-global Windows surprise), jengo-system-private `CLAUDE.md` (worktree/shared-repo rules).
