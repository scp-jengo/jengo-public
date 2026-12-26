---
title: TaskManager 5904 - merged bidirectional "Related tasks" section triaged V8 / E8 / U5 (intent 76, held); the blocks inverse already exists in the API, only "related" needs new storage
source: JengoWork task 5904 (board 3, TaskManager), score-first triage session agent-f2cc04, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, triage, task-relations, subtasks-panel, work-item-dependency, advance-hold, intent-confidence]
relevance_to_jengo: whoever implements 5904 (Related tasks card) or touches SubtasksPanel / HierarchyController / WorkItemDependency; any TODO-labelled dispatch at prioritization backlog
---

# 5904 - one "Related tasks" section with inverse relations and a type picker

## What the code already does (origin/develop 4bd707b, read 2026-10-19)
- Parent/children: `WorkItem.ParentId`, `WorkItemHierarchyService.SetParentAsync`, `PUT /api/items/{id}/parent`. Children are derived from ParentId, so the "inverse" of parent already exists.
- Blockers: table `WorkItemDependency (TaskId, DependsOnTaskId)` (EpicEntities.cs), `GET/POST/DELETE /api/items/{id}/dependencies`. `DependenciesDto(DependsOn, Blocks)` ALREADY returns the inverse (`Blocks`), derived at read time. The frontend type `Dependencies` has `blocks`, but `BlockersSection` only renders `dependsOn`. So "Blocks" is a UI-only gap.
- UI today: `SubtasksPanel.tsx` renders the "Sub-tasks" section (breadcrumbs, epic + lane facts, progress bar, tree, parent control) and ends with `<BlockersSection/>` as a second, separate card. Mounted once, in `TaskDetailPanel.tsx`.
- There is NO "related" relation anywhere (grep WorkItemRelation / RelatedTask / "related" in Api, mcp-server, frontend = nothing). It needs a new symmetric table (store one canonical row, show on both tasks) and its own validations; do NOT add a Type column to WorkItemDependency: WaitingLane, PlanBlock, HumanViewController and the v2 `blocked_by` path all read it as "must finish first".

## Scores given
Value 8, Effort 8, Urgency 5, intent_confidence 76 (below the 80 threshold, so the confidence monitor parked it: `advance_hold_stage=prioritize`; `PUT status=prioritized` -> HTTP 403 with an `err` body, as designed). Effort reference: the blockers task 5621 (PR #485) was ~1,000 lines / 20 files. MCP / v2-API support for related links excluded (would push effort to 13).

## Open defaults put to the human (the intent doubts)
Epic/lane/progress/breadcrumbs stay as a "where this task sits" header; Blocks is read-only; picker offers parent / blocked_by / related only; related links follow the blocker permission rules (full board access, same workspace, no self/duplicate).

## Traps for the implementer
- Task 5903 (subtasks section shows endless "loading" blocks) edits the same panel: land it first.
- Draft PR #481 ([5621], 2026-10-17) is a stale duplicate: the work shipped via PR #485. Do not build on it.
- `SubtasksPanel.test.tsx` (~400 lines, mocks `api.dependencies`) must be updated with the merge.

## Reusable
A TODO-labelled dispatch whose live status is `prioritization backlog` is a score-first pass (see the 5811 note). Write the scores, read the hold, then post ONE comment; an honest score under 80 is parked by the server and the following status PUT 403 is the correct outcome, not an error to work around.

## Links
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454.md
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
