---
title: TaskManager epic re-dispatched after a human approved its advance hold - finish the held move (busy, comment, review) and check the sprint for the blocking child (task 5408)
source: JengoWork task 5408 (EPIC: Board Views, TaskManager board 3), second TODO dispatch 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, epic, advance-hold, sprint, re-dispatch, spec-only, evidence-file, board-3]
relevance_to_jengo: an epic or spec-only task that comes back as TODO right after "[CONFIDENCE] advance hold approved" needs a short finishing pass, not a redo; the sprint check finds planning gaps no task field shows.
---

# What happened

Session 1 (2026-10-13) rewrote four child tasks from a team member's picture, set implementation_confidence 70 (< 80), the server set an advance hold and the task sat in `busy`. See [[taskmanager-5408-board-views-epic-design-picture-sync-4-columns-not-5-strip-not-column-spec-only-held-at-70]].
the owner then approved the hold in the task panel (23:06 UTC, `[CONFIDENCE] advance hold approved ...`) and, 70 seconds later, moved the task `busy -> todo` himself. That lane move is what re-dispatches an agent: the approval alone does not wake anyone up.

# What the second dispatch is for

The work is already done; the dispatch exists to finish the forward move the hold blocked. Do not redo the sync (the first note says so). The order that worked, with no 403 and no re-hold:

1. Fresh read-back of every edited task (`GET /api/v2/task/{id}`): description length, non-ASCII count (must be 0, the server mojibakes dashes), picture mentioned, `advance_hold_stage` null.
2. `PUT status=busy` (`todo -> review` is not an allowed transition on board 3), re-GET to confirm.
3. Attach a real evidence file for non-code work: `POST /api/items/{id}/attachments`, multipart `-F "file=@x.md;type=text/markdown"`, descriptive filename. Done before the review move so the F2.4 evidence gate has something real to find.
4. Comment first (review is a comment-gate lane), then `PUT {"status":"review","implementation_confidence":70}`, then re-GET status + comment list + `/api/items/{id}/activity`.
5. The unchanged score did NOT re-trigger the hold. Writing the same below-threshold value after an approval is safe; raising it to dodge the gate would be gaming, lowering it would have been a new hold event.

# New finding: the sprint is where the plan breaks

`GET /api/boards/{boardId}/sprints/{sprintId}/tasks` lists a sprint's members with lane names. Sprint "Jengo Board views" held 5416 (blocked on 5412), 5406, 5405 and the epic, but not 5412, 5411 or 5421, which were all `planned`. So the sprint goal could not finish: the blocker was outside it. Neither the ClickUp-v2 task JSON nor the task activity shows sprint membership, and an epic with `children: []` (links are prose only) hides it further.

Endpoint traps seen here: `GET /api/items/{id}` and `GET /api/sprints/{id}[/items]` return HTTP 200 with the SPA's HTML (index.html fallback), not JSON; `GET /api/boards/{b}/sprints` (list) and `/api/boards/{b}/sprints/{id}` (adds totalItems/completedItems) are the real ones. A JSON parse of the HTML fails with "Expecting value", which looks like a rate limit but is not.

# Epic routing decision

The epic's own deliverable (effort 2, spec sync) was finished, so it went to `review`, not `blocked` as for the umbrella in [[jengowork-epic-todo-dispatch-drive-children-unblock-comment-before-move-gate-3629]] (there the children were the epic's work). The comment tells the human not to accept the epic as done until the build tasks land. Children were left `planned` on purpose: promoting them is the owner's sprint call, and 5412's effort of 5 is probably too low.

# Reuse

Re-dispatch of a held task after "advance hold approved": read-back, busy, evidence file, comment, review, verify. And for any epic in a sprint: list the sprint's tasks and check that every blocker of a member is a member too.
