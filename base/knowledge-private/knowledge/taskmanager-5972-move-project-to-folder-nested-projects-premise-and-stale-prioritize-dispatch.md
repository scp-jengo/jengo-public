---
title: Move project to folder (5972) - a prioritize-lane dispatch that arrived after the task had already walked to plan backlog, and a spec premise that is wrong (nested projects are a new concept)
source: JengoWork task 5972 (draft -> prioritize backlog dispatch, 2026-10-19), TaskManager origin/develop 73fd6199, live data on tasks.a client project.com
type: discovery
date_integrated: 2026-10-19
tags: [jengowork, taskmanager, triage, prioritize-backlog, stale-dispatch, activity-log, projects, sidebar, nested-projects]
relevance_to_jengo: tells a prioritize-lane session how to detect a stale dispatch in two GETs before it writes anything, and records the real data model so the refinement/implementation of "move project to folder" starts from the right premise
---

# 5972: stale prioritize dispatch + nested-projects premise

## 1. The dispatch was stale (what to check first)
The prompt was the generic TODO template, the transition context said `draft -> prioritize backlog`, and the Description at the top was the score-first triage contract (set V/E/U/IC, one rationale comment, move to prioritized). By the time the session read the task it was in `quotation approval`, one minute later in `plan backlog`.

`GET /api/items/{id}/activity` (same API key, returns JSON; the `/api/v2/task` shape has no history) showed why: a "ChatGPT connector" API key (rendered as the owner) created the task at 20:48:20, moved it to prioritize backlog at 20:49:02 and set value 21, effort 8 and intent confidence 90 in the same instant, then walked it through refinement (comment + implementation confidence 80), quotation (quote v1, 160), plan (implementation-plan comment) and plan ready within about 90 seconds. `GET /api/items/{id}/handler-runs` showed the one handler run (refinement, run 26) as `superseded: task moved to 'quotation backlog' ... without a handler outcome`.

**How to apply:** in any lane-dispatch session, before a single write, GET the task, `/api/items/{id}/activity` and `/handler-runs`. If the task has left the dispatched lane: no status move, no score write (moving back to `prioritized` would undo later lane decisions; a lower intent confidence can place an automatic advance hold on a task that is mid-flow, see [[taskmanager-5953-nha-v2-gap-map-human-view-three-columns-today-spec-needs-five-new-groups-triaged-v21-e21-u8]]). Post one comment with the independent sanity check and the open question, and say what was left untouched. Re-GET right before the POST: the other session may still be moving the task.

The `CorrelationId: auto-5972-<hex>` in the prompt is the transition-event id minted when a task enters an automated lane (`TransitionEventService.RecordCoreAsync`, `auto-{item.Id}-{Guid[..8]}`). `POST /api/items/{id}/handler-outcome` only accepts the id of a stored `StateHandlerRun` and answers 409 `superseded` when the task has left that run's lane, so there was nothing to report against. Same root cause as [[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]] (task 5958 still in refinement backlog).

## 2. The spec's data model is wrong
Description claims "no new data model needed" and then asks for `parent_project_id` + `parent_folder_id` on `projects`. Reality on develop:
- `Project` (ProjectEntities.cs, tasks 4821-4823) is "the root of the sidebar tree": it holds its own folders and boards. Fields are only Name, IsArchived, IsDefault, SortOrder, CreatedByUserId, CreatedUtc. A project never grants or removes board access; ProjectMember only decides sidebar visibility.
- `Folder.ProjectId` is a plain int and a subfolder always carries its parent's ProjectId; routes answer 404 for a folder that belongs to another project than the URL says.
- Live: project 2 "Jengo Work" is an empty root project (no folders). "Company Software > Infrastructure" is folder 11 (parent folder 2) inside project 1 "a client project" (default project). So the acceptance criterion nests one root project inside another project's folder.

Consequences: schema change, sidebar tree rendering (projects are roots today), cycle guard across projects, visibility rule for a nested project (own members, parent's members, or both - the open question put to the owner, default proposed: its own members only), audit log entries, an MCP tool plus `docs/mcp-parity.md` row 44 and `docs/projects-api.md`, tests. Estimate E13 rather than the E8 the creator set; intent confidence about 70 until the visibility question is answered.

Reusable pieces: sidebar board action menu with "Move to folder" and folder picker (PR #109), `POST /api/projects/{id}/folders/{folderId}/move` with its never-into-own-subtree guard, `PUT /api/projects/{id}/boards/{boardId}`, `ProjectAuditLog`, MCP project tools (`move_project_folder`, `move_board_in_project`).

A cheaper route to the stated goal ("show Jengo Work under Company Software > Infrastructure") is worth raising before building: boards are already movable between projects and folders; only a root project is not.

## Connections
[[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]], [[taskmanager-5953-nha-v2-gap-map-human-view-three-columns-today-spec-needs-five-new-groups-triaged-v21-e21-u8]] (same dispatch-label trap: TODO template, prioritize lane).
