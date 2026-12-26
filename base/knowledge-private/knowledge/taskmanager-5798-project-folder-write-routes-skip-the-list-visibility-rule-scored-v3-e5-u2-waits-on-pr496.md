---
title: TaskManager 5798 - Project folder rename/move skip the visibility rule the folder list applies; scored V3 / E5 / U2 / IC65, waits on the open Projects phase 3 PR
source: JengoWork task 5798 (board 3, TaskManager), TODO-labelled dispatch at `prioritization backlog`, 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, projects, folders, access-control, prioritization-lane, dispatch-label, 5798, 4823, pr-496]
relevance_to_jengo: whoever refines or builds 5798 gets the real code map, the pricing of option A vs B, and the dependency on PR 496 without re-reading the controllers
---

# 5798 - folder write routes vs the folder list rule

## What the task is
Non-blocking review note from PR 496 (task 4823). The folder list hides, for a plain member, every folder that leads to no board the caller can open, but the folder write routes (rename, move) only check "can see the Project", so they apply a weaker visibility rule than the list. Decision A (write only when the folder would show in the caller's own list, plus an exception for the creator's empty folder) or B (document that folder names are visible to every Project member).

## Dispatch handling
The prompt said TODO/implement, the live status was `prioritization backlog` (moved draft -> ready 09:03 by a human, assigned to Jengo 09:04). Rule from [[taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack]]: score or stand down, never implement. I scored (value 3, effort 5, urgency 2, intent confidence 65), posted one rationale comment, PUT `prioritized` with the four scores in the same call. The response already showed `schedule backlog` (the ready-lane hop on board 3, see [[taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533]]); the activity trail records only the `prioritization backlog -> prioritized` move.

## Code map (origin of `feature/4823-projects-phase3-api-mcp-household`, d275026)
1. `ProjectStructureController` (route `api/projects/{id}`) is NOT on `origin/develop`. It exists only in open PR #496. `git grep ProjectStructureController origin/develop` is empty. So 5798 cannot be built on develop until 4823 merges; the cheapest moment is a review fix inside PR 496.
2. The list rule is inline in `Folders()`: owner/admin (`CanManageProjectAsync`) sees all; others get `BoardAccessExtensions.FoldersWithAccessibleBoard(parentMap, folderIdsWithAnAccessibleBoard)`, fed from `ProjectBoards.FolderId` filtered by `AccessibleBoardIds`.
3. The legacy `FoldersController.List()` has the same rule but feeds it from `Boards.FolderId`, not `ProjectBoards`. A shared helper has to cover both feeds, or the two lists can disagree.
4. The legacy folder routes have the same family of gaps (write routes checking only Project visibility); a shared helper should cover them too.
5. `Folder` (Entities.cs) has no creator column. Option A's "creator exception" therefore means an additive nullable `CreatedByUserId` + migration (existing rows null = owner/admin only), effort about 8. The cheaper reading is "no boards anywhere below the folder" (an empty folder), no schema change, effort 5. Option B is docs only, about 1.
6. Existing 404-not-403 rule (`CanTouchFolderAsync`): folder ids are small integers and must not be probeable. Use the same for hidden folders.
7. Test patterns to copy: `FoldersApiTests.cs` (156 lines) for the legacy route, `ProjectsPhase3ApiTests.cs` for the Project routes. The four personas in the Done-when list (owner, member with a board in the folder, member without one, unrelated user) fit both.

## Scores and why
Value 3 (hardening, only matters if names are sensitive; household Project = two members), effort 5 (priced for A with the empty-folder reading), urgency 2 (non-blocking note), intent confidence 65 (A/B and the exception shape undecided). Recommendation left on the task: A, 404 for hidden folders, include legacy delete (and look at reorder) in the same change.

## Reusable
- A task-ID-level "Project API" route in a description can name a controller that is only in an unmerged PR. Check `git grep <Controller> origin/develop` before pricing or promising a start date.
- When a status PUT to `prioritized` echoes `schedule backlog`, that is the board 3 ready-lane hop working, not a wrong write. Read `/api/items/{id}/activity` to see what was actually recorded.
