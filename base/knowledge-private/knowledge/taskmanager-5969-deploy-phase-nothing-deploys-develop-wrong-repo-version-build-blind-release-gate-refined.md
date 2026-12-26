# TaskManager: why Deploy-phase tasks never ship by themselves (task 5969, 2026-10-21)

Refinement of "items in the deploy backlog are not automatically deployed (task manager board)". Read-only diagnosis against the live system; the code spec lives on JengoWork task 5969, the policy question on task 6212.

## What was true on 2026-10-21

- The build agent (`C:\buildagents\taskmanager`, scheduled task `TaskManagerScheduledDeploy`, hourly) deploys `main` only (`DEPLOY_BRANCH`, env `TASKMANAGER_DEPLOY_BRANCH`). Main moves only on a manual "Release develop to main" merge. Develop 826, main 756, live 822 (a manual `--deploy-ref origin/develop --skip-tests` run), 70 commits awaiting release.
- Two different stops on main, in order: 20-21 Oct the unit-test gate (39 failing, baseline reds); after the 21 Oct release 62697a11 the frontend build (`SprintsView.tsx(757,246) TS1117` duplicate `borderBottom`, entered develop with d37eb53f, fixed on develop by 3df6f9ac, still on main). `scripts/release-gate.py` runs the backend suite only, so it passed a tree that does not compile.
- Board 3 Deploy phase (id 19) has `configJson` null: no deploy target, no phase version URL, no handler instruction. It is a verification gate, not a deployer: `DeployVerificationService.RunOnceAsync` (every 5 min) compares live `/api/version` with `merged_in_version` through the board-level version URL.

## Three stacked faults on the stuck task (5848)

1. Wrong-repo merged-in version: `MergedVersionService.DiscoverPrAsync` orders a task's manual PR links by `CreatedUtc` desc across ANY owner/repo and takes the first merged one. 5848 links taskmanager#531 and jengo-agi#294; #294 won, so `merged_in_version` 798 was a jengo-agi commit count compared against the taskmanager counter (748 then, 822 now).
2. Give-up is terminal: after 24 h the sweep sets `DeployVerifyTimedOutUtc` and its query filters those rows out forever; only re-entering a deployment lane clears it (`OnLaneChangedAsync`). Live 822 >= 798 now, but nothing re-checks.
3. Score gate: a human moved busy -> deployment, so `review_confidence` is null and the confirmed move onward would be held (`VerifyGateService.CheckScores`, gate 3).

## Patterns worth reusing

- "Why did X not deploy automatically" on this stack: read `build-status.json` + `build-logs/agent-runs.log` first. The reason string per run ("tests-failed", "build-failed", "skipped-locked") and the `release` block (main vs develop build counters) answer it in one read.
- A release gate is only as good as what it compiles: backend-only gate + frontend-only compile error = promoted broken main. Order frontend first, it fails in about a minute.
- `merged_in_version` is a per-repo commit counter. Any task with PRs in two repos needs the board's own repo to win; check `GET /api/items/{id}/github/references` (MCP `get_task_github_refs` lists `manual_pull_requests`).
- A 404 from `report_handler_outcome` with "no handler run on this task has that correlation id" is still the 5958 gap; post the outcome as a `[Handler outcome - <lane>: completed]` comment and do not move the task.
- Sibling-overlap trap: task 6100 (auto-recover after give-up, default action "testing") would bypass the confirmed-live-version rule of task 4767; flagged on 6100.

Related: `taskmanager-6064-deploy-phase-handler-nothing-to-deploy-link-merged-pr-fills-merged-in-version.md`, task 5616 (release gate origin), task 5613 (staging + gated releases).
