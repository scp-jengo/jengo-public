---
title: JengoWork - a rejected status PUT still stores the score field it carried (board 44 lane path, task 4738)
source: JengoWork task 4738 (IAM board 44), TODO session 2026-10-02
type: pattern
date_integrated: 2026-10-02
tags: [jengowork, taskmanager, status-gate, allowed-transitions, implementation-confidence, board-44]
relevance_to_jengo: the finish-line PUT (review + implementation_confidence) is where sessions lose time; this says what a rejection does and does not leave behind
---

# A rejected `todo -> review` PUT is not a no-op

Task 4738 arrived at `todo` and the orchestrator had NOT moved it to `busy` at pickup (status still `todo` when the session ended its work).

1. `PUT {"implementation_confidence":86,"status":"review"}` returned HTTP 200 with body `{"err":"transition from 'todo' to 'review' is not in the allowed transitions configured for this lane"}` - no task fields in the body.
2. The next PUT (`{"status":"busy"}`) echoed `implementation_confidence: 86`. So the rejected call stored the score even though its status change was refused. Do not read an `err` body as "nothing landed", and do not assume a missing echo means unset - re-GET if it matters.
3. `PUT {"status":"review", ...}` straight after the busy move returned `{"gate":"comment","missing":["comment"]}`. The "Started: PR ..." comment posted while still in `todo` did not count; the comment must come AFTER the move into `busy`.
4. POST the completion comment, then `PUT {"implementation_confidence":86,"status":"review"}` - landed (status `review`, score echoed, comment present on a fresh GET).

Board 44 (IAM) therefore follows the same lane rules as boards 3 and 37: `todo -> busy -> (comment) -> review`. Allowed lanes seen via `GET /list/44`: draft, backlog, needs input, refined, someday, soon, planned, blocked, todo, busy, feedback, review, testing, acceptance, done, obsolete, archive.

## Do this
- At the START of a TODO session, PUT `busy` first (zero cost, and it is what the lane rules expect), then post the "Started: draft PR" comment - that comment then satisfies the comment gate and the final move is one PUT with the score.
- If the order was missed: busy -> one fresh comment (the completion summary) -> review + score. One comment, not two.

Related: `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md` (same gate on board 3), CLAUDE.md "JengoWork lane path".

## Update 2026-10-02 (task 4712, same board 44): the rejected todo->review PUT answered HTTP 403 with body {err: transition ... not in the allowed transitions} (not HTTP 200 + err as above), so check the status code as well as the body. The comment gate was HTTP 422 {gate: comment, missing: [comment]}. Same fix: busy -> comment -> review + score; this session lost 3 calls by not PUTting busy first.

## Update 2026-10-02 (task 4765, board 44, third recurrence in one day): same miss again - I PUT review + implementation_confidence straight from todo (HTTP 200 + err body), then busy, then review hit the comment gate, then comment + review landed (score echoed 85). The dispatch prompt only says "move to REVIEW" and never mentions busy, and orchestration sessions do not load CLAUDE.md, so the busy-first rule (CLAUDE.md "JengoWork lane path") is not in front of the agent when it matters. The durable fix is one sentence in BuildTodoTaskPrompt (JengoWork: PUT busy at session start, then post the Started comment so it satisfies the comment gate); not applied from the session because editing and pushing AgentCoordinator.cs feeds the self-deploy path (hard rule 6: no rebuild/redeploy without explicit permission). Recommend the owner approves that prompt edit.

## Update 2026-10-09 (task 5133, board 11, sixth recurrence): same hop miss. New detail worth keeping: the comment-gate answer `{"gate":"comment","missing":["comment"],"taskId":..,"reason":".."}` has NO `err` and NO `id` key, so a script that only checks `d.get('err')` / `d.get('id')` reads it as "nothing wrong" (mine printed `None None None`); always GET the task afterwards. The rejected todo->review PUT again persisted `implementation_confidence` (72) even though the status did not move. Order that worked: score + comment (completion) while at busy, then `PUT {implementation_confidence, status: review}`; a later score change at `review` is a plain `PUT {implementation_confidence}` with no gate.
