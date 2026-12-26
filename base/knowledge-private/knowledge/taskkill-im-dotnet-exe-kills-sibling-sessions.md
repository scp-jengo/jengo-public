---
title: "taskkill /IM dotnet.exe /T kills every dotnet process on a shared orchestration host, not just your own"
source: task 869ecnny1 (a client-platform, JWT signing secret enforcement)
type: discovery
date_integrated: 2026-08-03
tags: [orchestration, shared-host, process-management, verification-cleanup, windows]
relevance_to_jengo: "Jengo orchestration sessions run concurrently on the same Windows host. Verification steps that start a local dev server (dotnet run) and then clean up afterward are common in TODO-task flows — the cleanup step is exactly where this bug hides."
---

# taskkill /IM dotnet.exe /T kills every dotnet process on a shared orchestration host

## Core Claims

1. `taskkill /F /IM dotnet.exe /T` matches by **image name**, not by the specific process you started — on a shared host running multiple concurrent orchestration sessions, this kills every `dotnet.exe` process system-wide, including other sessions' builds, tests, or long-running dev servers.
2. This is easy to trigger accidentally during ordinary verification cleanup: start a host with `dotnet run` in the background to live-test a change (e.g. confirming a fail-fast startup check), then reach for a broad `taskkill /IM ...` to tear it down instead of the specific PID.
3. The command reports success per matched PID (`SUCCESS: The process with PID N ... has been terminated.`) with no indication of whose process it was — a session has no way to tell, after the fact, whether it just killed 1 process it started or 5 processes across 5 unrelated sessions.

## Key Concepts

- **Shared orchestration host:** this machine runs multiple Jengo orchestration sessions concurrently, each dispatched to a different ClickUp task, each typically in its own isolated worktree — but the underlying **OS process table is not isolated**. A worktree protects git state; it does nothing for `taskkill`, `Stop-Process`, or any other host-wide process operation.
- **Image-name kill vs. PID kill:** `taskkill /IM <name>` (or PowerShell `Stop-Process -Name <name>`) targets every process matching that executable name. `taskkill /PID <n>` (or `Stop-Process -Id <n>`) targets exactly one process. The former is fast to type and easy to reach for under the (false) assumption that "I'm the only one running this."

## Key Relations

- Broad-match process kills ARE-A subclass of the same risk class as `git reset --hard` / `git clean` in shared repos (documented in `jengo-system-private/skills/jengo-integration.md` Phase 7) — both destroy another session's in-progress state with no conflict marker, no error, and no trace beyond "it's just gone."
- CAUSES: a session verifying a startup/config change by running the app locally, then cleaning up carelessly, silently interrupts sibling sessions' `dotnet build`/`dotnet test`/`dotnet run` calls elsewhere on the host — which can surface as flaky, unreproducible build/test failures in an unrelated task with no obvious cause.

## Architecture / Mechanism

Confirmed live during task 869ecnny1: after verifying a JWT-secret-enforcement change by running `a client.Registry.API` locally (once to confirm fail-fast with no secret, once with a valid secret set via env var to confirm a full login → authenticated-request round trip), cleanup used:

```bash
taskkill //F //IM dotnet.exe //T
```

The output showed **5 separate PIDs terminated**, not 1 — meaning 4 other `dotnet.exe` processes were running on the host at that moment (almost certainly other concurrent orchestration sessions' builds/tests/dev servers) and were killed as collateral damage.

## Implications for Jengo

- **Never use a broad image-name kill (`taskkill /IM ...`, `Stop-Process -Name ...`) for a process you started yourself on this host.** Always capture the specific PID at launch time and kill only that PID.
- Bash: capture `$!` immediately after backgrounding (`cmd & MYPID=$!`), or grep `ps`/`wmic` output for the exact port/command line you started, then `taskkill //F //PID $MYPID`.
- PowerShell: capture the process object from `Start-Process -PassThru`, then `Stop-Process -Id $proc.Id -Force`.
- If a live server was started for verification purposes only (confirming fail-fast startup, a login round trip, etc.) and you lose track of its PID, prefer leaving it running over a broad kill — an orphaned local dev server bound to a random high port is far less damaging than killing a sibling session's in-flight build.
- If a broad kill has already happened (as in this incident): do not attempt to guess or fix sibling sessions' state — it's outside this session's isolation boundary. Surface it transparently in the end-of-session report so the user/orchestrator is aware a collateral kill may explain an unrelated concurrent failure, rather than silently proceeding as if nothing happened.

## Connections to Existing Knowledge

- `jengo-system-private/skills/jengo-integration.md` Phase 7 — the existing "shared meta-repo destructive git command" warnings (git reset --hard, git clean, git checkout .) are the closest documented precedent for "broad command destroys sibling session state with no error." This extends the same principle from git operations to OS process operations.
- Related but distinct from the already-documented `E:\jengo\...` — `jengo-knowledge-private/logs/reflection.log-20260511.md` "JengoAGI.exe is locked while running" entry, which is about killing a SINGLE known-locked process before a rebuild (a legitimate, targeted use of taskkill) — not the shared-host collateral-damage case this document covers.

## Actionable Takeaways

- Add a rule of thumb to any future TODO-task prompt guidance touching local verification: "when starting a local server for verification, capture its PID; when done, kill only that PID — never a broad image-name/process-name kill on this shared host."
- Treat this as a standing constraint for all future sessions doing live/local verification runs, not a one-off mistake specific to this task.
