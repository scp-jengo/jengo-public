# TaskManager 5955: a startup migration "for board 3" that ran on every board

Date: 2026-10-21. Task: JengoWork 5955 (board 3 phase-model follow-through). Repo: <github-org>/taskmanager. Fix: PR #659 (follow-up to merged PR #637).

## What happened

Task 5955 listed board-3-only config work (rename lane #1633 `deployment` -> `deploy backlog`, wire default transitions, drop dangling lane ids). the owner had already done all of it through the REST API on 19-10. A first execute session still shipped PR #637, three idempotent startup migrations in `Program.cs`. The rename query was `Swimlanes.Where(LaneKind == Deployment && Name == "deployment")` with no board filter. On live data it was a no-op for board 3 (already renamed) and a rename on 8 other boards (Password Manager, Jengo Calendar, Jengo Network, a third party, a client project intern, 3 scratch boards). Jengo AGI's deployment policy defaults to matching the status names testing/deployment, so those boards could stop matching.

The review pass caught it only because it ran the PR's three startup queries read-only against live data via the API. The PR body, the tests (none were added) and the diff comment ("board 3") all looked fine. PR #637 was then approved and merged by a later pass without the scope fix; the execute dispatch that followed found the task already moved to `acceptance` by the owner.

## Pattern

A startup migration is executed against every row it matches, on every restart, on every environment. A comment or PR title saying "board 3" scopes nothing. When a task is one board's config, filter by board id in the query, and extract the query into a small static class so a two-board unit test can pin the scope (PhaseBackfillTests style: in-memory SQLite, `new Board { Id = 3, PublicId = "..." }` - `PublicId` must be unique per board or SaveChanges throws a UNIQUE constraint error).

## How to check before the deploy

1. `GET /api/version` returns the live sha; `git merge-base --is-ancestor <merge sha> <live sha>` says whether the migration has already run. Build 762 (4a60e943) predates #637, so the fix landed in time.
2. List the lanes across all boards (`/api/boards` then `/api/boards/{id}/swimlanes`) and see which rows the migration's WHERE clause would match.
3. Mutation-check the new test: drop the board filter and confirm the test fails.

## Dispatch notes

- The execute dispatch (review backlog -> execute backlog at 11:45:11) arrived 40 s before the owner's connector moved the task to `acceptance`. Status, activity and the merged PR were re-read before any write; the task was left in `acceptance` with no score changes, and the follow-up PR was announced in one comment.
- The wiring migration (step 2) still re-runs on each restart for phase-model lanes with empty transitions; left untouched and flagged in the PR for the owner.

Related: [[taskmanager-6038-execute-dispatch-pr602-merged-mid-session-human-moved-acceptance-no-write]].
