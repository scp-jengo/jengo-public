# TaskManager 6194 - frontend tests for the sprint-screen epic layer: what is actually testable

Date: 2026-10-21. Board 3, task 6194 (follow-up of 5456), prioritize-lane score pass dispatched under the TODO template; the lane text won, so no worktree and no PR. Scored V3 / E2 / U2 / IC80 (all on the 1,2,3,5,8,13 scale, stored as sent), comment 31381, `PUT status="prioritize ready"` landed straight on `schedule backlog` (same as 6190/6193/6197). Activity showed only `created` (the owner, ChatGPT connector) and `assigned` (jengo-agi), so no human had scored it.

## What the code says (origin/develop d4c9a272, `frontend/src/SprintsView.tsx`)

- `loadSelection` builds `planItems` from the planning-backlog lanes minus the sprint's tasks. `epicItems` = items with `childCount > 0`, but ONLY when `sprint.status === 'planning'` (else `[]`); `backlog` = items with `childCount === 0`. So an epic never reaches an assign list, in any sprint status.
- The planned-sprint card (about lines 600-680) recomputes `sprintEpicMap` / `sprintGrouped` / `sprintUngrouped` and renders per epic a header row (title + purple `EPIC` badge, no button) with its sub-tasks under it, each with an `Assign` button; ungrouped items follow. Grouping key: `item.epicId` looked up in the epic work item's own `id`.
- The top-level `grouped` / `ungrouped` / `epicMap` (lines 178-188) are only defined, never rendered: dead code left by 5456. Test the rendered output, not those maps.
- There is NO draggable markup anywhere: the "Drag tasks here to assign" box is plain text, grep finds no `draggable` / `onDrop`. "Epics not draggable/assignable" can only be asserted as: no Assign button on the epic row, `api.assignToSprint` never called with an epic id, epic title absent from the active sprint's Add tasks picker.

## Test recipe

`SprintsView.test.tsx` (616 lines) already has the fixture pattern: `mockApi.swimlanes` ({id, name, laneKind:'ready', stage:'Plan'}), `mockApi.items` ({id, title, swimlaneId}), `mockApi.phases`, a `draft` planning sprint (`{...sprints[0], id:3, status:'planning', startedUtc:null}`), see 'a sprint in planning offers Start...' (line 147). Add one `describe('SprintsView epic layer (task 5456 / 6194)')` with: (1) planning sprint, epic `{id:80, childCount:2}` + two children `{epicId:80}` + one loose item -> epic title and an `EPIC` badge render, the children are indented under it with Assign, the epic row has no Assign and is not in `assignToSprint` calls; (2) grouping by `epicId` including an item whose `epicId` matches no epic falling to the ungrouped list; (3) active sprint -> Add tasks picker lists the loose item but neither the epic nor an EPIC header.

## Open point for refinement

The fixture contract is `item.epicId === epicItem.id`. Task 6085 (epics not visible on the sprint view) says live data may link children via `parentId` or an Epic-entity id instead, so tests on this fixture pin the CURRENT contract, they do not prove it matches production. Settle that (or split it) before building more on the layer.

## Process notes

- Overlap: open PRs #551 and #595 both append to `SprintsView.test.tsx` and edit `SprintsView.tsx`; expect a trivial end-of-file conflict, merge develop (never rebase).
- PUT of the four scores did not move the lane and the comment did not either; only the status PUT did. Scores were non-null only after my PUT, so the 6082 trap (seeded scores + first comment auto-advancing) did not apply; I checked `/api/items/6194/activity` first, as 6081/6085/6053 taught.
