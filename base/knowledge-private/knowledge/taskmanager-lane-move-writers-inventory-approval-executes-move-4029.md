---
title: TaskManager - every writer of WorkItem.SwimlaneId (a lane-move rule must cover the approval path too)
source: JengoWork task 4029 review (<github-org>/taskmanager PR #243, merged 2026-09-30)
type: pattern
date_integrated: 2026-09-30
tags: [taskmanager, review, lane-move, sprint, workflow-approvals, mutation-sites]
relevance_to_jengo: any "when a task moves from lane A to lane B, do X" rule has more writers than the three obvious controllers
---

# Lane-move writers in TaskManager (verified on develop 44b7ada)

A rule that fires "when a task moves planned -> todo" (4029: attach the current sprint) was wired into
the three move paths the ticket named, via one shared static helper (`SprintAutoAttach`):

1. `WorkItemsController.Move` (board drag / native move)
2. `TasksController.Transition` (batch-review buttons)
3. `ClickUpV2Controller.UpdateTask` (v2 status PUT, what agents use)

`git grep "SwimlaneId = "` shows the other writers of `WorkItem.SwimlaneId`:

- `WorkflowApprovalsController.Approve` (~line 139): executes a pending `requires_approval` move later.
  It does NOT call any shared move helper. Only reachable when a board admin configured a
  requires_approval policy on that exact from/to pair (no default board has one). Filed as task 4674.
- `WorkItemsController.MoveToBoard` (~line 623): cross-board move, sprints are per board so N/A.
- `SprintsController` close-sprint (~line 208): carry-over of unfinished items back to a planned/ready lane, clears SprintId.
- `TaskCheckService` (~line 97): automated check failure reverts the task to the in-progress lane.

Rule: before calling a lane-move feature "done on all paths", grep the writers, then decide per writer
whether the rule applies. The ticket's own path list is a claim to check, not the inventory.

## Review facts worth reusing
- Lanes planned and someday are both LaneKind "ready": a rule that must tell them apart has to match by lane NAME.
- The sprint model does not enforce one active sprint per board (SprintsController update only allows planning -> active,
  no uniqueness check, no unique index), so "the current sprint" needs a tie-break (4029 uses latest StartUtc).
- Lane descriptions come from `DefaultBoardFactory.DefaultLanes` and only reach NEW boards. There is no backfill for
  existing boards (board 3's lane descriptions were empty on 2026-09-30), and the built-in template seed in Program.cs
  does not copy Description at all.
- The 5 known failing tests on develop 44b7ada: WorkflowPolicyEngineApiTests (Approve, Reject, RequiresInput v2) x3,
  MoveBoardApiTests.MoveBoard_blockedByDoR_whenTargetBoardHasDoRAndItemFails,
  TransitionEventEngineApiTests.CanonicalTransitionEvent_WrittenViaClickUpV2StatusUpdate. Confirmed by running them on a
  pristine detached worktree of origin/develop, so a PR that shows exactly these 5 did not cause them.
- gh auth for <ci-account> repos: vault entry (`vault-api.py credential <project> <id>`, output has a text header before the JSON) worked; keyring accounts were all dead.

Related: `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md`
