---
title: jengo-agi board dispatch is now priority-weighted (task 3398 implemented, PR #200)
source: JengoWork task 3398, jengo-agi, PR #200
type: pattern
date_integrated: 2026-09-14
tags: [jengo-agi, orchestration, dispatch, priority, weighted-random, testing]
relevance_to_jengo: any future task touching OrchestrationService.SelectPrimaryFromBusiestBoard or ClickUpTask's priority fields; also a reusable headless-verification pattern for jengo-agi frontend+backend combo changes
---

# jengo-agi board dispatch is now priority-weighted (task 3398 implemented, PR #200)

## Core Claims

1. `OrchestrationService.SelectPrimaryFromBusiestBoard` no longer picks the busiest board
   deterministically. It now runs a weighted-random lottery whenever real per-board contention
   exists (more than one pickup-able candidate on some board): weight =
   `PriorityScore * average WorkItem.Priority of the board's pickup-able items *
   min(that count, MaxTasksPerSession)`. Falls back to the exact pre-3398 FIFO behavior when no
   board has more than one candidate — this is the common case and stays fully deterministic.
2. `MonitoredProject.PriorityScore` (int, default 5, clamped >=1 in
   `ProjectConfigurationService.UpdateProjectFull`) is the new per-board weight, editable via the
   existing Projects tab (a plain number input added next to Frontend URL).
3. `ClickUpTask.GetPriorityLevel()` — the first of the two dead priority hooks task 3398's own
   refinement note named — was not just unread, it was silently BROKEN on real data: JengoWork's
   wire `priority` field is an object (`{"id":"3","priority":"normal"}`), never a bare
   Number/String, so the method's own `JsonElement.ValueKind` checks never matched and it always
   returned the hardcoded fallback (3). It is now deleted and replaced by
   `GetTaskPriorityWeight()`, a WSJF-style value/effort ratio (`10 * value/effort`, clamped
   1-1000) using the existing refinement-stage `value`/`effort` Fibonacci fields — which were
   never even deserialized onto `ClickUpTask` before this task (grep found zero properties for
   them despite the wire always sending both).
4. The second dead hook — batchable-task count — is satisfied by reusing the exact
   `Source::ListId` grouping `IsBatchMate`/`CollectBatchMatesAsync` already use, capped at
   `Orchestration:MaxTasksPerSession` (default 5), rather than re-deriving a parallel notion of
   "board busyness."
5. The existing `SelectPrimaryFromBusiestBoardTests` suite (task 1791) pinned fully deterministic
   outcomes for real-contention scenarios (`Assert.Same(busy1, primary)` with no draw injection)
   — these had to be REWRITTEN, not just left alone, once the tie-break became genuinely
   stochastic. The fix: add an optional `Func<double> nextDouble` parameter (defaults to
   `Random.Shared.NextDouble`), inject a fixed value per test, and hand-compute which board's
   weight-range that draw lands in (documented inline per test). The pure fallback tests (no
   board has >1 candidate) needed zero changes — proof the fallback path is untouched.

## Key Relations

- Board selection weight function → now reads → `MonitoredProject.PriorityScore` (via a new
  `ProjectConfigurationService.GetProjectForBoard(source, listId)` helper) AND
  `WorkItem.Priority` (already existed, previously unread) AND the same board-grouping
  `IsBatchMate`/`CollectBatchMatesAsync` use for batching.
- `WorkItem.Priority` for JengoWork-sourced items → now populated by → `GetTaskPriorityWeight()`
  (value/effort ratio), not `GetPriorityLevel()` (deleted — see Actionable Takeaways).
- `GetProjectForBoard` mirrors → `JengoWorkMonitor.GetTaskDetailsAsync`'s own resolution — match
  a JengoWork-sourced WorkItem's `ListId` against `MonitoredProject.JengoWorkListId`, NOT
  `MonitoredProject.ListId` (a separate, small-integer id space — see
  `DifferentSourcesSameListId_CountedSeparately`, task 1791).

## Implications for Jengo

- Confirms and NARROWS `jengo-agi-live-spare-port-ui-test-worker-off-by-default-2993.md`'s own
  scoping: that note's "Implications" section says the live spare-port + Playwright pattern is
  for "a pure `wwwroot/index.html` Vue-markup change (no `.cs` logic touched)". This task's own
  diff touched FIVE `.cs` files plus `wwwroot/index.html`, and the pattern was still safe and
  used successfully — because the actual safety mechanism (`_jengoWorkWorkerEnabled` defaulting
  false in a fresh worktree with no prior `bin/Debug/.../configuration.json`) is about RUNTIME
  STATE, not which source files changed. The dashboard even surfaced "Orchestrator is PAUSED"
  and "JENGOWORK WORKER: PAUSED" directly in the UI, an extra visible confirmation beyond the
  file-grep check. Generalize the narrowing: the live spare-port pattern is safe for ANY
  jengo-agi change (backend or frontend) as long as the worktree's own build output has never
  had `jengoWorkWorkerEnabled: true` written to it — re-verify that specific fact each time
  (grep the file before AND after the run), not the shape of the diff.
- A "weighted-random replaces a deterministic tie-break" DoD item is a strong signal that
  EXISTING deterministic tests pinning the old behavior will need real rewrites, not just
  extension — check for this before assuming new tests are purely additive. The injectable
  `Func<double> nextDouble` (or an injectable `Random`) pattern is the reusable fix: keep the
  production default real-random, let tests supply an exact draw and document which weight-range
  it lands in inline.
- A Fibonacci `value`/`effort` field pair that's "already used for the refinement score gate"
  elsewhere in the codebase is not automatically deserialized everywhere the wire sends it —
  check the actual DTO class (here, `ClickUpTask` in `TaskBoardModel.cs`) before assuming a field
  used by one consumer (`TaskScoreGate.cs`, which only ever WRITES scores, never reads them back
  off a fetched task) is available to a different one.

## Connections to Existing Knowledge

- [[jengo-agi-dead-priority-hooks-no-board-weighting-3398]] — the refinement-stage diagnosis this
  task implements; this note is its "what actually shipped" follow-up, including the correction
  that `GetPriorityLevel()` wasn't merely unread but silently broken on real data.
- [[jengo-agi-live-spare-port-ui-test-worker-off-by-default-2993]] — narrowed here: the pattern's
  safety condition is about build-output state, not diff scope (backend vs. frontend).
- [[jengo-agi-claude-account-pool-rotation-3071]] — unrelated "pool"/"rotation" naming in the same
  service; still worth the standing reminder not to confuse the two when grepping.

## Actionable Takeaways

- Before touching `SelectPrimaryFromBusiestBoard` again, remember its signature now has THREE
  optional parameters beyond the original two (`getBoardPriorityScore`, `maxBatchSize`,
  `nextDouble`) — all default to production-safe values, so existing callers with the old 2-arg
  call shape still compile and behave identically only in the "no real contention" fallback path;
  any call site relying on the OLD real-contention behavior (deterministic max-wins) needs an
  explicit look, since that branch is now genuinely stochastic.
- `ClickUpTask.GetPriorityLevel()` no longer exists — do not resurrect it as a priority source;
  its ClickUp-priority-object wire shape was never actually parseable via the old Number/String
  checks on JengoWork's real data.
- When adding a live spare-port verification to a jengo-agi PR that touches `.cs` files (not just
  markup), still do the pre/post `configuration.json` grep — don't skip it just because the
  existing note frames the pattern as frontend-only.
