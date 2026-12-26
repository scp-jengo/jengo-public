---
title: Board 3 meeting-ingest files an umbrella ticket after its scoped siblings; scan board titles before reading transcript and code
source: JengoWork task 6017 (prioritize-lane score pass dispatched under the TODO template), 2026-10-20, meeting A8NAKO
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, board-3, prioritize-lane, duplicates, meeting-ingest, triage]
relevance_to_jengo: Four prioritize-lane dispatches in one morning (5991, 6019, 6022, 6017) were duplicates or umbrellas of tickets already triaged; finding that first saves 15-20 tool calls and avoids double-counting the schedule.
---

# Umbrella ticket after scoped siblings (task 6017)

## Core Claims
1. Meeting A8NAKO produced the scoped tickets "Redesign sprint screen" (5986), "sprint add-tasks picker restricted to plan backlog" (5987), "sprint end auto-returns non-acceptance tasks" (5988) and the HTML mock-up (5989). All four were scored and sat in `soon` before task 6017 was created at 09:10 ("Sprint screen redesign: active sprint first, then planned, then history collapsed"), a one-paragraph bundle of the first three.
2. The same morning showed the same shape three more times: 5991 (umbrella of the NHA v2 design), 6019 (duplicate of 6018), 6022 (near-duplicate of 5996). It is a property of the meeting-ingest connector, not a one-off.
3. The dispatch tell: transition `(created) -> prioritize backlog`, CorrelationId `created-<id>-<hash>`, `GET /api/items/<id>/handler-runs` returns `[]`, and no `report_handler_outcome` tool exists in the session. So there is no handler run to report to; the outcome goes into a comment.

## Method (what cost time, what to do instead)
- I read the A8NAKO transcript and the sprint code first (~20 calls) and only then listed the board. One call finds all siblings: `GET /api/v2/list/3/task?include_closed=true&page=0`, filter `name` by a regex of the ticket's topic word (here `sprint`), then read the hits' scores and comments.
- Do the board name scan right after fetching the task, before the transcript. If siblings exist, read their rationale comments: here all three had already reached the same code conclusions as my own read, so the independent verification added nothing.

## Handling a duplicate umbrella (agents cannot mark `obsolete`; that lane kind is human-only)
1. Score it as the umbrella so numbers exist if the human keeps it: Value = the headline sibling (not additive), Effort = siblings summed and snapped (8+3+3=14 -> 13), Urgency = the highest, Intent confidence low (60) because the weakest sibling's uncertainty carries over.
2. Post ONE comment first: `**What I need from you:**` line (<=120 chars, no task numbers), 2-3 lines with sibling title links, evidence collapsed in `<details>`. Then PUT `status=prioritize input` ON ITS OWN (so score fields cannot auto-advance it), then PUT the scores, then `assignees.add [1]` (the owner) so the server's `[HUMAN-INPUT]` notice has a person. Re-GET: status, scores, assignee, comment text.
3. Post the comment via a file written with the Write tool and a small Python script (`json.dumps(..., ensure_ascii=False)`), not inline curl: the sibling titles contain em-dashes and quotes.

## Code facts worth keeping (so the sibling refinements do not redo them)
- The Sprints screen `SprintsView.tsx` lists every sprint flat, number ascending (server order, task 5464: active NOT floated), and opens on `list[0]` = the oldest sprint. `BoardSprintsView.tsx` (the Sprints tab inside the board) already renders Active, Future, Refined and a collapsed `<details>` for closed sprints.
- Assign rule is already shipped: task 5847 (PR #536), `SprintsController.SprintAssignRefusal` plus the picker via `planningBacklogLaneIds`.
- Sprint end: `SprintLifecycleService.EndAsync` keeps lanes in `ForwardExecutionKinds` (in progress, review, feedback, testing, deployment) in place by design (task 5439, PR #379; narrowed by 5901). the owner's 20 Oct quote reverses this; he has not confirmed that.

## Gotcha
- Reading an API JSON dump with Python's default open() on Windows uses cp1252 and turns a UTF-8 em-dash into three odd characters, giving a false "em-dash missing" in a read-back check. Open with `encoding='utf-8'` before concluding a comment was mangled.

## Connections
- Memory: `taskmanager-5991-nha-six-column-lanes-triplet-overlaps-5953-prioritize-input-merge-question`, `feedback-meeting-sourced-ticket-read-transcript-before-scoring-and-correlation-id-is-not-a-handler-run`, `taskmanager-5901-sprint-end-isexecutionlane-negative-test-strands-parked-tasks-triaged-ic74-held`.

## Actionable Takeaways
- In a board-3 prioritize-lane pass: fetch task, scan the board titles for the topic word, then read transcript and code only if no sibling covers it.
- Suggest to the lane-handler description owner: add a "scan the board for sibling titles first" step (the lane text lives in TaskManager, not in jengo-agi prompts, so not changed here).
