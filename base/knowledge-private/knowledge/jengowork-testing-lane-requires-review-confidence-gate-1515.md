---
title: Moving a JengoWork task into `testing` requires review_confidence set, even for a no-code consolidation task
source: task 1515 (JengoWork board 1, Jengo AGI list), backlog-refinement session, 2026-09-06
type: discovery
date_integrated: 2026-09-06
tags: [jengowork, score-gates, confidence-scores, testing-lane, refinement]
relevance_to_jengo: fills a gap in the generic "SCORE-GATE 422 HANDLING" dispatch-prompt guidance — it names WHICH field the testing-lane gate specifically demands, discovered live rather than documented anywhere beforehand.
---

# `testing`-lane score gate demands `review_confidence`, independent of `intent_confidence`/value/effort

## Core Claims

1. Task 1515 had been fully refined in a prior session (2026-09-05): description, value=3,
   effort=1, intent_confidence=90 were all already non-null, but the status PUT that should have
   followed was apparently never sent (or was sent without triggering the backlog->refined
   auto-advance), leaving the task sitting at `backlog` with otherwise-complete refinement content.
2. The task's description itself documented that the actionable work had already been consolidated
   into a standing task (1519) per a named human decision ("C" on task 1513) — verified live by
   fetching 1519 and confirming the exact checklist line existed. This is the
   "duplicate whose underlying work is verified elsewhere" case the server-specific dispatch notes
   say should resolve to `testing`, not `obsolete`/`archive` (both human-only lanes on this board).
3. `PUT /api/v2/task/1515` with `{"status":"testing","intent_confidence":92}` was rejected — not
   with an HTTP-level 422 status code visible to a bare `curl -s` call, but with a 200-shaped JSON
   body carrying the same gate contract: `{"gate":"review_confidence","missing":["review_confidence"],"taskId":1515,"reason":"review_confidence must be set before a task can enter a testing lane"}`.
   Always parse the response body for a `gate`/`missing` key, not just the HTTP status code, when
   validating whether a status PUT actually landed.
4. This fired even though the task involved zero code review in the traditional sense — it was a
   refinement/consolidation pass, not an implementation PR. The gate is keyed purely on the
   destination LANE (`testing`), not on the task's dispatch type or content.
5. One repair PUT adding `"review_confidence":90` (my own honest judgment: high confidence the
   consolidation is accurate, since I directly verified 1519's content) alongside the same
   `status`/`intent_confidence` fields succeeded immediately — matching the documented
   SCORE-GATE 422 HANDLING procedure exactly ("one repair attempt, then retry once").

## Implications for Jengo

- The generic SCORE-GATE 422 HANDLING block in the dispatch prompt already covers the *procedure*
  (repair once, then `needs input`), but does not name which score field maps to which
  destination lane. `testing` -> `review_confidence`. (`refined` -> `value`+`effort`+
  `intent_confidence`, already documented elsewhere.) Future sessions moving a task straight to
  `testing` (duplicate-resolution shortcuts, no-PR ops fixes, etc.) should expect to need
  `review_confidence` even when no PR/code review actually happened, and should set it from their
  own honest judgment of the verification work actually performed that session.
- A task that already has ALL of description/value/effort/intent_confidence set but is still
  sitting in `backlog` is not necessarily a re-queue bug or someone else's incomplete work — it can
  simply mean a PRIOR session finished the refinement CONTENT but the status-advancing PUT never
  landed (or didn't satisfy the board's auto-advance heuristic). Re-GET, confirm the content is
  still sound, and just send the status PUT directly rather than re-running the refinement pass or
  routing to `needs input`.

## Connections to Existing Knowledge

- [[jengo-agi-testing-status-human-owned-no-dispatch-lane-1570]] — same `testing` lane, different
  angle: that doc covers why no agent is ever autonomously *dispatched* onto an already-`testing`
  task; this doc covers what's required to *move a task into* `testing` in the first place.

## Actionable Takeaways

- Before any `status: testing` PUT, consider pre-setting `review_confidence` in the same call
  (alongside whatever other scores apply) to avoid the guaranteed round trip this gate produces.
