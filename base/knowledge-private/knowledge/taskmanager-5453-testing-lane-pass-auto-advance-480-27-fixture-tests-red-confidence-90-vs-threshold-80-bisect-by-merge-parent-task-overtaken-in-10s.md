---
title: TaskManager 5453 (condition-based auto-advance) testing lane - feature PASS, but the #480 merge turned 27 fixture-seeded tests red (confidence 90 vs threshold 80), and the task was moved on 10 s after the tester was dispatched
source: JengoWork task 5453 (board 3), TESTING dispatch 2026-10-20 (agent-3362d5); change = <github-org>/taskmanager PR #480, squash 970b4efa, live v748 (73fd6199)
type: pattern
date_integrated: 2026-10-20
tags: [taskmanager, testing-lane, auto-advance, condition-based-auto-advance, red-tests, stale-fixtures, bisect, scratch-instance, overtaken-tester, no-how-to-test]
relevance_to_jengo: A forward-skipping hook in TransitionEventService silently re-routes every seeded test task whose stage confidence is >= the threshold; the three-commit bisect below attributes red tests to the right PR in about 10 minutes, and the activity/handler-run endpoints show when a tester dispatch has been overtaken.
---

# Result

Feature PASS, test_confidence 80 (left as it was: the value was already 80, set by a human). Develop head 60e61237 (contains live v748): build 0 errors, `ConditionBasedAutoAdvance` tests 7/7, full backend suite 3112/3157. Scratch instance of the same build, 9/9 HTTP checks: a task re-entering `todo` with implementation_confidence 90 -> `review` (comment `[AUTO-ADVANCE] conditions already met entering 'todo': implementation_confidence 90 >= threshold 80 ...`, actor System), `review` + review_confidence 90 -> `deployment`, `testing` + test_confidence 90 -> `acceptance`; score 50 or null stays; back-step review -> todo stays (task 5459 guard); entering `blocked` is never auto-exited; test_confidence 40 in `testing` stays.

The merged version (#480) is score-based and covers Execute/Review/Testing lanes only (task 5819 narrowed it: Prioritize/Refine intent_confidence is NOT a skip signal). PR #476 (gate-cascade version with a `LaneAutoAdvance:Enabled` switch) stayed open and is now CONFLICTING; the merged version has no kill switch.

# Finding 1 - a new forward-skipping hook makes every high-score fixture chain forward

`ConditionBasedAutoAdvance` runs in `TransitionEventService.RecordCoreAsync` before `FireTriggersAsync`. The shared test fixtures (`TestItems.SeedAsync` / `CreateItemAsync` paths) seed stage confidences of 90, above the default threshold 80, so after #480 a task a test moves `planned -> todo` goes on to `review` and `deployment`. Signature in the red tests: "Expected lane id N, Actual N+4" (or a tuple `(sprintId, laneId)` with the lane 4 ids further), i.e. the task is further along than the test expects.

Attribution recipe (three runs of ONLY the failing classes, each ~3 min):
1. at `<merge>^1` (parent): 357/357 pass -> the reds are new.
2. at the merge commit itself: 32 red -> these are #480's (PlanBlockedLane 4, Sprint* 18, ExecutionLaneGuardrails 2, WaitingLane 2, others).
3. at develop head: 45 red; 27 are the same as step 2 (still unfixed), 5 were fixed since (#581 fixed the Waiting-lane pair), 18 are new reds from later commits (deploy-verified gate / terminal workflow / testing-acceptance separation - unrelated to 5453).
Mechanism check: add one `Console.Error.WriteLine($"DIAG task={item.Id} to={toLane.Name} stage={stage} score={score} thr={threshold} target={target?.Name}")` before the final `return target;` in the evaluator IN THE SCRATCH WORKTREE, rebuild, run one failing test with `--logger "console;verbosity=detailed"`, grep `DIAG`: it printed `to=todo stage=execute score=90 thr=80 target=review` then `to=review ... target=deployment`. Revert with `git checkout -- .`; never commit it.

Tickets: only the 4 PlanBlockedLane tests have one (Fix 4 stale PlanBlockedLaneApiTests, 6102). The ~19 Sprint*/guardrail reds had none that I could find. Fix pattern = the one in #581: seed the fixture with a score below the board threshold (or assert the chained lane).

# Finding 2 - the tester was overtaken within 10 seconds

Dispatch fired at 16:03:28 (trigger-log row: 202 dispatched, executionId = this agent). Three seconds later the ChatGPT-connector key (attributed to the owner) moved the task `testing backlog -> testing ready`; "Ready lane auto-advance" then queued `deploy backlog` (handler run 177, status `superseded`, "task moved to 'deployed' by the owner without a handler outcome"); the task ended in `acceptance` at 16:03:37. So the dispatch landed on a task that no longer sat in the lane. Same shape as [[taskmanager-5806-wf2-dispatch-testing-pass-overtaken-by-coordinator-acceptance-outcome-409-host-200mb-free]].
Where to see it: `GET /api/items/{id}/activity` (lane names, actor, `channel`, `viaApiKey`), `GET /api/items/{id}/handler-runs`, `GET /api/boards/{b}/trigger-log?taskId={id}`; `GET /api/tasks/{id}` gives the real `swimlaneName`. `POST /api/items/{id}/testing/outcome` answers 409 for a task outside an auto-tested lane (`TestingAcceptanceController.ReportOutcome`), so do not call it; do not overwrite a human-set test_confidence; one evidence comment, no status move.

# Finding 3 - scratch instance recipe that worked first time (about 25 min total)

- Build once: `dotnet build TaskManager.Api.Tests -c Debug` in a detached worktree of origin/develop (~1 min), run the built `TaskManager.Api.dll` from `TaskManager.Api.Tests/bin/Debug/net10.0`: `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:5953 "ConnectionStrings__Default=Data Source=<db>"`, `Logging__LogLevel__Default=Warning`. Start with `Start-Process -PassThru` to get the PID; stop via `Get-NetTCPConnection -LocalPort 5953 -State Listen` -> OwningProcess, check its command line, `Stop-Process`.
- Dev login: `GET /api/auth/login` -> 302 plus a cookie (use `http.cookiejar` and a no-redirect handler). That human can `POST /api/boards {"name":..}` (default template, 25 lanes; `todo`, `review`, `testing`, `prioritization backlog`, `quotation backlog` are `Automated`).
- `POST /api/items` past `draft` is a 422 `scores` gate. Create in `draft`, then in the scratch sqlite `UPDATE WorkItems SET SwimlaneId=?, Value=2, Effort=2, Urgency=2, QuotedCost=10, ExecutionReleased=1, IntentConfidence=.., ImplementationConfidence=.., ReviewConfidence=.., TestConfidence=..`, then `POST /api/v2/task/{id}/comment` (the comment gate) and `POST /api/items/{id}/move {"swimlaneId":..,"position":999999.0}`. Read the result straight from the sqlite (`WorkItems` join `Swimlanes`, `TaskComments LIKE '[AUTO-ADVANCE]%'`).
- Live evidence search: there is no board-wide activity route (`/api/boards/3/activity` answers SPA html 200). Take the 100 most recent tasks from `/api/v2/list/3/task?order_by=updated&reverse=true`, fetch each `/api/items/{id}/activity` (6 threads) and grep `auto-advance`. Found one real production hit (System actor, 2026-10-18, the prioritization-backlog case that task 5819 later removed).

# Connections
[[taskmanager-5806-wf2-dispatch-testing-pass-overtaken-by-coordinator-acceptance-outcome-409-host-200mb-free]] (overtaken tester), [[taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707]] (scratch-instance recipe, same API shapes), [[taskmanager-5846-waiting-lane-resume-tests-red-condition-auto-advance-5453-carries-seeded-task-on-triaged-v3-e2-u5]] (the Waiting-lane half of the same fixture problem).
