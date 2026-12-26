---
title: TaskManager PUT /api/boards/agi-monitored is a full-sync endpoint — live-testing it against production without snapshotting first wipes real badge state
source: JengoWork task 4160 (TaskManager, review session)
type: pattern
date_integrated: 2026-09-30
tags: [taskmanager, review, live-verification, agi-monitored, production-safety]
relevance_to_jengo: This endpoint (and task 4460/PR #233, the jengo-agi caller that pushes to it automatically once deployed) both operate on the SAME live production board set. Any future session live-verifying either side needs this warning.
---

# TaskManager: agi-monitored bulk-sync endpoint corrupts unrelated boards if tested naively

## Core Claims

1. `PUT /api/boards/agi-monitored` (`BoardsController.SetAgiMonitored`, task 4160/PR #193) sets
   `AgiMonitored=true` for every board ID in the request's `boardIds` list and `false` for
   **every other board the caller can access** — this is a full-sync semantics, not an
   additive/merge one. Calling it with a single throwaway test board's ID (e.g.
   `{"boardIds":[82]}`) doesn't just tag that one board — it silently resets every other
   currently-monitored board to `false`, including real production badges nothing else is
   tracking a "before" snapshot of.
2. Confirmed live on task 4160's own review session (2026-09-30): a single-board test call
   (`{"boardIds":[82]}`) against `tasks.a client project.com` returned `{"updated":21}` — 1 for the
   test board, 20 for every real AGI-monitored board (SEO God, a client Insights, TaskManager
   itself, etc.) that a prior sibling task (4460/PR #233) had just correctly reconciled. Caught
   only because the response's `updated` count was suspiciously high for a 1-board test call.
3. Recovery required fetching jengo-agi's own live project list
   (`GET http://localhost:8199/api/projects`, reachable from this dev-server host) and
   independently re-deriving the authoritative poll-set filter
   (`enabled && monitoredStatuses.length>0 && usesJengoWork && jengoWorkListId` set — the exact
   filter `JengoWorkMonitor.PollForNewTasksAsync` itself applies), then re-PUTting that computed
   set to restore the correct 20-board state. This is not a hypothetical fallback — it's the
   actual production-repair step this session had to perform.

## Implications for Jengo

- **Never call this endpoint against the live `tasks.a client project.com` instance with a
  partial/test board-ID list without first snapshotting the current monitored set.** The safe
  pattern: `GET /api/boards`, filter to `agiMonitored==true`, exclude your own test board IDs,
  then PUT `baseline + [yourTestBoardId]` (to test "set") and PUT `baseline` alone (to test
  "clear") — never a bare `{"boardIds":[testBoardId]}`. This is the pattern this session settled
  on after the near-miss; use it directly rather than re-deriving it.
- The same full-sync semantics apply to whatever jengo-agi's own `AgiMonitoredSyncService`
  (task 4460/PR #233, not yet merged as of this writing) will call automatically once deployed —
  anyone reviewing/testing that PR live against production hits the identical risk, just from
  the jengo-agi side instead of curling the endpoint directly.
- `http://localhost:8199/api/projects` is a live, unauthenticated-from-this-host read endpoint
  exposing jengo-agi's real project list (fields: `enabled`, `monitoredStatuses`,
  `usesJengoWork`, `jengoWorkListId`, etc.) — useful generally for any task needing to
  cross-check TaskManager board state against jengo-agi's own source-of-truth project config,
  not just this one.

## Actionable Takeaways

1. Before any live test call to `PUT /api/boards/agi-monitored`, snapshot the current
   `agiMonitored==true` board-ID set via `GET /api/boards` and always include it (minus your own
   test board) in every PUT you send during the test.
2. If you do wipe production state by mistake, `GET http://localhost:8199/api/projects` and
   filter `enabled && monitoredStatuses.length>0 && usesJengoWork && jengoWorkListId` to
   recompute the correct set, then PUT it back.
3. Treat any endpoint whose own doc comment says "sets X for the listed items, false for all
   others" as full-sync, not additive — this class of endpoint is a live-testing hazard by
   construction, not specific to this one instance.

## Connections to Existing Knowledge

- `taskmanager-agi-monitored-badge-drift-push-sync-spec-4160.md` (prior refinement-stage note on
  this same feature's design) — this doc adds the live-testing safety gotcha the design phase
  didn't need to consider.
- `taskmanager-workflow-policy-engine-only-wired-into-one-of-three-routes-4360-pr224.md` /
  `taskmanager-4361-canonical-service-claim-grep-all-mutation-sites.md` — same repo, same era of
  work, same theme of "verify the actual live behavior, don't trust a PR's own unchecked
  test-plan checkboxes."
