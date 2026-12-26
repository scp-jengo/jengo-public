---
title: New work-source routing covers the happy path but misses the downstream loop/auto-block safety net
source: task 869efqfd4 (jengo-agi PR #67, JengoWork worker)
type: pattern
date_integrated: 2026-08-08
tags: [code-review, source-routing, multi-tenant, safety-net, jengo-agi, orchestration]
relevance_to_jengo: Jengo's own orchestrator is the reviewed system — this is a self-referential finding about a gap in Jengo's own dispatch safety net for a newly added work source.
---

# New work-source routing covers the happy path but misses the downstream loop/auto-block safety net

## Core Claims

1. When a codebase gains a second, API-shape-compatible "source" for the same kind of
   work item (here: JengoWork tasks.a client project.com next to ClickUp), the obvious
   rule-based paths (self-assign, post-session status gate, pre-spawn live-status guard,
   merged-PR short-circuit) get routed correctly because they sit directly on the
   request/response cycle the implementer is actively testing.
2. Paths that are several calls downstream of a background reconciliation loop — not
   directly on the happy path an implementer manually exercises — are the ones most
   likely to be missed, even when a nearby function in the SAME commit already proves
   the author knows how to route by source.
3. A commit/PR-body claim of "routes every rule-based path" is a completeness claim,
   not a fact — grep every consumer of the shared, source-agnostic data structure
   (here: the `_loopTracking` dictionary, whose keys "carry no source marker" per the
   author's own code comment) for hardcoded single-source API calls.

## Key Concepts

- **Happy-path routing vs. safety-net routing**: the rule-based paths tied to a single
  dispatch cycle (spawn → work → finish) get manual attention because a "how to test"
  smoke test exercises them directly. The paths tied to a periodic background sweep
  (loop-detection, auto-block) only fire after N repeated cycles — never exercised by a
  single manual smoke test, and easy to leave on the old, single-source hardcoded call.
- **Numeric-id heuristic**: this PR distinguishes JengoWork ids (pure digits) from
  ClickUp ids (always contain letters) to route lookups on a dictionary whose keys carry
  no explicit source tag. The heuristic itself was applied correctly in
  `ReconcileLoopTrackingAsync` — but not propagated to `AutoBlockTaskAsync` or the
  watchdog `WorkItem` constructed in the same file, one function away.

## Architecture / Mechanism

In `Services/OrchestrationService.cs` (jengo-agi):
- `ReconcileLoopTrackingAsync` (correctly routed) feeds `CheckForLoopingTasksAsync`.
- `CheckForLoopingTasksAsync` builds a watchdog `WorkItem` (never sets `Source`, defaults
  to ClickUp) and calls `AutoBlockTaskAsync(taskId, entry)` — which takes a bare
  `string taskId`, no `WorkItem`, no source context at all, and hardcodes
  `_clickUpClient.PutAsync("https://api.clickup.com/...")`.
- Net effect: a JengoWork task that loops past `AutoBlockThreshold` never actually gets
  blocked (the PUT/POST 404 silently — the code never checks the response status), yet
  the local `_loopTracking`/`_taskCooldowns` entries are removed anyway on the same code
  path — so the circuit breaker resets and the task can loop past the threshold
  indefinitely with zero terminal state ever reached.

## Implications for Jengo

This is Jengo's own orchestrator. The `[AUTO-BLOCKED]` hard-stop that the review protocol
(this very document you're reading this from) treats as "highest priority" depends on
`AutoBlockTaskAsync` actually landing on the right system: a circuit breaker that targets the
wrong source silently never trips, and a looping task keeps consuming dispatch cycles.

## Connections to Existing Knowledge

Same failure family as `review-parallel-implementation-path-ungated-869ebn59q.md` (a new
gate applied to only one of two parallel implementations) and
`review-modular-checker-shared-field-unconsumed-869cf620x.md` (a computed field no
consumer reads) — in all three, the newly-added mechanism is provably correct in
isolation, and the gap is a *different, nearby* consumer of the same shared state that
never got updated to match.

**Third confirmed instance (2026-08-09, task 41):**
`clickupmonitor-empty-listid-jengowork-only-project-poll-bug-task41.md` —
`ClickUpMonitor.PollForNewTasksAsync`/`RefreshCachedCountsAsync`/`CheckForStaleTasksAsync`
never filtered out JengoWork-only projects (empty `ListId`), guaranteeing a ClickUp `400`
every poll cycle for the `TaskManager` project, even though `JengoWorkMonitor` (added in
the same PR #67) already filters correctly by `JengoWorkListId`. Found while independently
verifying that the JengoWork worker dispatches end to end — the actionable takeaway below
predicted this exact bug class before it was found.

## Actionable Takeaways

When reviewing a PR that adds routing/dispatch logic for a NEW parallel source next to an
existing one:
1. Find every function that consumes the SAME shared, source-agnostic keying scheme
   (a dictionary keyed by raw id, a cache, a queue) that the new routing logic touches.
2. Check each one individually for a hardcoded single-source API call, even if a sibling
   function three lines away already proves the author applied the routing pattern
   correctly once.
3. Weight background-sweep / periodic-reconciliation consumers higher than request-cycle
   consumers — they're structurally the ones a manual "toggle it on and watch one task"
   smoke test can never exercise.
