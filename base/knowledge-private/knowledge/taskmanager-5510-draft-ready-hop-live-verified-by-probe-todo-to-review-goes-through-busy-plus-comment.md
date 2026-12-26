# TaskManager 5510 - draft ready -> prioritization backlog hop: verified live without touching real tasks

Date: 2026-10-15. Task: JengoWork 5510 (board 3). TODO dispatch after the work had already merged (PRs #371, #397) and a team member had moved the task testing -> todo with no reason given (advance hold, test_confidence 65 < 80).

## What was already true on production (read back, not assumed)
- `GET /api/version` sha == develop head, so the build with the PhaseName route in `ReadyLaneAutoAdvanceService` is deployed.
- Lane 1634 = ready/Draft, lane 1627 = backlog/Prioritize. The two lanes are now NAMED "ready" and "backlog" on the board (renamed from "draft ready" / "prioritization backlog"); `scripts/configure_board3_draft_handover.py` finds them by those names (SOURCE="ready", TARGET="backlog"), so a rename breaks it. Dry-run on prod: "already set", 0 tasks to move.
- Backfill is visible in `GET /api/boards/3/transition-log` (the canonical audit; board 3 has NO triggers, so the "trigger log" of the Done-when is the transition log): tasks 5521/5581/5563 moved ready -> backlog at 2026-10-14 20:05 UTC, ~20 min after the merge. The moves carry no reason string (the script uses the audited `POST /api/items/{id}/transition`, not the hop).

## The non-obvious part: phase order comes from SortOrder, not names
`PickByPhaseName` groups lanes that have a non-null PhaseName and ranks each phase by the MIN SortOrder of its lanes. "Draft" has ONE phased lane (1634, sort 1); the plain "draft" lane 1004 has no PhaseName and does not count. The hop only works because 1634 sorts before 1627/1628/1629 (Prioritize, min sort 2). If someone drags "ready" below the Prioritize lanes the hop silently targets the wrong phase or nothing. Simulate it read-only before trusting a lane config: GET `/api/boards/3/swimlanes`, group by phaseName, rank by min sortOrder, take the lowest backlog lane of the next phase (Draft -> 1627, Prioritize -> 1635, matching the live hops).

## Live probe pattern (zero residue)
`POST /api/items` {boardId, swimlaneId: 1004, title "[probe 5510 - delete me] ...", other fields null} -> `POST /api/items/{id}/transition {toSwimlaneId:1634}` -> read `GET /api/boards/3/items` + `transition-log?taskId=`: it landed in 1627 in ~0.1 s with the audit row "ready lane 'ready' - auto-advanced to next phase's backlog (task 5397)" -> `DELETE /api/items/{id}` (agent key has Full level, returns 200). Moving the probe OUT of backlog first is refused (422 gate `scores`: value/effort/urgency/intent_confidence), so just delete it. Lane 1627 is `automated`, so delete immediately; GET afterwards returned 404 and the lane held only the real task.

## Board 3 status route for an agent finishing a todo task
`todo` allows only needs input / blocked / busy (+1468). `PUT status=review` from todo -> 403 "transition ... not in the allowed transitions". Route: PUT busy (with the confidence score), then POST a comment, THEN PUT review - the review move without a comment after busy is 422 gate `comment`. implementation_confidence rides along on each PUT.

## Reuse
A post-merge TODO re-dispatch with only a silent human reject: do not re-implement; prove each Done-when item by read-back (version sha, lane config, transition log), simulate the resolver on live data, then one cleanly-deleted probe for the end-to-end claim. Then `review` so the test stage can re-score.
