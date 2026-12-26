# TaskManager 5423 - collapsible task-detail sections: PR #459 self-merged before the REVIEW dispatch, two named sections have no owner

Task 5423 (epic 5413, Task Detail Screen), repo <github-org>/taskmanager, reviewed 2026-10-16/17.

## What shipped (PR #459, squash 9d37969)
- `frontend/src/CollapsibleSection.tsx`: one shared `<details>` component, chevron summary always visible, open state in
  `localStorage` key `taskSection.<taskId>.<section>` ('1'/'0'), keyed remount per task+section so state never leaks.
- Applied to the sections that exist today: Description (default open), Jengo details (default closed, explicit open persists),
  GitHub panel (`githubRefCount` on the detail DTO decides the default; manual toggle wins afterwards).
- "per task per user" = per browser profile. That matches the codebase convention (BoardView lane collapse is keyed by boardId,
  pinned boards / expanded folders are global keys); no user id is in any of these keys.

## Review outcome
Chain-finisher session merged the PR ~2 min after `busy -> review` and moved the task to `acceptance` itself, so the REVIEW dispatch
was a terminal-status misfire (see `terminal-status-misfire-documented-remainder-is-still-open-pr-3007.md`). Still worth the independent pass:
1. **Deferral target did not cover the deferral.** The comment said "Why it stopped" / "What Jengo tried" are #5419's lane-aware
   content. #5419's text (a layout per lane type) only has the human-input "What I need from you" summary (#5426), which is the
   closest thing to "why it stopped"; "What Jengo tried" is in no task. 5414 had already defined the description as
   "description / blocker note", so today "why it stopped" lives inside the Description section. Flagged to the owner in the task
   comment; not a merge blocker (nothing to collapse yet, no data field behind "what Jengo tried").
2. **The new DTO field had no backend test.** `githubRefCount` was only mocked in vitest; the browser script is not CI. Added
   `GitHubApiTests.TaskDetail_githubRefCount_countsStoredReferencesPerTask` in PR #463 (aa89363, test-only, merged). Mutation check:
   stub the count to 0 and the test fails. A push to #459's own branch would have resurrected a deleted branch, so it went in a new PR.
3. Own browser probe (11/11) beyond the implementer's 17/17: computed style of the summary, in-place SPA switch between tasks (no reload),
   Enter/Space toggle, nested Advanced `<details>` does not flip the Jengo state, no overflow at 390px, an unsaved description edit survives
   a collapse/expand (the children stay mounted).

## Practical notes for the next reviewer of this area
- Baseline: 66 vitest failures in `BoardView*.test.tsx` (`api.sprints is not a function`, mock missing after 5460) were identical on the PR
  and on origin/develop 24a1e1a; PR #461 fixed them. Full vitest on develop 96a2c45: 1086/1086.
- To baseline a second worktree without a second `npm ci` (~2.5 min): `cmd /c mklink /J <wt>\frontend\node_modules <other>\frontend\node_modules`;
  remove it with `cmd /c rmdir <junction>` BEFORE `git worktree remove` (a recursive delete would follow the junction).
- The detail panel's unsaved-description guard ("This task hasn't finished saving yet. Leave anyway?") blocks in-place task switching once a
  probe has typed into the editor: run dirty-edit checks LAST in a Playwright probe.
- JengoWork API answers 429 on the first call after idle; retry with backoff before reading an empty body as "no data".
- `vault-api.py get taskmanager` returned an empty key from the Bash tool but worked from PowerShell on this host.
- <ci-account> gh token: `printf 'protocol=https\nhost=github.com\n\n' | git credential fill` (the ambient GH_TOKEN is <ambient-account>).
