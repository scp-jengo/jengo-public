---
title: TaskManager 5561 - board lanes drift from the workflow order because the view renders stored SortOrder and new lanes are appended at the end; and an honest intent score under 80 parks a freshly scored task in schedule backlog
source: JengoWork task 5561 (board 3, TaskManager), TODO-labelled dispatch at `prioritization backlog`, session agent-40211a, 2026-10-14
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, jengowork, prioritization-lane, triage, swimlane-order, sortorder, advance-hold, confidence-hold, schedule-backlog, 5533]
relevance_to_jengo: whoever refines or builds 5561 gets the verified cause and the default decision; whoever scores a task in the prioritization lane should expect the hold when intent < 80
---

# 5561 - "order of the swimlanes in the board view does not correspond to the order in the workflow"

## Triage outcome
Task arrived with a title only (no description, no comments), created and moved to `prioritization backlog` by the owner 13:35 UTC. Scored V5 / E3 / U3 / IC65 in one PUT together with `status=prioritized`. No worktree, PR or AGENT_PROGRESS entry: lane triage, nothing to commit. Same dispatch-label trap as 5395, 5466, 5534: the live status beat the "TODO" label, so the lane instruction (score or stand down) applied, not the implement flow.

## Verified cause (origin/develop 322bbcf, live board 3 read 2026-10-14)
1. `BoardView.tsx` loads `api.swimlanes(board.id)` and renders in that order. `GET /api/boards/{id}/swimlanes` is `OrderBy(SortOrder)`. There is no workflow-aware sort in the Board view (only `BoardPhasesView` ranks lanes, and only inside a phase).
2. `POST /api/boards/{id}/swimlanes` sets `SortOrder = max + 1`, i.e. every added lane lands at the END. The one special case is the deployment lane, which is inserted before the first testing lane (BoardsController ~656-662). Lanes hand-added on board 3 (draft ready, schedule backlog/approval, the "... ready" lanes, needs input, planning backlog) therefore sit wherever they were appended.
3. `DefaultBoardFactory` v2.2 order is `planned, blocked, todo, busy, feedback, review, deployment, testing, acceptance, done`. Live board 3 reads `planned, todo, blocked, feedback, busy, review, deployment, execute ready, testing`. Template rows are never mutated on an existing board ("template is the source of truth" rule), so the live board never re-sorts.
4. No open or merged PR addresses it (searched "lane order", "swimlane", "reorder lanes", "5561").

## Default for refinement (stated in the task comment, non-blocking)
Template order is "the workflow". Reorder board 3 once through `POST /api/boards/3/swimlanes/reorder` (a live data change, a human or agent can do it), and make new lanes land at a workflow-aware position instead of max+1, with a test. Open question for the owner: only board 3 or every board; which source counts as the workflow (template, transition graph, Phases view).

## Side finding: the confidence hold fires on a prioritize-lane score write
The scoring PUT (`value 5, effort 3, urgency 3, intent_confidence 65, status prioritized`) returned 200 with status `schedule backlog` (the 5533 hop, synchronous) AND `advance_hold_stage = prioritize`, reason `intent_confidence 65 < threshold 80`. A `[CONFIDENCE] ... parked for human approval in 'schedule backlog'` system comment appears under user Jengo. Activity trail: moved -> prioritized, edited scores, "advance hold set". So an honest intent score under 80 puts a human approval in front of the scheduling decision, which is the mechanism working as designed (see 5531). 5466 scored IC75 on the same board earlier the same day without a hold recorded; that predates the hop configuration, so do not read it as a rule.
My comment said "Moving to prioritized"; the task ended parked in `schedule backlog`. When the score is under 80, say "scored, parked for approval" in the comment instead.

## Reusable
1. A "wrong order" bug on a configurable list is usually stored-order drift, not a sort bug: read the write path that assigns the order (append vs insert) before the read path.
2. Re-read `GET /api/items/{id}/activity` before the first write in a lane-triage dispatch; here it was unchanged (3 rows), so it was safe.
3. Template changes never reach existing boards, so compare live lanes against `DefaultBoardFactory` when a board "looks wrong".

## Links
- taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md
