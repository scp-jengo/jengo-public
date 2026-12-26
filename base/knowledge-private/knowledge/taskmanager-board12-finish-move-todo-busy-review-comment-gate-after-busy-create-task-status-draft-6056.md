---
title: JengoWork board 12 (Password Manager) - finishing a TODO task is todo -> busy -> review, with a comment AFTER the busy move
source: task 6056 session, 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [jengowork, taskmanager, board-12, workflow, status-gate, passwordmanager]
relevance_to_jengo: every TODO dispatch on a pipeline-style board ends with a status move; the generic prompt says "PUT status=review" and that fails here in a non-obvious way
---

# Board 12 finish move

Board 12 uses the pipeline lanes (draft ... planned, todo, blocked, feedback, busy, review, deploy backlog, execute ready, testing, ...), but unlike board 3 it HAS `review`. Lane `allowedTransitions` (from `GET /api/boards/12/swimlanes`):
- `todo` -> `blocked`, `busy` (and lane 181); NOT `review`
- `busy` -> `blocked`, `todo`, `feedback`, `review`
- `review` -> `todo`, `busy`, `feedback`, `testing`

What happened (task 6056):
1. `PUT status=review` from `todo` -> 403 `transition from 'todo' to 'review' is not in the allowed transitions`. `get_available_actions` shows only phase actions (execute = current) and no way forward - same blind spot as board 3 (see taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready...).
2. `PUT status=busy` -> 200.
3. `PUT {"status":"review","implementation_confidence":N}` -> 422 gate `comment`: "you need to add a comment explaining your move from 'busy' to 'review'". The completion comment posted BEFORE the busy move does not count; the comment has to come after entering `busy`.
4. Post a short comment, repeat the same PUT once -> 200, status `review`, score echoed.

So: post the real completion comment, then `busy`, then a one-line gate comment, then `review` + score in one PUT.

## Creating a follow-up task on board 12
`POST /api/v2/list/12/task`: without a status -> 400 scores gate (value/effort/urgency/intent_confidence required "past backlog"); `status: "backlog"` -> 400 "status 'backlog' does not exist on this list"; `status: "draft"` -> 200 (tasks 6247, 6248). Use ASCII only in name/description (server mojibake bug).

## Reuse
Before the final status PUT on any pipeline board, read the current lane's `allowedTransitions` and plan the hops; keep one gate comment per explanation-lane entry.
