---
title: TaskManager 5522 - a human-accepted score marker needs an invalidation rule (rework), and self-heal index names must equal EF's default
source: JengoWork task 5522 review of <github-org>/taskmanager PR #362 (2026-10-14)
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, confidence-monitor, advance-hold, self-heal, ef-core, sqlite, review]
relevance_to_jengo: any "remember that a human accepted X" marker is a second gate that can outlive the situation the human judged; and TaskManager's raw-SQL self-heal can silently double an index on every fresh DB
---

# What the PR did (PR #362, squash-merged to develop as d7d9d46 after review; task 5522 -> testing, review_confidence 78)

Approving an advance hold (Approve button, or a human moving the held task FORWARD) now records
`AcceptedConfidenceScores(WorkItemId, Stage, Value)`. The cross-stage confidence monitor
(`ConfidenceMonitorBackgroundService.SweepBoardAsync`) skips a prior stage whose stored score still
equals the accepted value, so the 5142 loop (approve 74 -> monitor backsteps review -> todo 37 s
later) is gone. The write-time hold decision (`ConfidenceAdvanceService.OnConfidenceSetAsync`) was
extended the same way: an agent re-writing the SAME accepted value is not re-parked.

# Two findings fixed on the branch during review

1. **Stale acceptance after rework (design gap, found by tracing the write-time extension).**
   The marker was only cleared by a reject, a fresh hold, or a human backward move *while a hold was
   active*. A review failure (review -> todo by an agent or a human, no hold active) kept
   `(execute, 74)`; the re-implementation then honestly scored 74 again, matched the old row and was
   auto-advanced with NO human decision - the very gate the hold exists to enforce. Honest agent
   scores cluster on round numbers, so an identical re-score is not far-fetched.
   Fix (`TransitionEventService.RecordCoreAsync`): any backward move (`BackwardTransitionMap.IsBackStep`,
   any actor, incl. the monitor's own backstep) deletes the accepted rows of every stage with
   `StepOfStage(stage) >= destinationStep`; earlier stages stay accepted (that work is not redone).
   Regression test `BackwardMove_forgetsAcceptedScoresOfTheStagesItReenters_butKeepsEarlierStages`
   fails with the block disabled (checked) and passes with it.
2. **Self-heal index name drift.** Every sibling `CREATE INDEX IF NOT EXISTS` in `Program.cs` uses EF's
   default name (`IX_<Table>_<Col1>_<Col2>`). The PR named its unique index
   `IX_AcceptedConfidenceScores_WorkItem_Stage` (missing `Id`), so a fresh `EnsureCreated()` DB got
   EF's `..._WorkItemId_Stage` AND the self-heal's twin: two identical unique indexes (double write
   cost). Seen by booting the PR build on a scratch DB and listing `sqlite_master`. Renamed to EF's name.

# Reusable checks

- When a PR adds a "a human accepted this value" marker keyed on (entity, stage, value), ask what
  ENDS the acceptance. Value equality alone is not "the same work"; any step that re-enters the stage
  (rework, backstep) must invalidate it, otherwise every consumer that honours the marker becomes a
  silent bypass of the human gate. Write the negative test first: disable the invalidation, the test
  must fail.
- For TaskManager self-heal blocks: boot the build twice on a scratch DB (second time with the new
  table dropped to simulate a legacy DB) and diff `sqlite_master`; the index list must equal EF's.
  `PORT`/DB via env `ConnectionStrings__Default`, `ASPNETCORE_URLS`, `Confidence__CheckIntervalSeconds=3600`
  (keeps the monitor quiet); kill only the PID you started.
- Not covered by the PR (left, noted in the PR comment): a human SIDEWAYS move inside one step
  (todo -> busy) and a move out of a parking lane clear the hold without recording acceptance (same
  as before the PR); the UI button text is unchanged - only the server-written comment says the task
  will not be sent back for this score.

# Connections

- `taskmanager-5428-move-menu-valid-destinations-pr350-dead-session-wip-adopted-across-5417-restructure-and-confidence-hold-at-68.md`
- `taskmanager-selfheal-ordering-incident-1434.md` (self-heal ordering; this one is the NAME-drift sibling)
- Task 5531 (early intent hold) was blocked by this task; it also relies on "a hold cleared by a human move is remembered".
