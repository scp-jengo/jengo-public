---
title: Empty-spec kanban live-verify scratch task - the dispatch is the evidence; board 92 has no `needs input` lane, route todo -> busy -> comment -> feedback
source: JengoWork task 5529 (board 92 "5406 live-verify scratch (kanban)"), TODO dispatch 2026-10-16
type: pattern
date_integrated: 2026-10-16
tags: [jengowork, taskmanager, kanban, scratch-board, lane-rules, comment-gate, feedback, empty-spec]
relevance_to_jengo: a TODO dispatch can land on a task that has no work in it at all; knowing the board's real lane set avoids three failed status PUTs and a wrong "implemented" claim
---

# Empty-spec kanban live-verify scratch task

## What it was
Task 5529 "kanban gate check" sat alone on board 92 "5406 live-verify scratch (kanban)" (`boardType: code`,
`boardMode: kanban`). Description empty, no `check_url`/`check_assertion`, no dependencies, no comments, no
repo mapping. The `planned -> todo` move was fired by "Automatic fire retry (task 5524)". Task 5406 (board
mode Sprint vs Kanban) and 5524 (automatic retry of failed transition fires) are both already merged, so
this task is a live-verify artefact for them, not work.

## Core claims
1. The dispatch itself is the evidence: a kanban board moved `planned -> todo` with no sprint attached
   (5406's `sprint_required` gate skipped) and the transition webhook fired and was retried (5524).
   `GET /api/boards/92` shows `boardMode: kanban`; `GET /api/v2/list/92/task` shows the one task.
2. There is nothing to implement. No worktree, branch or PR; inventing one would be fabricated work.
   Leave `implementation_confidence` unset - there is no implementation to score.
3. Board 92 has NO `needs input` status. Its set: draft, prioritization backlog/input, prioritized,
   someday, soon, next, refined, quotation backlog/approval, planned, blocked, todo, busy, feedback,
   review, deployment, testing, acceptance, done, accept obsolete, obsolete, archive. A `PUT needs input`
   returns 400 `status 'needs input' does not exist on this list`.
4. `feedback` is the human-attention lane there, but `todo -> feedback` is 403 ("not in the allowed
   transitions configured for this lane"). Working path: `PUT busy` (200) -> POST a comment -> `PUT feedback`.
5. The comment gate counts only a comment written AFTER the move into the explanation lane's source status
   by the same actor: a comment posted before the `busy` hop does not satisfy `busy -> feedback` (422
   `{"gate":"comment"}`). Lead the second comment with the same `**What I need from you:** ...` line.

## Implications for Jengo
- Before the first status PUT on an unfamiliar board, `GET /api/v2/list/{id}` and read the real status set;
  do not assume `needs input` exists.
- An empty task is a human-input case, not a "silently exit" case: post the one-line ask, hop via `busy`,
  land in `feedback`, and emit `HUMAN_ONLY:` on stdout so the cooldown stops a re-queue.
- JengoWork returns 429 with a non-JSON body under burst; a `python -c json.load` precheck chained with `&&`
  correctly stops the POST, but a `;`-separated PUT right after it still runs and also 429s. Back off and
  re-read the comment count before re-posting.

## Connections
- `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md` (same lane path, review variant)
- `comment-gate-lane-to-lane-persisted-anchor-gap-750-pr147.md` (comment gate semantics)
- Merged work this task verifies: TaskManager PR #334 (5406 board mode), PR #455 (5524 fire auto-retry)

## Actionable takeaways
- Scratch/live-verify boards (`... live-verify scratch ...`) carry no spec; verify the platform behaviour
  they exist for (board mode, gate result), report it in the comment, and route to `feedback` for a human close.
- Agents cannot set `done`/`closed`, so a scratch task stays open until a human closes it.
