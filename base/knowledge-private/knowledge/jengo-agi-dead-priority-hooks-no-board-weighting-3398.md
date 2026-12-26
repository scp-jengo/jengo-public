---
title: jengo-agi board dispatch has no priority weighting; two priority hooks already exist as dead code
source: JengoWork task 3398 (refinement session), 2026-09-14
type: pattern
date_integrated: 2026-09-14
tags: [jengo-agi, orchestration, dispatch, priority, dead-code]
relevance_to_jengo: any future task touching how jengo-agi picks which board/task to dispatch next
---

# jengo-agi board dispatch has no priority weighting; two priority hooks already exist as dead code

## Core Claims

1. jengo-agi's board selection (`OrchestrationService.SelectPrimaryFromBusiestBoard`,
   `Services/OrchestrationService.cs:1793-1822`) picks the "busiest" board — whichever board has
   the most queued pickup-able tasks — tie-broken by FIFO. No priority/weight field on a
   board/project is ever consulted.
2. `MonitoredProject` (`Services/ProjectConfiguration.cs:12-135`) has no priority field today.
   `ProjectConfigurationService.GetEnabledProjects()` returns projects unsorted.
3. **Two per-task priority signals already exist in the codebase but are dead code for dispatch
   ordering:** `ClickUpTask.GetPriorityLevel()` (`Services/TaskBoardModel.cs:161-180`) sets
   `WorkItem.Priority` at enqueue time (`OrchestrationService.cs:1540`) — nothing ever reads
   `.Priority` for ordering. Separately, JengoWork's `value`/`effort` Fibonacci fields
   (`Services/TaskScoreGate.cs`) are used only for the refinement score-gate — never read by
   `OrchestrationService.cs` or `JengoWorkMonitor.cs` to influence dispatch order.
4. Batching across multiple tasks in one session already exists and works:
   `CollectBatchMatesAsync` (`OrchestrationService.cs:1864-1904`), capped by
   `Orchestration:MaxTasksPerSession` (default 5, clamped 1-20). It requires same
   `Source`+`ListId` (same board) but has no priority awareness.

## Key Relations

- Board selection (busiest-board heuristic) → does not read → per-task `WorkItem.Priority` or
  `value`/`effort` → these exist only for other purposes (score-gate, unused UI field).
- Batching (`CollectBatchMatesAsync`) → orthogonal to → board selection; the two never interact
  today (a board with many batchable tasks gets no dispatch-likelihood boost from that fact).

## Implications for Jengo

Any future task that wants to bias jengo-agi's dispatch order by priority/importance should:
- Add a `PriorityScore` (or similar) field to `MonitoredProject`, not invent a new task-priority
  field — `WorkItem.Priority` and `value`/`effort` already carry per-task priority information,
  just unread.
- Replace/extend `SelectPrimaryFromBusiestBoard`'s board-count tally with a weighted function
  that combines the new board score with these already-existing (but unused) per-task signals
  and the batchable-task count from `CollectBatchMatesAsync`.
- A "higher likelihood, not guaranteed" framing in a feature request (task 3398 used this exact
  language) maps to weighted-random selection, not a deterministic highest-score-wins sort — this
  is a legitimate design call to make during refinement without needing a the owner decision.

## Connections to Existing Knowledge

- [[jengo-agi-no-per-project-context-cache-single-dispatch-hook-788]] — same `OrchestrationService.cs`
  dispatch chokepoint area; that note documents the enqueue-time `WorkItem` fan-in, this note
  documents the priority fields riding along in that same `WorkItem` that never get consumed.
- [[jengo-agi-claude-account-pool-rotation-3071]] — a different, unrelated rotation mechanism
  (Claude CLI credentials) in the same service; don't confuse the two when grepping for "pool"/
  "rotation" language in `AgentCoordinator.cs`.

## Actionable Takeaways

- Before speccing any "make jengo-agi smarter about picking work" ticket, grep
  `OrchestrationService.cs` for `.Priority` and `SelectPrimaryFromBusiestBoard` first — the
  per-task priority plumbing is very likely already half-built and just needs a consumer, not a
  new field.
