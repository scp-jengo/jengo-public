# Prioritize dispatch on a human-moved task: read the activity feed before the score PUT (task 6087)

**Date:** 2026-10-20. **Board:** JengoWork board 3 (TaskManager). **Task:** 6087 "Show assignee faces in sprint/list view (parity with board view)", meeting-sourced (Q55ZGI), dispatched under the TODO template with transition `draft ready -> prioritize backlog`.

## What happened

- The ticket was created at 14:40 and moved `draft -> draft ready` at 23:00:29 by the "ChatGPT connector" API key (acting as the owner), which also pre-set Value 3 / Effort 3 / Intent confidence 80.
- This session was dispatched at 23:00:29 and spent ~2.5 minutes on the board scan, the sibling tickets and the Q55ZGI transcript.
- In that window the same key moved the task `prioritize backlog -> prioritize ready` (23:01:37) and `schedule backlog -> schedule ready` (23:01:59). It landed in `refinement backlog`. The first GET of this session (still `prioritize backlog`) was already stale by the time the scores were written.
- Consequences: the schedule-lane handler run (id 200) was marked `superseded` ("moved by the owner without a handler outcome"); the refinement run (id 223) failed dispatch with HTTP 503 `already_running` (attempt 1 of 3) because the executor counts the still-running prioritize session as "an agent already running this task".
- The score PUT (`value/effort/urgency/intent_confidence`) was a plain edit: 200, no gate, no status change (activity: `Intent confidence: 80 -> 72`).

## Rules

1. On a prioritize-lane dispatch re-GET the task status (or `GET /api/items/{id}/activity`) immediately before the score PUT and again before any status PUT. If a human already moved it, the lane is done: write only the score/rationale, do NOT move the task (a move would override a human decision).
2. A rationale comment still belongs on the task when an agent overwrites a human-seeded score (here 80 -> 72): "implementation/intent_confidence: <old>% -> <new>%" plus why.
3. A failed handler run for the NEXT lane with `already_running` is a side effect of the open session, not a defect in the task. It retries (attempt 1/3); finishing the session promptly is the fix. Do not try to move the task to unblock it.
4. Meeting-sourced ticket recipe still holds: `list_meetings` shows ended meetings as `meeting-<CODE>-<date>.md`; `get_transcript(<CODE>)` only works for a LIVE meeting, so pass the full ended id.

## Sizing facts for the ticket itself (reuse in refinement)

- Sprint screen task rows: `frontend/src/SprintsView.tsx` ~line 583 prints `task.assigneeName` as truncated text (first assignee only). `SprintTask` (api.ts) has only `assigneeName`; backend `SprintsController.FirstAssigneeName` builds it.
- The board card uses `Avatar` + `PersonLink` + `+N` (BoardView.tsx ~1993); the phases card shows `assignees.slice(0, 2)` at size 14 (BoardPhasesView.tsx ~154). `Avatar` only needs a name, so the minimal version is frontend-only.
- There is no "list view" tab (`BoardViewMode` = board, gantt, calendar, phases, sprints). Add-task picker rows (SprintsView.tsx ~653-690) and `BoardSprintsView` refined list rows show no assignee at all.
- Sibling with the same theme and the "91% of tasks have no assignee" finding: the Needs-human-attention parity ticket (6030).

Scores given: V3 / E3 / U1 (Someday, the owner: "we can do it, let's say, someday") / intent confidence 72.

Related: [[taskmanager-score-pass-values-snap-to-fibonacci-scale-write-comment-after-put-5989]], [[feedback-meeting-sourced-ticket-read-transcript-before-scoring-and-correlation-id-is-not-a-handler-run]].
