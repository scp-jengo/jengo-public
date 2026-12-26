# JengoWork board 3: the "prioritized" lane is now "prioritize ready" - a status PUT with the old name is HTTP 400 with an empty body (task 5947)

**Date:** 2026-10-19 | **Task:** JengoWork 5947 (board 3, prioritize backlog lane) | **Level:** 1

## Trigger
The transition prompt for the prioritize-backlog lane says "move the task to prioritized (or prioritization input)". On board 3 the
live statuses (`GET /api/v2/list/3`) are now phase-named: `prioritize backlog`, `prioritize input`, `prioritize approval`,
`prioritize ready`, `schedule backlog`, ... There is no lane called `prioritized` any more. The sibling doc for task 5948 (written the same
morning) still lists `prioritized`; the lanes were being renamed that day.

## What happened
- `PUT /task/5947 {"status":"prioritized"}` -> **HTTP 400, empty body** (no JSON, no `err`, no gate). Looks like a transport problem, is a
  plain "unknown status name". Nothing was persisted.
- `PUT {"status":"prioritize ready"}` -> HTTP 200 and the response already read `schedule backlog`: the ready lane auto-hops to the next
  phase's backlog (ConfidenceAutomationService phase-row forward target, task 5806 / prioritized sweep 5533). So "moved to prioritized" shows
  up as `schedule backlog` on a phase-configured board; that is success, not a mis-route.

## Reuse
1. Before a status PUT on a board you have not touched today, read the real names: `GET /api/v2/list/<boardId>` -> `statuses[].status`.
2. Map the prompt's stage words to the board's lane names via the stage/phase: Prioritize -> `prioritize ready` (done) / `prioritize input`
   (a question blocks scoring). Do not retry the prompt's literal word after a 400.
3. Order that worked for the prioritize lane: PUT value/effort/urgency/intent_confidence (echoed back non-null) -> POST the rationale comment
   (TL;DR first line when over ~600 chars) -> PUT the status. Verify with a fresh GET of task + comments afterwards.
4. Related: knowledge/jengowork-lane-sets-differ-per-board-draft-lifecycle-matches-none-swimlanes-endpoint-is-ground-truth-5948.md
