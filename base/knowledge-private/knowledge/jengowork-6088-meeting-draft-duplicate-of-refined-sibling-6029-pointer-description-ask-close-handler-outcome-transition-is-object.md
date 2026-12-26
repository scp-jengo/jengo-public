# Refinement of a meeting-extracted draft that a refined sibling already names as its duplicate (task 6088)

**Date:** 2026-10-21 | **Board:** Jengo Work (3) | **Lane:** refinement backlog (handler run 224, attempt 3/3)

## What happened
Task 6088 ("Document Definition of Done and Definition of Ready for JengoWork in JengoKnowledge") arrived in the refinement lane with the owner's own V3/E3/IC90 already set, one paragraph of text and no Problem / Solution / Done when sections. It was drafted from one minute of meeting Q55ZGI (16:39). The same dictation had already been turned into task 6029, refined the day before (V5/E8/U2/IC75), whose Technical notes end with "A duplicate draft ... came from the same meeting minute; close it when this ships". Siblings 5982 (board link, edit entry point, board 3 backfill), 5433 (content for other boards) and 5446 (board-creation prompt) cover the rest; 5256 (documents written at board creation, gates read them) is shipped.

## What I did
1. First calls: `GET /api/items/6088/activity` (the owner's ChatGPT-connector key had scored and advanced it), comments, handler-runs. No score written.
2. Board 3 title scan over all list pages (100 per page) for "definition / ready / done / knowledge" found 6029 and 5982 within minutes; read both descriptions and every comment before drafting.
3. Verified live: `GET /api/boards/3/dor-items` (3 rows) and `/dod-items` (4 rows); board 3 has `knowledgeProjectSlug = taskmanager`; the writer only runs at board creation, so there is no slice that can ship without the backfill the siblings own.
4. Rewrote the 6088 description (ASCII only, description-only PUT, no value/effort in the body) as a duplicate record in Problem / Solution / Done when / How to test / How to review form, keeping the original request at the bottom. Response status stayed `refinement backlog`; no `??` in the re-read.
5. Posted one comment led with `**What I need from you:**` (90 chars) asking a person to mark it obsolete (an agent cannot move a task into the done / obsolete lane), requested transition `refinement input` named in the comment.

## Non-obvious
- A description-only PUT on a task that already carries the owner's value/effort/intent did not auto-advance it (same as 6160). Safe, but only because I left value, effort and intent_confidence out of the body.
- `POST /api/items/{id}/handler-outcome`: the `transition` field is an OBJECT (`{"swimlaneId": int?, "laneName": string?}`), a string such as `"refinement input"` answers 400 ("could not be converted to HandlerTransitionRequest"). The orchestration `run-...` id still answers 404 (known, task 5958). Whoever fixes 5958 should send `{"transition":{"laneName":"refinement input"}}`.
- Refinement lanes on board 3: backlog 1630 (allowed 32, 33, 1576, 1763), input 32, approval 1763, ready 33.

## Reuse
For a draft whose scope is fully covered by a refined sibling that already names it: do not write a second spec and do not send it to ready (a todo executor would redo the sibling's work). Rewrite the card as a pointer in DoR form, ask one question a person can answer in one click (close it), and say what the alternative would be. If the sibling's text does not already name the draft as a duplicate, check its comments first. Related: [[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]], [[jengowork-meeting-extracted-task-twin-on-other-board-already-built-5279-5304]].
