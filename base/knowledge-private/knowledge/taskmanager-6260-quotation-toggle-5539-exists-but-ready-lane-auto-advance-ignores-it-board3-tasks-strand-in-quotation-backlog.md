---
title: TaskManager 6260 - the per-board quotation switch (5539, PR #440) already exists and board 3 has it OFF, but ReadyLaneAutoAdvanceService never reads it, so tasks still hop from refinement ready into quotation backlog and strand there
source: JengoWork task 6260 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-9e2fda, 2026-10-22; live meeting V14X8E
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, jengowork, quotation, board-settings, ready-lane-auto-advance, phase-rows, score-first-triage, dispatch-label, handler-outcome-404]
relevance_to_jengo: whoever refines or implements 6260; anyone who assumes a Board.QuotationEnabled=false board "skips" quotation end to end; any score-first pass that gets an auto-<id>-<hex> correlation id
---

# 6260 - "quotation phase should be skippable" was half-built already

## What happened
- Ticket came from live meeting V14X8E (18:46): the owner opened a settings screen, found no way to turn quotation off ("so this one doesn't have"), and concluded the step "should skip". The ticket's scope has an if-exists branch; the exists branch is the true one.
- Transition "draft ready -> prioritize backlog", TODO-labelled prompt. Same dispatch-label trap as 5534 / 5903 / 5944: live status + transition text decide, so this was a score-first pass. No worktree, no PR, no code. Scored V13 / E8 / U13 / intent 85; the move to `prioritize ready` echoed `schedule backlog` (the lane pipeline hops on by itself).

## What exists (origin/develop 48ffd8af)
- `Board.QuotationEnabled` (default true), `PUT /api/boards/{id}/quotation` (human admin only), checkbox in BoardSettings.tsx ("Board settings" dialog, not the lane/phase settings), PR #440 / task 5539. Live `GET /api/boards/3/quotation` -> `{"enabled":false}`.
- Honoured when off: `QuotationTransitionGraph.SpecsFor` returns no policy rows, `VerifyGateService` drops the `has_quoted_cost` DoR row, `TransitionEventService` queues no handler on entry to a quotation lane (log line "quotation skipped (board setting)"), the Quote workflow action is hidden, `SkippedStagesOf` stops counting Quotation.

## The gap
- `ReadyLaneAutoAdvanceService` (PhaseId route, PhaseName route, lane-group fallback) hops a ready lane to the lowest backlog lane of the next phase by SortOrder that HAS a backlog lane. It has no reference to QuotationEnabled; `TryReadyAdvanceAsync` in TransitionEventService does not add one either (grep of QuotationEnabled over non-test code: BoardsController, WorkItemsController, Entities, Program, QuotationTransitionGraph, TransitionEventService:562 only for the handler skip, VerifyGateService, WorkflowActionService).
- Board 3 has Quotation as phase 14 (sort 40) WITH a backlog lane, so `refinement ready -> quotation backlog` still happens; the handler is suppressed, so the task sits. Live evidence: four board 3 tasks in `quotation backlog` with `quote_status: none`, no quoted_cost (5450, 5451, 5437, 5446). Not reproduced with a fresh move; the flag's flip time is unknown, so some may predate it.
- The mechanism that DOES skip phases is "a phase with no backlog lane is skipped" (5805 comment in the same file). The natural fix is to make the phase walk skip a quotation-type phase when the board has it off, in all three routes plus the straggler sweep.

## Reusable
1. A per-board switch that only removes fences and handlers is not the same as the pipeline routing around the phase; check the AUTO-ADVANCE target resolver, not just gates.
2. `auto-<task>-<hex>` correlation ids (the "Automatic fire retry" dispatch) 404 on `report_handler_outcome` exactly like `dispatch-...` ids; with no `dispatched` event in the activity trail there is no sh- id either. Fallback that worked: score PUT -> read echo -> comment -> `update_task_status prioritize ready` (echo already read the next lane).
3. Open PRs near this area: #564 (phase-keyed commercial gate), #548, #597, #550 - none touch ReadyLaneAutoAdvanceService.

## Links
- taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md
- taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533.md
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
