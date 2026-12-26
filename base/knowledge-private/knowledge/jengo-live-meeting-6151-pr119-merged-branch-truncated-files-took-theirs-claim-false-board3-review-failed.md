# Board 3 review of a "merged branch" PR: the "took THEIRS (develop)" claim was false, the files were truncated (task 6151, 2026-10-20)

## Trigger
Task 6151 (JengoWork board 3, `review backlog`, jengo-live-meeting PR #119 `task-405-meeting-draft-review-merged`). The task text said all six conflicting files "took THEIRS (develop)" and listed a 5-item checklist (integration, `applyJengoResult`/`aggregatePendingProposals` intact, 17 unit tests, UI smoke test, restart persistence).

## What was actually wrong
- Merge base of the PR branch was the develop tip (0 behind, 4 ahead), yet `git diff --stat origin/develop origin/<pr-branch>` showed +1590 / -6685 in 5 files. When the branch already contains develop, that diff is the PR's own damage, not drift.
- `server.js` 6086 -> 1856 lines (81 -> 35 route registrations), `lib/drafts.js` 315 -> 230 lines with no `module.exports`, `test/drafts.test.js` 24 -> 8 tests. `node --check` failed on `server.js` and `lib/drafts.js`; the drafts test file could not even load; `AGENT_PROGRESS.md` still carried a literal `>>>>>>> origin/develop` marker.
- The feature itself (task 405) had already shipped via PR #2 and PR #9, so the PR was also redundant.

## Fast review recipe (about 10 tool calls, no UI needed)
1. `git fetch origin develop <pr-branch>`; `git rev-list --left-right --count origin/develop...origin/<pr-branch>` and `git merge-base`.
2. `git diff --stat origin/develop origin/<pr-branch>`: thousands of deletions on a "feature add" PR = stop.
3. Detached worktrees of both refs, junction `node_modules` from the base clone (`mklink /J`, remove with `cmd /c rmdir` before `git worktree remove`).
4. `node --check` on each changed JS file; run the named test file on both refs; compare route counts with `grep -cE "app\.(get|post|put|delete|patch)\("`.
5. `git grep -nE '^(<<<<<<<|>>>>>>>)'` for leftover markers (the one in AGENT_PROGRESS.md was the only one).
A conflict resolution that "took theirs" on a mechanical merge should never change line counts of develop-owned files; any large shrink means the wrong blob was kept or a file got truncated.

## Board 3 mechanics confirmed
- From `review backlog` the agent lanes are execute backlog (37), review input (1769), review ready (1771). Failed review: post the comment first, then one `PUT {"review_confidence":92,"status":"execute backlog"}` returned 200 with no `err`/`gate` and the fresh GET read `execute backlog`.
- `gh pr review --request-changes` works with the <ci-account> token from `git credential fill` on a PR authored by `owner` (cannot approve own PRs, but can request changes on others').
- The author of PR #119 is the `owner` account, which agents also use on this repo (PRs #116-#118 the same days). I did not close it myself (not clearly our own account; the task text said failed review goes back to to-do) and wrote "close, do not repair" as the first instruction instead.

## Reuse
For any "merge develop into old branch" PR, run the diff-stat sanity check before reading code. Related: [[taskmanager-6066-board3-review-wordless-redispatch-own-account-redundant-pr-close-and-accept-obsolete-first-pass]], [[taskmanager-5972-board3-review-lane-agent-moves-review-ready-lands-testing-backlog-todo-template-reaches-review-dispatch]].


## Update 2026-10-20 (execute re-dispatch, same task)
The failed-review move to `execute backlog` re-fires as an implementation dispatch ("Automatic fire retry"). With a verdict of "close, do not repair" there is nothing to build: re-verify the live PR state, check the original branch's content against develop by function list (not by ancestry: the squash-merged commits stay unreachable), then park in `execute input` (comment first with the `**What I need from you:**` line, PUT status, then `assignees add [3]` since the agent gets unassigned). No score write. Verify-only worktree removed. Execute lane transitions on board 3: backlog -> [blocked, execute input, execute approval, execute ready].
