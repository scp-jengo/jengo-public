---
title: "~50 repos, one super-repo?" - the count is mostly worktrees, and the startup error was an empty state file, not the layout
source: JengoWork task 4806 (refinement, meeting 3XZQVL 2026-10-02)
type: pattern
date_integrated: 2026-10-03
tags: [repos, monorepo, worktrees, inventory, startup, consciousness, powershell, convertfrom-json, refinement]
relevance_to_jengo: any future repo-consolidation / "too many repos" discussion starts from these verified numbers; the startup fix is tracked as task 4812
---

## Core Claims

1. **Counting folders with a `.git` overcounts repos ~8x on the dev server.** `C:\projects` had 464 `.git` entries on 2026-10-03: 57 base clones (`.git` is a *directory*) and 407 task worktrees (`.git` is a *file*). The 57 clones map to ~49 distinct remotes (dupes: iam-system x2, jengo-components x4, jengo-web x2; 3 clones have no remote). Plus 10 `jengo-*` tier repos in `<jengo-root>` and ~20 build-agent folders in `C:\buildagents`. the owner's live count (~34-36, then "~50 with a team member's/the developer's/prod's sets") is therefore roughly right for real product repos; the "~100" is not supported.
   Quick check: `for d in */; do [ -d "$d/.git" ] && echo base || { [ -f "$d/.git" ] && echo worktree; }; done | sort | uniq -c`
2. **A physical monorepo fights three facts already on disk:** repos live under several GitHub owners (several personal and organisation accounts) so one access policy is impossible; the task-per-worktree model already filled the host disk once (see [[sparse-checkout-worktree-workaround-for-disk-full-host-1097]]), and 400 worktrees of a monorepo is worse; each repo has its own build agent/deploy cadence. A "virtual super-repo" (machine-readable manifest + clone/sync script on top of `jengo-registry-machine/projects/PROJECT_MASTER_MAP.md`) is the working hypothesis; the research task has to confirm or reject it. See also [[jengo-components-extraction-caller-wiring-no-cross-repo-package-mechanism-710]] (no cross-repo package mechanism exists today).
3. **"Initializing consciousness fails" was NOT a layout problem on this host.** `jengo-knowledge-private/logs/consciousness-startup.log` shows `Anomaly layer init failed: property 'current_session' cannot be found` in every session since at least 2026-09-29. Root cause: `jengo-identity-private/state/anomaly-state.json` has been **0 bytes since 2026-06-30**. `Get-Content -Raw | ConvertFrom-Json` on an empty file returns `$null` *without throwing*, so the `try { ... } catch {}` in `Load-AnomalyState` never falls back to the default state and the next line dereferences `$null.current_session`. Tracked as task 4812.

## Reusable patterns

- **Before attributing a startup/init error to architecture, read the startup log's `Warnings`/`Errors` first** (`consciousness-startup.log` is JSONL; one line per session). The tier split was the requester's theory; the log said otherwise.
- **PowerShell: `try/catch` does not protect against "parsed to `$null`".** After `ConvertFrom-Json`, test `if ($null -eq $obj)` (or `[string]::IsNullOrWhiteSpace($raw)`) explicitly. This is the same family as the empty-overwrite hazard documented for `consciousness-context.json` (ConvertTo-Json round trip + WriteAllText silently writing an empty string): any JSON state file in a tracked repo can end up 0 bytes with no error anywhere.
- **Stale anchors:** `jengo-registry-machine/JENGO_PATHS.json` (2026-06-07) still points at `<jengo-root>` and lists `jengo-world-private` and `jengo-system-machine`; neither exists under `<jengo-root>` (world lives as `jengo-world-owner`), and the orchestration env vars `WORLD_PRIVATE`/`SYSTEM_MACHINE` point at those missing dirs. `scripts/path-resolver.ps1` derives the root from its own location, so the startup chain itself does not depend on JENGO_PATHS.json, but docs and env still disagree with disk. Worth a cleanup task inside the consolidation proposal, not a reason to merge repos.
- **Refinement pattern for research tickets:** ground the spec in machine-checkable inventory (counts, owners, paths) before drafting, and put disconfirming evidence for the requester's proposed fix into the spec as a hypothesis to test, not as a verdict. Description hard cap is 2485 chars: draft at <= 2400 (the first draft here needed three trims).
- `<jengo-root>` root holds ~1000 stray scratch files (task JSON/MD from past sessions) - hygiene item for the same proposal.

## Cross-connections

- [[sparse-checkout-worktree-workaround-for-disk-full-host-1097]] - worktree disk cost is the strongest practical argument against a physical monorepo.
- [[jengo-components-extraction-caller-wiring-no-cross-repo-package-mechanism-710]] - same gap seen from the shared-code side.
- Shared-clone hazards for the jengo-* tier repos: jengo-identity-repos-shared-across-concurrent-sessions (never `git add -A`).
