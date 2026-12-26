---
title: TaskManager 6073 testing-lane pass - merged rework PR #625 verified in a local real instance; live board 3 no longer has the lane the PR's script needs; where the testing-lane routing rules live
source: JengoWork task 6073 (board 3, PR #625 squash-merged as d4c9a27), testing dispatch 2026-10-21
type: pattern
date_integrated: 2026-10-21
tags: [taskmanager, testing-lane, test-confidence, live-shape-drift, post-deploy-script, local-real-instance, human-view, schedule-backlog]
relevance_to_jengo: a tester that only runs the PR's own tests would have passed this at 90+; the one thing that mattered (the live board no longer matches the PR's premise) only shows up by reading the live shape read-only, and the routing rules a tester must follow are not in the dispatch text.
---

# 1. Where the testing-lane routing rules actually live

The dispatch text on board 3 is the older AutoTestLane default ("... route the task exactly as your testing-lane rules say; do not pick a different destination"). The rules it points at are in two places, not in the task:

- `jengo-agi/Services/AgentCoordinator.cs` `BuildTestingTaskPrompt` (task 5005): (A) clear reproducible failure -> `todo`; (B) tests passed AND intent/implementation/review/test confidence all >= board threshold (80) -> set test_confidence FIRST, then `acceptance`; (C) passed but a score is below threshold, or it could not be fully exercised -> set test_confidence, DO NOT change status (stay in testing). Upstream scores are never overridable by the tester. A score below the threshold is also what prevents automatic re-dispatch.
- `taskmanager/TaskManager.Api/Services/AutoTestLane.cs`: `DefaultInstructions` (newer text adds the `POST /api/items/{id}/testing/outcome` pass/fail/flaky report) and `SupersededDefaults` (the two older texts boards stored verbatim; the dispatch text seen on 6073 is the second one, so no outcome report was asked for).

Practical: PUT `{"test_confidence": N}` alone (no status key) is the "stay in testing" move; the GET after it still shows `testing backlog`.

# 2. Live shape drift: read it before trusting a post-deploy script

PR #625 (the rework of a reverted PR) shipped `scripts/configure_board3_schedule_handover.py`, written against board 3 as it was: lanes named `prioritized` and `schedule backlog`. By the time of the test, live board 3 had been restructured into per-phase lanes (`prioritize backlog / input / approval / ready`, `schedule backlog / input / approval / ready`, ...); `schedule backlog` was already typed backlog/Schedule and Automated, and there was no `prioritized` lane. The script's DRY-RUN (the default, GETs only) against live printed `ERROR: the board needs both a 'prioritized' and a 'schedule backlog' lane` and exited 1 with nothing changed - a safe, read-only proof that the "run the script after deploy" step in the review comment could never happen.

- `GET <internal-url>` -> `{"version":"762","sha":"4a60e943..."}` names exactly which commit is live (here the revert commit, so the PR was not deployed). The footer of a locally built frontend shows `v763 d4c9a27` the same way.
- `GET /api/boards/3/swimlanes` with the vault key gives the live typing/automation/defaultTransitions read-only.
- A task description written for the original PR can be stale for the rework: 6073's text still described changes to `ReadyLaneAutoAdvanceService`, but the merged commit left that file alone (its PhaseName fallback was already on develop). `git show --stat <merge sha>` is the source of truth for what shipped.

Consequence for routing: all tests green, but the real environment could not be exercised and the PR's own live step was moot -> test_confidence 72 (< 80), rule C, task stays in testing with a comment naming the three human checks.

# 3. Local real-instance recipe for TaskManager (no deploy possible)

- Build clean in a detached worktree (`git worktree add --detach <path> <sha>`, `dotnet build --no-incremental`); remove only your own worktrees afterwards.
- Run `dotnet bin/Debug/net10.0/TaskManager.Api.dll` from the `TaskManager.Api` dir with `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<free port>`, `ConnectionStrings__Default="Data Source=C:/temp/<task>.db"`, and **`JengoAgi__BaseUrl=http://<ip-address>:1`** (the default is `http://localhost:8199`, the live coordinator on this host; with an empty ApiKey it idles, but point it away anyway).
- Auth: `GET /api/auth/login` sets a cookie for the dev user, who is NOT admin (`POST /api/apikeys` -> 403; renaming a lane to a comment-gated name such as `plan blocked` -> "requires an admin override"). For an admin-equivalent caller insert one row into the throwaway SQLite: `ApiKeys(UserId, CreatedByUserId, Name, TokenHash = SHA256(token) upper-hex, Prefix, CreatedUtc)` and send `Authorization: tm_...`. Scripts that only send an Authorization header (like the board-3 script) need that key.
- Frontend: `npm ci && npm run build` writes to `TaskManager.Api/wwwroot`; restart the API afterwards (the static root is fixed at startup).
- API shapes that cost a retry: no `GET /api/items/{id}` (use `GET /api/boards/{id}/items`); human view is `columns.{input,approval,acceptance}` arrays plus `jengoWorking.count`; moving from schedule backlog toward refinement-named lanes answers 422 "a back-step needs a reason" (existing gate).
- Stop only your own server: `Get-NetTCPConnection -LocalPort <port> -State Listen` -> owning PID -> `Stop-Process -Id`.
- Run the full suite as `dotnet test ... > log 2>&1` with `run_in_background` (no `nohup`), poll for `^(Passed|Failed)!`, and diff failing names against a baseline worktree of the parent commit: 3121/45 vs 3113/45, identical 45, +8 new tests.

# 4. What the PR actually does on the live shape (replicated locally)

On a replica of the live lane shape the hop `prioritize ready -> schedule backlog` works on both move routes (it is the already-shipped PhaseName/lane-type route, not this PR). This PR's observable effects there are: the Backlog+Schedule human-view rule (a `schedule backlog` task is a "schedule" card while the lane is human-mode, and leaves the human columns once the lane is Automated - which live `schedule backlog` already is) and the scheduling fence (name-based, written only for lane names that exist). Both coexist with the Blocked-lane rule (`plan blocked` -> input/blocked card).

# Reuse

- Testing dispatch: read the routing rules from the AGI prompt, not the task text; verify upstream scores before choosing acceptance; state the human checks in the one comment.
- Any PR that ships a "run after deploy" board script: dry-run it against live (read-only) during testing; a mismatch with the live shape is a finding even when every test is green.
- Related: [[jengo-calendar-5684-testing-lane-verify-hold-stays-after-score-raise-hybrid-real-backend-harness-stale-toast]], [[taskmanager-6073-reverted-merge-rework-revert-the-revert-drop-ride-along-duplicates-baseline-diff-red-develop]].
