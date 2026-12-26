# Testing a closed no-op PR on board 3: test develop, verify live through the trigger log

Task 6063 (feat/5524 auto backoff retry for fallback executor fires) reached `testing backlog` after the reviewer closed PR #575 (a +5/-5 record move) because the feature had already shipped in PR #455 / PR #451. The tester still gets the "How to test" dispatch.

## What worked
- Test the code that holds the feature: a detached worktree at `origin/develop`, `dotnet build --no-incremental` (about 95 s), then the targeted retry / skip / trigger-log tests (19 pass).
- Prove the live build has the feature without a deploy: `GET /api/version` returns the running sha; `git merge-base --is-ancestor <PR merge commit> <live sha>` for each PR.
- Verify live behaviour read-only: `GET /api/boards/3/trigger-log?limit=1000` (capped at 500 rows) exposes `attempt`, `retryOfLogId`, `resolvedByLogId`, `outcome`, `triggerId`, `handlerRunId`. From it: backoff gaps per attempt (1 / 5 / 15 / 60 min plus up to 20% jitter and the 60 s sweep), max attempt 5, every retry parent is `refused_capacity` or 5xx, `skipped` rows never retried, retry rows all TriggerId 0 with no handler run. Exhausted tasks carry the `[AUTOMATION] ... failed 5 times` comment (`GET /api/v2/task/{id}/comment`).

## Traps
- The full API suite takes 5-12 min and `| tail` loses the failed names. Run it in the background with `--logger "trx;LogFileName=..."` and stdout to a task-stamped file, then wait with an `until grep -q done file; do sleep 10; done` loop (a bare foreground `sleep` is blocked, a loop is not).
- Red baseline on develop e3cabdb6: 45 of 3157 fail, deterministic across two runs: SprintLifecycle 11, TerminalWorkflow 8, SprintManagement 6, PlanBlockedLane 4, TestingAcceptanceSeparation 4, plus singles in deploy-gate, workflow-zone, epics, execution-lane, timebox, board-mode. None touch the retry code. `AutoTestDispatchApiTests.AnOrdinaryAutomatedLane_stillGetsTheGenericWebhook` fails because its lane has no automation instructions and PR #451 now skips those (stale test, not a retry regression).
- Route: from `testing backlog` the agent moves are `execute backlog` (fail) and `testing ready` (pass). One PUT with `test_confidence`, `test_confidence_reason` and `status: testing ready` returned 200 and the task landed in `deploy backlog` (that lane is not automated, so no handler fires).

Related: taskmanager-6140-board3-testing-lane-agent-moves-testing-ready-lands-deploy-backlog-tester-kit-for-deploy-scripts, taskmanager-6068-board3-review-redispatch-bare-approved-close-redundant-pr-exit-accept-obsolete-not-review-ready.
