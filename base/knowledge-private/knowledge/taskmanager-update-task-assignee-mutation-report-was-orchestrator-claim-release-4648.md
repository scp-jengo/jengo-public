---
title: "update_task silently changes assignees" was the orchestrator's session claim/release, not the tool (task 4648)
source: JengoWork task 4648 (TaskManager board 3), refinement 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [taskmanager, jengowork, mcp, update_task, assignees, activity-log, jengo-agi, self-assignment, concurrent-writer]
relevance_to_jengo: a "tool X changed field Y although Y was not in the payload" report has a cheap, decisive first check (the per-task activity log) and a known concurrent writer (jengo-agi)
---

# "update_task silently changes assignees" was the orchestrator, not the tool

Related mechanism note: `clickup-self-assignment-dispatch-lock-869efnhaz.md` (why jengo-agi assigns itself at all). This note is the diagnosis side.

## The report

During a manual backlog-refinement pass on 2026-09-30 (48 tasks, 4 parallel agents through the jengowork MCP), agents saw the assignee "Jengo" vanish from task 4646 and appear on task 4620 right after an `update_task` call that carried no assignee fields. The ticket (4648) hypothesised "update_task rewrites the assignee list" or "score-triggered server automation".

## What the evidence said

`GET /api/items/{id}/activity` (MCP: `get_task_activity`) writes one row per mutation with actor and millisecond timestamp. For 4646 / 4620 / 4645:

| task | orchestrator claim ("assigned" by Jengo) | orchestrator session (edited/moved/commented by Jengo) | orchestrator release ("unassigned" by Jengo) | manual MCP edit ("the owner") |
|---|---|---|---|---|
| 4646 | 13:21:28 | 13:22:30 | 13:22:48 | 13:24:10 (assignee already gone) |
| 4645 | 13:22:48 | 13:23:31 | 13:23:45 | 13:23:48 |
| 4620 | 13:24:37 | 13:25:16 | (no-op, MCP agent had reverted at 13:24:52) | 13:24:42 (claim was 5 s old) |

- No assigned/unassigned row is ever written by the manual edit itself. The "silent drop" (4646, 4645) had already happened 3 s to 82 s before the manual edit; the "auto-assign" (4620) had happened 5 s before it. The agents read the state after their own call and attributed it to that call.
- Code: `jengo-agi` `OrchestrationService` `OnWorkPickedUp` -> `JengoWorkMonitor.AddSelfAssigneeAsync`, `OnWorkFinished` -> `RemoveSelfAssigneeAsync` (a plain `PUT /api/v2/task/{id}` with `assignees:{add|rem:[selfId]}`).
- Server: `ClickUpV2Controller.UpdateTask` touches assignees only when the payload has an `assignees` object; the MCP `update_task` only sends one when `add_assignees`/`remove_assignees` are given. There is no score-triggered auto-advance in the API either: a PUT with value/effort/risk, then a separate intent_confidence PUT, left task 4648 in `backlog`.
- The "automation moved 4645/4646 to refined" was the orchestrator's own BACKLOG sessions: three PUTs ~180 ms apart (scores, intent_confidence, status), then a comment. Possibly also the explanation for the earlier "description+value+effort auto-advances backlog to refined" observations (tasks 392/3035/3054) - unverified.

## Rules of thumb

1. For any "API/tool X changed field Y with no Y in the payload" report, read the activity log first and line up actors and timestamps against the reporter's own call time. It settles attribution in one GET; do not start by reading the handler.
2. On the JengoWork/TaskManager instance the actor "Jengo" on assigned / unassigned / moved / edited rows is usually jengo-agi, a concurrent writer, not the caller. A manual pass over `backlog` races the orchestrator's own BACKLOG dispatch: both refine the same tasks and overwrite each other's scores (4620: MCP intent 90 overwritten to 78; 4645/4646: orchestrator 68/72 overwritten to 90, value 21 -> 8).
3. To keep the orchestrator off tasks during a manual pass: it skips any task with a non-self assignee (`OrchestrationService.HasHumanAssignee`).
4. Reading the stored state right after your own call is not evidence your call caused a difference from the state you read *before* it: another writer can act in between.

## Latent edge left open

The claim is a no-op when Jengo is already assigned, but the release always removes Jengo. A task a human deliberately assigned to Jengo loses that assignment after any session. Not what 4648 observed (activity log shows the claim created those assignments), but real by code. Decision proposal posted on 4648 (A keep, B release only if the claim added it, C dedicated marker); default A, refined with tests + tool-description docs only.

## Connections

- `clickup-self-assignment-dispatch-lock-869efnhaz.md` - the claim/release mechanism and stale-lock recovery.
- `taskmanager-per-task-activity-log-reuse-for-history-tabs-477.md` - the activity log this diagnosis relied on.
- `taskmanager-4361-canonical-service-claim-grep-all-mutation-sites.md` - sibling lesson: grep every mutation site (here: also the *other process* that calls the API).
