# TaskManager 6193 - wiring the board UI to the swimlane-view-state API: what "frontend only" hides

Date: 2026-10-21. Board 3, task 6193, prioritize-lane score pass (dispatched under the TODO template; lane text wins, no worktree or PR). Scored V5 / E5 / U2 / IC75, comment 31275, `prioritize ready` auto-advanced to `schedule backlog`.

## Context

Follow-up from the 6146 review (PR #621 was a CRLF/BOM-only rewrite, closed). a team member: localStorage stays the design; create a separate task if cross-device persistence is wanted. 6193 is that task. The server API (task 1738) exists and has no frontend caller.

## What the code says (origin/develop cce4f3b2)

- `SwimlaneViewStateController`: GET lists ONLY collapsed lanes; PUT with `isCollapsed=false` DELETES the row. No row = expanded. The entity has no timestamp column.
- `BoardView.tsx` `Lane` (single render site): `useState` lazy-initialised from localStorage key `taskmanager.collapsed.<boardId>`, default `map[lane.id] ?? (isHold || items.length === 0)`. Hold lanes (human-input, waiting) and empty lanes default to COLLAPSED.
- An effect in `Lane` auto-expands a collapsed non-hold lane when items arrive, by calling the same `setCollapsed(false)` that a user click calls.
- `roleId` is not used anywhere in the frontend outside `api.ts`; the board has no role selector.
- 15 of 16 `BoardView.*.test.tsx` files hand-roll their `api` mock; only `BoardView.phaseCollapse.test.tsx` has `boardNotices`. The 6146 review reported the suite red on develop (`api.boardNotices is not a function`); not re-run here.

## Consequences for whoever refines/implements 6193

1. The API cannot represent "explicitly expanded". For lanes whose default is collapsed (hold, waiting, empty) an expand is not syncable without a small backend change (persist explicit false rows or return both states). That moves effort 5 -> 8 and breaks the ticket's "frontend only" scope line.
2. No timestamps, so "most recent wins" is impossible frontend-only. Suggested default: server wins for lanes it lists; localStorage is the cold-start/offline cache; push local collapsed lanes once if the server has none for the board (do not wipe existing local state on first load).
3. The auto-expand effect must be separated from user toggles, or every board load fires PUTs.
4. Wire `roleId = null` ("All lanes") only; per-role has no UI. Phase-group collapse (task 5736) has no server counterpart and stays local.
5. A new `api.swimlaneViewState` call in BoardView throws in every test whose mock lacks it: guard the call or fix the shared mock; put the new tests in a file modelled on `BoardView.phaseCollapse.test.tsx`.

## Process notes

- PUT of V/E/U/IC alone did not move the lane; the comment did not move it; the status PUT to `prioritize ready` landed straight on `schedule backlog` (same as 6190). All sent values were on the 1,2,3,5,8,13 scale, so nothing snapped.
- The auto-advance created handler run 252 for `schedule backlog` while this session still held the task: it failed `dispatch` with HTTP 503 `already_running` (attempt 1/3). Harmless; it retries.
- The CorrelationId in the prompt (`created-6193-b62dffef`) is a creation-event id, not a handler run; no outcome POST was attempted (404 on this lane in earlier sessions).

Related: knowledge/taskmanager-score-pass-rationale-comment-must-use-scale-values-server-snaps-4-to-3-6-to-5-5989.md, knowledge/taskmanager-6190-project-top-level-container-gap-analysis-placement-only-config-on-board-prioritize-v55-e21-u8-ic70.md.
