---
title: TaskManager 5438 (plan blocked lane) testing-lane re-test - banner reason drifts to the mover's newest comment, the 4 reds are the 6102 fixture, and the dispatch was overtaken within 2 minutes
source: JengoWork task 5438 (board 3), TESTING dispatch 2026-10-20 (agent-e77475); change = <github-org>/taskmanager PR #367, merge 423ac05, tested on develop 60e61237
type: pattern
date_integrated: 2026-10-20
tags: [taskmanager, testing-lane, plan-blocked, scratch-instance, playwright, overtaken-dispatch, reason-drift, 6102]
relevance_to_jengo: A tester can skip a wasted hour by reading the task's activity log first, can reuse a scratch recipe that does not disturb a running dotnet test, and inherits one confirmed product bug (task 6103) plus the explanation of four red tests (task 6102).
---

# Result

test_confidence 74 (stored was 70, a below-threshold value a human had already approved). No status change: the task was already back in acceptance. One comment (30680) and one new bug task (6103, reason drift). Upstream scores 88 / 80 / 74 / 70.

Evidence: develop 60e61237 builds clean; `PlanBlock` API tests 22/26 (4 reds = task 6102); full API suite 3112/3157 (45 red in 14 other classes, none about this lane); frontend tsc clean, 10/10 plan blocked UI tests; scratch instance + real Chromium + HTTP probes all pass except the drift below; live board 3 read-only: lane id 1683 present (laneType blocked, Plan phase+stage, laneKind ready, executionMode waiting, only exit "unblocked" -> plan backlog), live v748 contains 423ac05, `GET /api/items/{id}/plan-block` answers JSON.

# Findings worth keeping

1. **Reason drift (product bug, task 6103).** `PlanBlock.ReasonAsync` takes the mover's newest comment since the task entered the PREVIOUS lane and has no upper bound at the entry time, although its comment and the `Info` record say "as written when it entered the lane". Park after "Waiting on legal", then the same person writes "any update?" -> `GET /api/items/{id}/plan-block` and the banner now show "any update?". A `reason` on the move body is NOT a substitute: `POST /api/items/{id}/move` with `reason` but no comment answers 422 comment gate ("Comment required"), so the explanation comment is the only reason source. Fix = one predicate `CreatedUtc <= entry.OccurredAtUtc`.
2. **The 4 red PlanBlockedLaneApiTests are the fixture, not the lane** (task 6102). Proof in 4 requests on a scratch board with an active sprint: confidence 50 lands in `todo` both for planned->todo and for planned->plan blocked->todo; confidence 90 lands in `deployment` for both (the 5453 condition advance chain carries the task). Same shape as [[taskmanager-6069-execute-pr581-waiting-lane-tests-fixed-on-open-pr-5453-fixture-threshold-review-backlog]].
3. **Lane graph differs per board.** A new default-template board lets plan blocked go to planned / todo / prioritization input (todo is still guarded: no sprint = 422 sprint_required). Live board 3 only has plan blocked -> plan backlog. Not wrong, but a tester must not assume one from the other.
4. **Overtaken dispatch.** `GET /api/items/{id}/activity` (JSON on the host; `/api/items/{id}` itself is the SPA html) showed: acceptance -> testing backlog 15:40:35, Jengo assigned 15:41:46, testing backlog -> testing ready 15:42:03, deploy backlog -> deployed 15:42:37, so by the time the tester had read the task it was back in acceptance (all by the owner's "ChatGPT connector" key; the ready lane auto-advanced through deploy). Read the activity log FIRST: it tells whether the lane you were dispatched to still holds the task. Routing rules in the lane text come from `AutoTestLane.DefaultInstructions`: pass with every score at or above the threshold -> acceptance; pass with lower confidence -> stay in testing with a comment; clear failure -> todo. When overtaken: change no status, post one comment, say so (see [[taskmanager-5806-wf2-dispatch-testing-pass-overtaken-by-coordinator-acceptance-outcome-409-host-200mb-free]]). A changed test_confidence under the threshold on an acceptance task can set an advance hold (no backward edge, human approves); say so in the comment.

# Scratch recipe variant (frontend build must not touch a running `dotnet test`)

- `npx vite build --outDir C:/temp/<id>/dist --emptyOutDir` (writes nowhere near TaskManager.Api/wwwroot), copy `TaskManager.Api/bin/Debug/net10.0/.` to `C:/temp/<id>/run`, replace its wwwroot with the dist, start with cwd = run dir (`dotnet TaskManager.Api.dll`, content root = cwd; `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS`, `ConnectionStrings__Default=Data Source=...`). Version endpoint then answers null sha/null version (no git), harmless.
- Port check before starting: another session's scratch server (test-6069) held 5871; my instance died silently on bind and `/api/version` still answered, from THEIR server. Verify `Get-NetTCPConnection -LocalPort <p> -State Listen` OwningProcess equals your PID, and stop only a PID whose command line is your dll.
- Playwright: after a move out of a lane the task panel jumps to the neighbouring task of that lane ("planned 2 of 2"), so read the banner by navigating straight to `/board/<pub>/task/<taskPub>`. The "Comment required" dialog only appears if the mover has no comment since entering the previous lane; a DB-reset retry shows no dialog. `GET /api/auth/login` with `max_redirects=0` signs the Development dev user in on the Playwright request context, so API and page share the cookie.
- Seeding a scored planned task on the scratch DB: create in draft via `POST /api/items`, then `UPDATE WorkItems SET SwimlaneId=<planned>, Value=5, Effort=3, Urgency=2, IntentConfidence=90, ImplementationConfidence=<c>, ReviewConfidence=<c>, QuotedCost=100, Description='x'`.

# Connections
[[taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707]], [[taskmanager-5594-sprint-label-testing-lane-pass-live-sha-predates-fix-task-detail-sprint-row-plan-lane-only-inline-edit-swaps-row-markup]], [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]].
