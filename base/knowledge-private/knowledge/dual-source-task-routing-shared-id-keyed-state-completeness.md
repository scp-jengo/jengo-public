---
title: Adding a second task source requires auditing every call site that touches shared id-keyed state, not just the main dispatch path
source: task 869efqfd4 (jengo-agi, "Add a JengoWork worker"), PR #67, 2026-08-08
type: pattern
date_integrated: 2026-08-08
tags: [multi-source-routing, completeness, review-rounds, orchestration, loop-detection]
relevance_to_jengo: directly extends Step 0's "check for existing PR / apply reviewer feedback" flow whenever a task adds a second backend/source to an existing single-source system
---

# Dual-source task routing — audit every shared-state call site, not just the happy path

## Core Claims

1. When a system that only ever spoke to ONE external source (ClickUp) grows a second,
   API-shape-compatible source (JengoWork), the naive integration only routes the code paths
   that are obviously "per task" — poll, self-assign, status-gate. It's easy to miss code paths
   that operate on a *shared, id-keyed side structure* built up across many tasks over time,
   because those paths don't visibly mention "ClickUp" or "task" in the immediate context.
2. `jengo-agi`'s `_loopTracking` dictionary (keyed by raw task id, no source field) is exactly
   this kind of shared structure. Three review rounds on the same PR (#67) progressively found
   gaps: round 1 — the two most obvious integration points (persisting the board-id field, a
   wrong vault-key drive letter). Round 2 — none (those were confirmed fixed). Round 3 — two
   deeper gaps, both reachable only through `_loopTracking`: the watchdog `WorkItem` built in
   `CheckForLoopingTasksAsync` never set `Source` (silently defaulting to ClickUp), and
   `AutoBlockTaskAsync` hardcoded raw `_clickUpClient` HTTP calls with the response never
   checked — so a JengoWork task that reached the auto-block threshold would never actually get
   blocked, yet lost its tracking entry anyway (no circuit breaker).
3. The tell that a call site needs source-routing: it takes a bare `taskId` string (not a
   `WorkItem` or a live-fetched task object) and calls out to an external API. A bare id has no
   source field riding along with it — the routing has to be re-derived at that call site, and
   it's easy to forget precisely because the call site "looks like" internal bookkeeping, not a
   task-source integration point.

## Key Concepts

- **Numeric-id heuristic.** This codebase's actual routing key: JengoWork task ids are pure
  digits; ClickUp task ids always contain letters. `ReconcileLoopTrackingAsync` had this right
  from round 1's PR; the gap was that the *same* heuristic wasn't copy-pasted (or better,
  factored out) to the two other places touching the same dictionary.
- **Fail-open discipline extends to the routing layer, not just the network layer.** The
  original `AutoBlockTaskAsync` already had try/catch fail-open around the network call, but
  the deeper bug was structural: it never checked whether the block actually landed before
  removing the loop-tracking entry. A "fail open" block that silently no-ops but still clears
  its own tracking state is worse than a hard failure — the circuit breaker looks armed but
  isn't.

## Architecture / Mechanism

Fix applied in the round-3 commit (7d19115):
1. Extracted the numeric-id heuristic into one shared `IsJengoWorkTaskId(taskId)` helper,
   used by all three call sites (`ReconcileLoopTrackingAsync`, the watchdog dispatch loop,
   `AutoBlockTaskAsync`) — a single point of truth instead of three independent copies that
   could silently drift out of sync on a future edit.
2. Watchdog `WorkItem` now sets `Source` and picks the right `Url` format (JengoWork base URL
   vs. `app.clickup.com`), so the downstream prompt-routing preamble
   (`BuildJengoWorkApiNote`, keyed off `work.Source`) fires correctly for a looping JengoWork
   task too.
3. `AutoBlockTaskAsync` now calls through `_jengoWorkMonitor`/`_clickUpMonitor`'s existing
   `SetTaskStatusAsync`/`PostTaskCommentAsync` methods (both already response-checked,
   fail-open, and logged) instead of a second, unchecked, raw-HttpClient implementation — and
   only clears the loop-tracking entry once the status PUT actually returned success.

## Implications for Jengo

- Whenever a task adds a second source/backend to an existing single-source system: after
  wiring the obvious per-request paths, explicitly grep for every other place that operates on
  IDs from that domain in isolation (caches, dictionaries, cooldown trackers, audit logs,
  loop-detection state) — anything keyed by a bare id with no source tag riding along. Each one
  is a candidate for the same class of bug this PR had three rounds of.
- When the SAME routing heuristic is needed at 2+ call sites, factor it into one helper on the
  first duplication, not the third — reviewers will keep finding the uncopied instances one at
  a time otherwise, costing a full review round each time.
- A "fail open" catch block is not sufficient on its own for a circuit-breaker/threshold
  mechanism — audit whether the code ALSO unconditionally clears its own armed/tracking state
  regardless of whether the protected action actually succeeded. If so, the breaker can silently
  disarm itself on every transient failure.

## Connections to Existing Knowledge

- `worktree-wip-diverges-from-open-reviewed-pr-prefer-pr-branch.md` — same task/PR, the
  worktree-selection side of this session (a divergent, larger WIP existed for the same task
  ID and had to be correctly ignored in favor of building the round-3 fix directly on the
  reviewed PR branch).

## Actionable Takeaways

- If jengo-agi (or any future Jengo-built system) grows a THIRD task source someday, grep for
  `_loopTracking`, `_taskCooldowns`, and any other bare-id-keyed dictionary FIRST, before
  wiring the poll/dispatch path — those are the call sites most likely to be missed across
  multiple review rounds.
