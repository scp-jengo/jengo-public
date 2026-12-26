---
title: TaskManager 5975 - "cannot move project to folder or board into project via sidebar" is two asks: the board half is a menu-only gap (server + api client already move a board to another project), the project half is sibling 5972; triaged V5/E3/U3/IC75 and an IC below 80 did NOT park a hold this time
source: JengoWork task 5975 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-3134c5, 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, prioritization-lane, score-first-triage, sidebar, projects, board-placement, duplicate-sibling, confidence-hold, meeting-derived-task]
relevance_to_jengo: whoever refines or implements 5975 (board "Move to project" menu) or 5972 (nested projects); any score-first pass on board 3
---

# 5975 - sidebar cannot move a project into a folder or a board into a project

## What happened
- Live meeting A8NAKO (the owner, 2026-10-20) produced two tickets for the same report: 5972 ("Move project to folder via sidebar context menu", already at `plan backlog` with a plan, V21/E8/U21/IC90) and 5975 (both halves, still `prioritize backlog`). TODO-labelled dispatch; the Transition Context was the real instruction (score-first, no worktree, no PR).
- While I was working the owner added a comment: he moved the "Jengo Work" board into the "Jengo Work" project through MCP. So the headline example is done; only the sidebar UI gap remains. I lowered my own first scores (V8/U5) to V5/U3 after reading it - read the comments AGAIN right before the status move, a human update can land mid-session.
- Scored V5 / E3 / U3 / IC75. The status PUT `prioritize ready` echoed 200 with status already `schedule backlog` (lane pipeline hops on); a re-GET after 5 s and again at the end showed `advance_hold_stage` null and no `[CONFIDENCE]` comment.

## Code facts (origin/develop 73fd6199, 2026-10-19)
- Server: `BoardsController.Update` (PUT /api/boards/{id}) takes `ProjectId`; `target = ProjectOfFolderAsync(folderId) ?? req.ProjectId ?? current`, checks `CanPlaceIntoAsync`, then `ProjectPlacement.PlaceBoardAsync` (home placement only; a linked placement just moves its folder). Frontend `api.updateBoard(id, name, description, folderId, isActive, agiMonitored, projectId)` already has the `projectId` argument.
- The gap is purely `frontend/src/AppSidebar.tsx`: the board "..." menu (inside `BoardTree.renderBoard`) only has "Move to folder" (`moveBoardToFolder`, which calls `updateBoard` without `projectId`), and the folder list it shows is `pFolders`, i.e. only the board's OWN project. `ProjectsTree.renderProject` passes `folders={pFolders}` into `BoardTree`, so the tree has no list of other projects/folders - that prop has to be added.
- Drag-and-drop is same-level reordering only on purpose (comment above `onTreeDragEnd`, PR 281); cross-project DnD is a separate, larger change.
- Projects are roots (`Project` entity has no parent columns). "Move a project into a folder" = new schema + tree rendering + cycle guard; that is 5972, whose own triage comment already says effort ~13 and asks who sees a nested project.

## Reusable
1. A meeting report with "A cannot do X and B cannot do Y" is often split into several tickets by the meeting tooling; before scoring, list board 3 and read the name-matching siblings (`GET /list/3/task`, filter on distinctive nouns) - the sibling here was further along than the ticket being triaged.
2. Score only the part that is not already owned, say so in the comment, and drop a one-line cross-reference on the sibling so its implementer does not fold in the other half. Link by title, not number.
3. IC 75 did not park a hold on `prioritize backlog -> prioritize ready` here, unlike 5811 (IC 70, 403) and 5799 (IC 66, comment + human-input lane). Do not predict either outcome: write scores, read the echo, re-GET, and word the comment after.

## Links
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md
- taskmanager-5903-subtasks-loading-blocks-triaged-v5-e3-u5-ic85-panel-has-no-loop-score-write-auto-advances-past-prioritized.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
