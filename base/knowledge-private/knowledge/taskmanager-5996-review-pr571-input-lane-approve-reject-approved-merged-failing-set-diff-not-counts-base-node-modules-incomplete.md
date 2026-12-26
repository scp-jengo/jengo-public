---
title: TaskManager 5996 review - PR #571 (Approve/Reject on input lanes) approved and merged; compare suites by failing set, not counts; base checkout node_modules is incomplete
source: JengoWork task 5996 review dispatch (board 3, execute ready -> review backlog), PR #571 <github-org>/taskmanager, 2026-10-21
type: pattern
date_integrated: 2026-10-21
tags: [taskmanager, review, board3, vitest, node_modules, scratch-instance, own-account-pr]
relevance_to_jengo: A fresh-context reviewer of a TaskManager frontend PR can reproduce the author's verification in ~15 minutes; two traps (suite counts that drift, a junction onto an incomplete node_modules) make a healthy PR look broken or a broken one look healthy.
---

# Review of PR #571 (task 5996): what was checked and what bit

The execute pass ([[taskmanager-5996-input-lane-approve-reject-pr571-failed-lane-list-fetch-is-the-intermittent-header-playwright-route-misses-service-worker-ready-cascade-stopped-at-impl-72]]) left the task at `review backlog` with PR #571 ready and MERGEABLE. The review dispatch arrived through the TODO template again (transition `execute ready -> review backlog`, description = the review role text), see [[taskmanager-5972-board3-review-lane-agent-moves-review-ready-lands-testing-backlog-todo-template-reaches-review-dispatch]].

## What the review did
1. Detached worktree at `origin/pr-571` (fetch `+refs/pull/571/head`), a second one at `origin/develop` for the baseline.
2. Read the production diff against the lane rules: `humanLaneKindOf` is authoritative for TYPED lanes (only `human-input` / `human-approval`), so the rewrite from `laneType === 'human-input' || (!laneType && kind === 'input')` to `humanKind === 'input'` is not a behaviour change for typed lanes.
3. Read the server for a comment-triggered auto-move on an input lane (grep `approve`, `answered`, `IsInputLane`, `WaitingLane`): none. So "post comment, then move" cannot double-move. The comment gate (`VerifyGateService.HasQualifyingCommentAsync`) wants the actor's own comment after entering the lane, no minimum length, so "Approved." qualifies.
4. Read the LIVE board 3 lane list (read-only, vault agent key): every `X input` lane is typed `human-input` with exactly one allowed transition, its own backlog. `inputLaneResumeTarget` therefore resolves on the real board, not only on the author's mirror.
5. Ran the author's `scripts/verify-5996-input-lane-approve-reject.py` myself on my own scratch instance: `npm run build` (writes `TaskManager.Api/wwwroot`) -> `dotnet build -c Debug --no-incremental` (12 s) -> `Start-Process dotnet bin\Debug\net10.0\TaskManager.Api.dll` with `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=C:/temp/<id>/scratch.db`, own port, PID written to a file, `PLAYWRIGHT_BROWSERS_PATH=C:/ms-playwright`. 18/18. Killed only that PID after reading its CommandLine.
6. Own-account PR (author <github-org>): `gh pr comment --body-file` for the verdict, then `gh pr merge --squash --delete-branch --subject ... --body ...` with the Jengo-Task/Jengo-Run trailers in the squash body (80d7e10b). Task: comment, `PUT {"review_confidence":82,"status":"review ready"}` -> `testing backlog` (fresh GET confirmed).

## Traps
- **Compare the failing SET, not the counts.** The author quoted 1304/94 (PR) vs 1284/95 (develop); I measured 1304/91 vs 1285/91 on the same commits. Counts move with timing-sensitive tests. Run both suites in parallel (`npx vitest run --reporter=json --outputFile=<file>`), collect `(file, fullName)` of every `failed` assertion and diff the sets: identical 91 reds, 0 only on the PR. Write the comparison script with the Write tool (a Bash heredoc halves backslashes in `replace('\\','/')`; use `chr(92)`).
- **`tsc -b` answering with hundreds of TS2307 (react-i18next, lucide-react, framer-motion) is an incomplete `node_modules`, not a PR defect.** `C:\projects\taskmanager\frontend\node_modules` (the base checkout) has vitest but not those packages; a task worktree's real `node_modules` (e.g. `C:\projects\taskmanager-5996\frontend\node_modules`) is complete. `Test-Path <nm>\react-i18next` before trusting any compile result. Junction with `cmd /c mklink /J`, remove with `cmd /c rmdir` BEFORE `git worktree remove --force`.
- Three TaskDetailPanel "quick lane actions (task 5440)" tests are red on pristine develop too (row not found on an untyped waiting lane); do not charge them to the PR.

## Reuse
Review of a frontend lane-UI PR: (a) read the live lane/transition data the UI keys on, read-only; (b) failing-set diff of the full suite; (c) the author's browser script on a self-built scratch instance, then look at the screenshots; (d) check the server for a competing auto-move before accepting "comment then move". Related: [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]], [[taskmanager-5996-testing-fail-pr669-fixes-untyped-lanes-board3-is-typed-input-lane-still-no-approve-reject-pipeline-autoadvanced-to-acceptance]].
