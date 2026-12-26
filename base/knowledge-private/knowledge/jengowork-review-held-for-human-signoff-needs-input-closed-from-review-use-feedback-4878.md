---
title: JengoWork REVIEW dispatch held for a human sign-off - `review -> needs input` is a closed transition on board 6, `feedback` is the reachable status (task 4878)
source: task 4878 (JengoWork board 6 "Jengo Live Meeting"), PR #94 <github-org>/jengo-live-meeting, 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [jengowork, status-gate, lane-transitions, review, feedback, needs-input, comment-gate, design-confirmation-gate]
relevance_to_jengo: the review prompt's PRE-MERGE DESIGN-CONFIRMATION GATE says "PUT needs input", but on board 6 that move from `review` is rejected; a session that does not know loses calls and risks the scores sent in the same PUT.
---

# The case

PR #94 (Apple "Hide My Email" gets its own login message) was code-correct and tested, but the task's Done-when said the copy and the Apple steps are DRAFT and
"need the owner's OK before approval", and a merge to `develop` deploys (see [[jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review]]). Nobody had answered on the
task, so the right verdict is: code approved, PR left open and unmerged, a human decides. The review prompt routes that to `needs input`.

# What the server did

1. `PUT {"review_confidence":82,"test_confidence":70,"status":"needs input"}` -> HTTP 403
   `{"err":"transition from 'review' to 'needs input' is not in the allowed transitions configured for this lane"}`. The response had no task body and I did not re-GET before the next PUT, so whether the two scores in that body were stored is unknown (board 44 did store them, see [[jengowork-rejected-status-put-still-persists-implementation-confidence-board44-4738]]).
2. `PUT {"review_confidence":82,"test_confidence":70}` alone -> 200, both echoed back, status still `review`.
3. `PUT {"status":"feedback"}` -> HTTP 422 `{"gate":"comment","missing":["comment"]}`: a comment must exist before the move.
4. POST one ASCII-only comment, repeat step 3 -> 200, `status: feedback`; GET read-back showed `feedback`, 82, 70 and the comment.

# How to apply

- For a review that must wait on a human but whose lane does not allow `needs input`, use `feedback` and say in the comment WHY it is not `needs input`, so the human knows it is a sign-off wait and not a request for rework.
- Send score fields in their own PUT first, so a rejected transition cannot be the only thing carrying them.
- Post the comment BEFORE the status PUT (the comment gate is checked on `feedback`/`review` moves); read both the HTTP code and the body, board 3 answers 403 where board 38 answers 200 for the same `err`.
- Do not take the lack of a human reply as confirmation, and do not merge a deploy-on-merge branch to make the task look finished.

Related: [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]], [[jengowork-rejected-status-put-still-persists-implementation-confidence-board44-4738]], [[review-pr-complete-blocked-on-premerge-design-confirmation]].

# Recurrence 2026-10-17 (task 4822, PR #437, board 3)

A review session on board 3 wrote a correct ask (code approved, merge held because a Done-when item needs a human A/B/C answer on task 4821) but its status PUT to `needs input` was refused with the same 403 and the session ended. Nothing in the task showed it: the newest comment said needs input, the status stayed `review`, and `review` is an automated lane, so the next review agent was dispatched about 30 minutes later (the handler-fire retries had already failed once with already_running).

How to see it fast, no guessing:
- `GET /api/items/{id}/activity` (JengoWork native route) lists every move. A comment row with no `moved` row after it means the move never landed.
- `GET /api/boards/{boardId}/swimlanes` returns `allowedTransitions` as lane ids; resolve them against the same list. Board 3: review -> todo, busy, feedback, testing; `needs input` is reachable only from todo and busy. `feedback` is not automated.
- Comments cannot be edited or deleted (PUT and DELETE on `/api/v2/comment/{id}` both return 405). Probe the allowed transitions BEFORE writing the comment, so the comment names the lane the task really goes to. I wrote it first, announced `needs input`, and then had to post a second comment correcting it.

Fix shipped: jengo-agi 9b315f5 adds a TRANSITION-CLOSED FALLBACK paragraph to the review prompt's NEEDS-INPUT REMINDER (read the body of every status PUT; on this 403 use `feedback`; never end with the status unchanged). It takes effect at the next jengo-agi deploy, which needs the owner's permission. Third confirmed instance (4878, 4462, 4822), so the note was no longer enough on its own.
