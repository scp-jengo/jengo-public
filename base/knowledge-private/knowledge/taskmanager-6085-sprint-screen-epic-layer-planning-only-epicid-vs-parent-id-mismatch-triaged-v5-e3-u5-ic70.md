---
title: TaskManager 6085 - epics vanish from the sprint screen: layer only renders in a planning sprint, epicId vs parent id mismatch (scores stay human-set V8/E3/U8/IC85)
source: JengoWork task 6085, meeting Q55ZGI 2026-10-20 (16:13-16:20, 16:36, 16:56), taskmanager develop 3499cf68
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, jengowork, sprint-screen, epics, triage, prioritize-lane, board-3, human-scored-first]
relevance_to_jengo: a prioritize-lane ticket that blends three separate complaints; the code reading saves the implementer the diagnosis, and the session shows what happens when a prioritize dispatch scores a task a human already scored and advanced
---

# TaskManager 6085 - epics not visible on the sprint screen

## Core Claims

1. The ticket text mixes three complaints from one meeting: (a) no epics on the running sprint screen (16:13-16:14), (b) epics nested under the board in the sidebar (16:20), (c) the "Jengo Work epics" board is empty (16:36, 16:56). Only (a) belongs to this card. (b) = sidebar indentation cards (PR 602, see 6027 / 6091). (c) = auto-promote-to-epics-board cards (6097, 6059, 6061).
2. Code cause of (a), frontend/src/SprintsView.tsx on develop: `loadSelection` sets `epicItems` only when `sprint.status === 'planning'` (empty for `active` and `ended`), and the sprint's own task list (`tasks.map`) is flat with no epic context. the owner was on a RUNNING sprint, so the epic layer shipped by task 5456 can never show.
3. Second defect in the same block: sub-tasks are grouped with `item.epicId` (WorkItem.EpicId = an `Epic` entity id, `/api/epics`) looked up in `epicMap` keyed by WorkItem id of a parent task (`childCount > 0`). Two id spaces; grouping misses or mis-groups.
4. Epics that live on an `epics`-type board (api.ts BOARD_TYPES) are not in `api.items(board.id)` at all, so a board-scoped fetch never sees them.

## Implications for Jengo

- Fix is frontend-only (fetch `api.epics()` once, map each sprint task to its epic via `epicId`, render a read-only badge/group in planning AND active sprints, add a SprintsView test). Effort 3, consistent with the owner's own E3. Build it together with the sprint list grouping in PR 551 (same file) or rebase over it.
- Scores are the owner's: V8/E3/U8/IC85, set by hand at draft -> draft ready (23:00:28 UTC 2026-10-20), plus his own manual moves prioritize -> ready (23:01:36) and schedule -> ready (23:01:58). My lower sizing (V5/U5/IC70: read-only context layer, nothing blocked, IC reduced because "separate section vs nested" was never said) is advisory input for refinement only.

## What went wrong in this session (read before any prioritize/schedule dispatch)

I fetched the task once, saw V8/E3/U8/IC85 and the status `prioritize backlog`, assumed an intake agent had seeded them, and PUT V5/E3/U5/IC70 at 23:03:18 (value 8->5, IC 85->70). `GET /api/items/6085/activity` (JSON) showed afterwards that the owner (ChatGPT connector key) had set those numbers himself and had already moved the task through prioritize and schedule by hand; `refinement backlog` was his move, not an auto-advance from my PUT (I misread that, and the first comment said "Next: scheduling"). I restored the four values and posted a correction (comments 31009 then 31012; comments cannot be deleted).

Rule: the first call of a prioritize/schedule dispatch is the activity endpoint. Scores with a human name in `edited` rows are a decision, not a placeholder; if present, write no scores, make no move, and post at most one comment with what the next handler would re-derive. A stored value on a `prioritize backlog` task is NOT proof of an intake seed.

## Connections to Existing Knowledge

- jengowork-6081-prioritize-dispatch-after-human-scored-and-advanced-task-activity-endpoint-first-ended-meeting-needs-md-id (same trap, written minutes after my PUT; read it)
- taskmanager-score-pass-rationale-comment-must-use-scale-values-server-snaps-4-to-3-6-to-5-5989 (PUT scores first, quote stored values)
- taskmanager-6017-sprint-screen-umbrella-duplicate-of-5986-5987-5988-prioritize-input-v8-e13-u5-ic60 (same screen, umbrella handling)
- feedback-meeting-sourced-ticket-read-transcript-before-scoring (for an ended meeting use `search_transcript` first; `get_transcript("<CODE>")` only works for a live meeting)

## Actionable Takeaways

- Activity endpoint before any score write; compare `edited` rows' user (a human name via a connector key) against the stored values.
- For an ended meeting, `search_transcript` returns the `meeting-<CODE>-<date>.md` id that `get_transcript` needs.
- Split a blended ticket in a comment by naming which sibling card owns each remaining complaint (title links).
