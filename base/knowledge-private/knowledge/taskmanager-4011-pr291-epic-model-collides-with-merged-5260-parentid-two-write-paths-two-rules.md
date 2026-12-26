---
title: TaskManager 4011 (PR #291) - the epic/tree foundation collides with the epic model develop merged two days later (5260), same ParentId column, opposite rules
source: JengoWork task 4011 REVIEW dispatch 2026-10-13, <github-org>/taskmanager PR #291 vs merged PR #309 (tasks 5260/5263)
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, epic-hierarchy, review, concurrent-sibling-pr, semantic-conflict, trial-merge, runtime-probe, stale-coordination-note, test-fixture-drift]
relevance_to_jengo: two tasks can independently add the same column with contradictory invariants; a clean-compiling trial merge and a green suite do not show it, a runtime probe through each write path does
---

# Two epic models, one `WorkItem.ParentId`

## Core Claims
- PR #291 (umbrella 4011 + EH-01 5098) models an **Epic** as a separate initiative (own lifecycle, ACL, `WorkItem.EpicId`) over **arbitrary-depth** task trees (`WorkItem.ParentId`, max 32, cycle/tenant guards, unique-leaf rollups).
- Develop PR #309 (tasks 5260/5263, merged 2026-10-12, two days after #291's last commit) models "**a task with children IS an epic**", **strictly single level** (`EpicService.ValidateParentAsync`), progress over direct children (`epic_progress`), a cascading stage gate (`epic_children`) and a `ChildCount` board-card badge. It ALSO declares `WorkItem.ParentId`.
- A coordination note posted on 5098 on 10-10 said "WorkItem.ParentId does not exist on any branch other than #291". True when written, false 48 hours later. Cross-task coordination notes in comments go stale the moment a sibling merges.
- Trial merge (`git merge origin/develop` in a scratch branch): 5 conflicting files (AGENT_PROGRESS.md, Entities.cs, AppDbContext.cs, Program.cs, WorkItemsController.cs), resolvable mechanically, then **0 compile errors and 1662/1668 tests green**. Of the 6 failures, 3 are baseline (`WorkflowPolicyEngineApiTests`, identical on clean develop) and 3 are the PR's own tests drifting (lane `"backlog"` renamed `"prioritization backlog"` by #301; task creation in `todo` now needs `urgency` since #298).
- The collision only shows at runtime. A throwaway xUnit probe (not committed) on the merged tree, tree root -> mid(done) -> leaf(open):
  - `PUT /api/v2/task/{id}` parent_id=mid -> 400 and `PUT /api/items/{id}` parentId=mid -> 400 (single-level rule), but `PUT /api/items/{id}/parent` -> 200 (new rule). One column, rule depends on the route.
  - develop's `epic_progress` on the root = 100% (1/1 direct child done), the new rollup = 0% (the only leaf is open).

## Why it matters
- Neither side is wrong against its own spec, and the 4011 spec ("Epic is NOT a Kanban card", arbitrary depth) directly contradicts 5260 ("strictly single level", tasks are epics). That is a product decision for the owner, not a conflict-resolution chore, so the review routed to `feedback` (board 3 does not allow review -> needs input) with options A/B and a recommendation, PR left open and unmerged.
- A review-time `git ls-tree origin/develop | grep -i <concept>` for the PR's own headline noun ("epic", "hierarchy", "sprint") would have surfaced develop's `EpicService.cs` / `EpicApiTests.cs` in seconds, before reading a 3,456-line diff.

## Reuse
1. Before reviewing a feature PR for a concept, search develop (not just the PR) for the same noun and for the same shared column/entity; read `git log origin/develop --since=<branch cut>` subjects.
2. If found: do a scratch-branch trial merge, resolve mechanically, build, run the full suite, then **probe each write path of the shared column** with the SAME input and compare. Green build + green suite is not evidence the two models agree.
3. Baseline-check any failing test file the PR does not touch on a clean develop worktree before attributing it (3 `WorkflowPolicyEngineApiTests` fail on develop today).
4. Delete the scratch branch/worktrees afterwards; never push the trial merge.

Related: [[review-cross-task-convergent-pr-superset-869egbckn]], [[debate-thermometer-sorting-3802-concurrent-sibling-pr-trial-merge-and-sibling-independent-tests]], [[taskmanager-eh01-5098-finish-umbrella-draft-pr-291-board-delete-fk-setnull-loses-inherited-epic-wal-copy-trap]], [[taskmanager-epics-4011-greenfield-groupby-inert-meeting-tentative-scope]] (its "no ParentId" claim is now stale: develop has one since #309).
