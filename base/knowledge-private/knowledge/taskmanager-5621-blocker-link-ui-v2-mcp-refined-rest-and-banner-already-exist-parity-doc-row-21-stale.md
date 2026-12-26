# TaskManager 5621 - "link a blocker" UI + MCP + v2: the server half already exists, three consumer surfaces do not (refined 2026-10-15)

JengoWork board 3, BACKLOG refinement -> `refined`, value 13 / effort 8 / urgency 5 / risk 22 / intent_confidence 78. Follow-up of 5438 (plan blocked lane, in `testing`) and 4011 (dependency API).

## What was found (all read on `origin/develop`; local `main` of <github-org>/taskmanager was 384 commits behind)

- The edge is `WorkItemDependency(TaskId, DependsOnTaskId)`: `TaskId` waits on `DependsOnTaskId`, which is the BLOCKER. Direction is easy to flip when naming the v2/MCP field.
- REST is complete: `GET/POST /api/items/{id}/dependencies`, `DELETE .../{dependsOnTaskId}` in `HierarchyController`, rules in `WorkItemHierarchyService.ValidateDependencyAsync` (self, cross-tenant, duplicate, within-tree parent/sub-task, cycle) under `WorkItemHierarchyService.Gate`. Permission: `full` on the BLOCKED task's board; the blocker only has to be visible.
- The banner needs no server change: `PlanBlock.DescribeAsync` (`GET /api/items/{id}/plan-block`) reads the same table. The only new frontend work is re-fetching it after a link change (`detailRefresh` in `TaskDetailPanel.tsx`) and a picker. `SubtasksPanel.tsx` already has a searchable `ParentPicker` to reuse.
- `frontend/src/api.ts` has NO dependency calls at all; `en.ts`/`nl.ts` have `hierarchy_*` error strings but no `dependency_*` ones, so the API's refusal codes would show raw.
- ClickUp-v2 (`ClickUpV2Controller`) handles `parent_id`/`epic_id` by validating in the controller and applying under the hierarchy gate with the final save; `blocked_by {add, rem}` (mirrors `assignees`) should follow that, with the add/remove logic moved out of `HierarchyController` into the service so it is not copied. Put it on the single-task GET only, like `children` (TaskShape is the list shape: a per-task dependency query would be N+1).
- Stale docs to fix in the same change: `mcp-server/epic-tools.js` header lists "task dependencies" as not supported, and `docs/mcp-parity.md` row 21 says "no backend support - no dependency model exists" (written 2026-09-24, while 4011's API was already there).
- Edge worth putting in the spec: linking a blocker that is ALREADY finished shows the resolve cue at once (it is derived) but posts no `[PLAN BLOCKED] Blocker resolved` comment, because that comment fires from `PlanBlock.OnTransitionAsync` on a lane change only.

## Pattern

When a ticket says "there is no way to do X from the UI/MCP", check the server first: here the whole feature was built and tested server-side (5438 + 4011) and only the creation path for the data had no consumer. Size it as three thin surfaces plus one service extraction, not a new feature. Same family as the opt-in wiring gaps (a capability exists, nothing reaches it).

## Process notes

- Local clone of the TaskManager repo is not a safe read source: `git fetch` then `git show origin/develop:<path>`.
- Description cap is 2485 characters; the first draft of a six-section spec for a three-surface ticket was 3167. Cut Technical notes and repeated rationale, never Done-when.
