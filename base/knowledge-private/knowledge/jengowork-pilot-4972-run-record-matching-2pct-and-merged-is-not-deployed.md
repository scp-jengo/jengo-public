# JengoWork pilot 4972: "exclude agent sessions via run records" matches 2%; "merged" is not "deployed"

Date: 2026-10-20. Task 4972 (autonomous-team pilot on Jengo Work, board 3), kickoff session.

## Finding 1 - the agent-under-the owner's-key matching rule cannot work on the baseline
- Work stores every action made with the owner's key as the owner, including agent sessions. The pilot judging rule says: match his actions to Jengo's run records (same task, time window) and exclude the matches.
- Tested on board 3, 2026-10-06..20: 71 of 3,533 actions match = 2.0%.
- Why: `GET /api/worklog/agent-runs` holds 25 records in total, earliest 2026-10-05, ALL still `outcome=running` (never closed, so the window is a guess); `GET /api/boards/3/handler-runs` holds 50 runs, earliest 2026-10-19. The history before that has no run record at all.
- A usable proxy came from timing alone: 64.2% of his actions fall in minutes with 5+ actions on his key, 72.0% come within 10 s of the previous one. The remainder (35.8%) still contains agent-written comments, so it is an upper bound, not a measurement. Comment text is available in the analytics `detail` field (long/structured = agent style).
- The clean fix is identity, not matching: agent sessions on the board use Jengo's own agent identity, so the key tells you who acted. That is a credentials decision, so it goes to the owner (option A in the charter).

How to apply: before promising a "match agents to run records" rule in any attribution or audit design, run it on the baseline period first and state the match rate. Check run-record coverage start date and whether records are closed.

## Finding 2 - "merged to develop" and "/api/version" do not tell you what is deployed
- `/api/version` returned 748 / develop HEAD, yet the escalation routes (PR #430, merged v747) answered with the SPA HTML (200 text/html = route not registered). The My attention page (PR #431, v743) WAS live.
- The release line is `main`: the build agent (`C:\buildagents\taskmanager\build-status.json`, `lastRun.release`) showed deployedBranchVersion 736, developVersion 748, developAwaitingRelease 12, outcome tests-failed (39 failing). Live was evidently built from an in-between develop commit; ancestry against origin/main did not explain it either.
- Reliable checks, in order: (1) probe the specific API route and look at content-type (JSON vs HTML), (2) grep the live JS bundle for a string only the new feature has, (3) `git merge-base --is-ancestor <merge-sha> origin/main` for the release line, (4) build-status.json release block.

## Related
- Fleet-wide `agiNotReporting` ("jengo-agi returned HTTP 401"): 33 boards show it while board 3 handler runs keep dispatching - it is a failing monitor probe, not a dead agent loop. Do not read the banner as "agents are down".
- Handler outcome 404 / no correlation id for the session: task 5958 (known gap).
- Pilot design notes: charter v2 comment on task 4972 (comment 30184).
