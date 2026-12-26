---
title: Meet GET /api/attendance (6150, PR #118) - testing lane FAIL on live data - the IAM sign-in never links person.iam_subject, so the endpoint always answers empty; board 3 has no 'todo' status
source: JengoWork task 6150 (board 3), testing-backlog dispatch 2026-10-20 (agent-63da65); code = <github-org>/jengo-live-meeting PR #118, squash 65ab3a6; consumer = taskmanager MeetEvidenceAdapter (task 4824 / 5467)
type: pattern
date_integrated: 2026-10-20
tags: [jengo-live-meeting, testing-lane, iam, person-link, iam_subject, live-data-probe, board3, execute-backlog, libuv-teardown]
relevance_to_jengo: A feature can pass every test it ships with and still be unable to return data in production, because the test seeds the very link production never creates. Reading live data (counts only) found it in minutes; the board-3 failure route (no 'todo') is also recorded.
---

# Result

FAIL, test_confidence 35, routed `testing backlog` -> `execute backlog` (PUT 200, no `err`, fresh GET confirms; `human_acceptance` untouched). Evidence comment 30834. Upstream scores were 85 / 80 / 88.

Code itself is fine: 7/7 `attendance-api.test.js`; full suite twice = 858/863 both runs (only file-level libuv teardown crashes, a different file each run, all subtests green; pre-merge 21bc87d = 851/855, same class); 32 own scratch-server probes, 31 pass, the 32nd was a wrong assumption of mine (window edges, +02:00 and zone-less timestamps, 62-day cap, blank/overlong/injection subjects, key vs person, POST/DELETE refused, 500-row cap).

# The finding: tests seed the link, production never writes it

`attendanceBySubject` joins `person.iam_subject`. The ONLY writer is `personForSubject`, reached only through `personForProfile` <- `startSession` (local password, Google, Apple). The IAM (OIDC) callback in `server.js` builds the session cookie by hand and never calls it. Live Meet is IAM-only (`/api/auth/providers` = iam only, `password.available:false`).

Read-only counts on the live index (a read-only SQLite open works while the server runs; print aggregates only, never rows): 129 meetings, 27 people, **0 with iam_subject**, 69 attendance rows (all on meetings that have `started_at`, so the 73 undated meetings lose nothing). Live log: **82** `[auth] ingelogd` (IAM) lines, 0 `[auth] signed in` (the person-linking path). So the Worklog connector (sends the user's IAM subject) gets `meetings: []` for everyone until the callback links people.

`test/attendance-api.test.js` does `UPDATE person SET iam_subject = ...` directly, with the comment "linking happens when they sign in" - true for three providers, false for the one that runs in production.

# How to catch it next time
1. For a read feature keyed on a column, find who WRITES that column (`grep -rn <column>` outside tests) and check that writer is on the production path. A test that seeds the column by raw SQL proves the read, not the write.
2. Cheap live probe: aggregate counts of the key column on the real index/DB (no content), plus the number of real sign-ins in the log. 0 linked vs 82 sign-ins is conclusive without an authenticated call.
3. An unauthenticated probe cannot prove a route exists on this host: an unknown `/api/...` path answers 401 exactly like the real one. Prove existence with a scratch instance of the same code, and prove deployment by comparing file bytes + the process start time against the file mtimes (`C:\meeting` files written 20:23-20:24, process 20:24:52).
4. Fix (not done by the tester): call `personForProfile({subject: sub, provider:'iam', email, name})` in the IAM callback like `startSession` does, keep `personId` in the session, test through that path. People link on their next sign-in; sessions last 8 h.

# Board-3 testing-lane facts (each cost a round)
- The lane text ("route exactly as your testing-lane rules say") is injected into the task Description; this dispatch ran the TODO prompt template, not `BuildTestingTaskPrompt`. The tester prompt's LIVE-STATUS GUARD ("exit silently unless status is `testing`") does not fit board 3, where the status is `testing backlog`; its failure route `todo` does not exist: `PUT status todo` = HTTP 400 `status 'todo' does not exist on this list` (plain text body, not JSON - parse before trusting).
- `execute backlog` IS accepted by an agent from `testing backlog` (200, no `err`) and is the implement queue ("a failed review goes back to to-do"). Moving in queues an implementer handler.
- `GET /api/items/{id}/testing-status` showed `automatedTesting:false`, so `POST /api/items/{id}/testing/outcome` would answer 409 (not an auto-tested lane); the outcome call is record-only anyway.
- The lane has no input/blocked sibling (only `testing backlog` + `testing ready`); acceptance is `acceptance` (laneKind `testing`, human).
- A `[TESTING AGENT]` comment is authored by the agent account, so a later TODO-template session may not treat it as a human "testing failed after merge" verdict; the comment therefore states the needed follow-up (new small PR, merged code stays) in plain words.

# Hygiene
Two detached worktrees (develop + pre-merge baseline), `npm ci --ignore-scripts --no-audit --no-fund` in each (24 s), removed with `git worktree remove --force` afterwards; scratch servers killed through their own child handle; no leftover processes. The base clone's ` M package-lock.json` and `.jengo/` pre-dated the session and were left alone.

# Connections
[[jengo-live-meeting-pr-review-stale-base-node-modules-npm-ci-ignore-scripts-libuv-teardown-false-fails-6150]] (the review half of the same task), [[taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted]] (board-3 agent moves), [[review-lane-default-instructions-contradict-injected-tester-prompt-cross-repo-5024]] (lane instruction injected into the tester prompt), [[taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707]] (scratch-instance recipe, 3 live-staleness probes).
