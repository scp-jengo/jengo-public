---
title: jengo-live-meeting PR review - stale base node_modules, npm ci --ignore-scripts, and libuv teardown crashes that are not the PR's fault
source: JengoWork task 6150 (review of <github-org>/jengo-live-meeting PR #118), 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [jengo-live-meeting, review, node24, windows, better-sqlite3, worktree, taskmanager-board3]
relevance_to_jengo: Reviewing a jengo-live-meeting PR on this host gives misleading red tests unless the worktree gets its own install and the known Windows/Node 24 teardown crash is baselined against develop.
---

# jengo-live-meeting PR review on the dev host: three traps

## Core claims

1. The base clone `<jengo-root>-live-meeting` sits on `master` (a366dd3) with a STALE `node_modules` (no `ask-sdk-core`, which develop's `alexa/skill.js` requires). A junction from a review worktree to it makes `server.js` die at startup, so every test that spawns the server reports `Error: server did not start`. It looks like the PR broke something; it did not.
2. Fix: give the review worktree its own install with `npm ci --ignore-scripts --no-audit --no-fund` (about 2 min, 203 packages). Plain `npm ci` fails: better-sqlite3 13.0.3 runs `node-gyp rebuild` and that fails on Node 24.16. The package ships `prebuilds/win32-x64.node`, so skipping scripts is enough (`select sqlite_version()` returned 3.53.4). If you made a junction first, remove it with `cmd /c rmdir <junction>` - never a recursive delete, which would wipe the base clone's modules.
3. On Node 24.16 / Windows, test files that spawn `server.js` can crash at process teardown with `Assertion failed: !(handle->flags & UV_HANDLE_CLOSING), file src\win\async.c, line 94` AFTER all their subtests passed. The file is then listed under "failing tests" with every subtest green. Seen on `api-no-store`, `iam-only`, `past-meetings-tenant-isolation`; `api-no-store` and `iam-only` were re-run on a detached `origin/develop` worktree and fail identically, so it is not the PR.

## Reviewer routine that worked (task 6150)

- Detached worktree on the PR head (`git worktree add --detach <path> origin/<branch>`), `git merge-base HEAD origin/develop` equal to develop's tip proves the merge branch is current.
- Read the whole diff before trusting the PR body: the body called PR #118 "WIP/incomplete" but it held the DB function, the Express endpoint, the API-key READABLE allowlist entry and 7 tests - complete. A "rescued WIP" label is a prompt to check, not a verdict.
- Baseline every red file against develop before attributing it to the PR (copy `node_modules` into the develop worktree).
- `gh pr view --json statusCheckRollup` fails with the <ci-account> token ("Resource not accessible by personal access token"); leave that field out.
- The PR author was `owner`, so <github-org> could post a formal `gh pr review --approve` (own-account PRs cannot be approved). Merge: `gh pr merge N --squash --delete-branch --match-head-commit <sha>`; the match-head guard makes a push that lands mid-review fail loudly instead of merging unreviewed code.
- Board 3 review lane: `PUT {"review_confidence":88,"status":"review ready"}` -> 200, task already in `testing backlog`. The TODO-template prompt asks for `implementation_confidence`; in a review dispatch that field belongs to the implementer (it was 80), so set `review_confidence` and leave it alone.
- Remove both worktrees when done (`git worktree remove --force`); the real install inside them goes with them.

## Connections

- Board 3 lane moves: memory note `taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972`.
- Same "red test is environment, baseline it" lesson as the reused-worktree rebuild note (`feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first`).

## Actionable takeaways

- First command in a jengo-live-meeting review worktree: `npm ci --ignore-scripts`, then run the PR's own test file before the full suite.
- A file-level failure with all subtests green and the libuv assertion in the output is the Node 24 / Windows teardown crash; confirm on develop once, then note it in the review instead of requesting changes.
