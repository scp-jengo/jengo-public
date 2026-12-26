# TaskManager: an EF query with `string.Equals(a, b, StringComparison.X)` compiles, then answers 500 - and hid in the untested branch (task 6097)

Date: 2026-10-22. Repo: <github-org>/taskmanager. Related: PR #687 (first version of promote-to-epic), PR #695 (rework).

## What happened
- Task 6097 "Auto-promote task to epic and move to epics board" was merged (PR #687), deployed, moved through the lanes
  and then bounced by the owner at acceptance: "the epic tasks don't appear on the epics board", "the boards are also not in
  the Jengo Work project, I can't move them there manually".
- Live evidence that the click had never succeeded: epics board 96 had 0 tasks, no 5th Epic row existed (all four epics
  predated the deploy), and the live build sha equalled develop (so it was not a stale deploy).
- Root cause: `PromoteToEpic` resolved the epics board with
  `.Where(b => ... string.Equals(b.BoardType, BoardTypes.Epics, StringComparison.OrdinalIgnoreCase))` inside an EF query.
  EF Core cannot translate the `string.Equals` overload with a `StringComparison` argument -> `InvalidOperationException`
  at the first await -> HTTP 500 before the Epic was created. The UI sends no board id, so EVERY click took that path.
  The explicit-board branch next to it did the same comparison on an already-materialised object (in memory), so the
  one branch that worked looked like proof the code was fine. PR #687 shipped with zero tests.

## Rules that follow
1. In an EF query compare stored, normalised strings with `==` (BoardType is normalised to lower case on write). Keep
   `string.Equals(..., StringComparison)` for in-memory objects only. It is a runtime failure, not a compile warning.
2. Every branch of a new endpoint needs one API test that takes it - especially the "no explicit argument" default branch
   the UI actually uses. The two tests that failed first here (fallback, no epics board anywhere) found the bug in 5 s.
3. When acceptance says "nothing shows up" on a merged feature, check the live data and the live version before theorising
   about configuration: an empty target board plus no new rows means the write never happened.
4. "Wrong board" can be a second, independent bug: the old rule was "lowest-id epics board of the workspace", so one
   Project's task could land on another Project's epics board. Prefer the board's own link, then the board shown in the
   same Project (`ProjectBoards` home/linked placements), then the workspace fallback.
5. A UI that can only list the folders of the current Project cannot move a board to another Project: look for the missing
   menu entry before concluding a permission is wrong (`PUT /api/boards/{id}` with `projectId` already supported it).

## Verification pattern that worked
Targeted API tests (`--filter FullyQualifiedName~PromoteToEpic`), a baseline run of the same failing classes on a
pristine `origin/develop` worktree to prove the 10 red tests were pre-existing, `tsc -b`, and a Playwright script
(`scripts/verify-6097-promote-to-epic.py`) against a scratch backend started with `Auth__DevUser` and a throwaway DB.

See also: taskmanager-workflow-policy-engine-only-wired-into-one-of-three-routes-4360-pr224.md (the same epic-routing
helper is called from three controllers: ClickUpV2, Hierarchy, WorkItems - change all three call sites together),
taskmanager-base-checkout-stale-on-main-grep-false-negative-use-git-grep-origin-develop-6269.md.
