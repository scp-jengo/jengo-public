# Board 3 ready-lane cascade can push a never-implemented task to acceptance in 4 seconds (task 6160)

**Date:** 2026-10-21. **Board:** Jengo Work (Task Manager), board 3. **Repo of the task:** <github-org>/jengo-live-meeting.

## What happened

Task 6160 ("Attendance lookup must not depend on the display name matching the IAM name") was dispatched to the testing lane as `review ready -> testing backlog`, "moved by Ready lane auto-advance". The task had a full spec (refined 2026-10-20) and a quote, but no implementation at all:

- no PR, no branch, no commit mentioning it (`gh pr list --state all`, `git log --all --grep`, `git branch -r`), no linked refs on the task;
- develop (86e81d5) had zero hits for `attendance.json` / `identities` in server.js and lib/, and `test/attendance-ws-join.test.js` existed on no ref.

The activity log showed one automated second (2026-10-21 21:10:05-09) that wrote `intent 75->80, review -, ->80, test -, ->80` and then moved the task `plan ready -> execute ready -> review ready -> testing ready -> deployed`. By the time the tester looked, `get_available_actions` said `current_status: acceptance`.

So the pipeline stamped review_confidence and test_confidence 80 and walked the card all the way to acceptance with no implementer session in between. The dispatch text ("testing backlog", "How to test") reads as if a change exists.

## Same family as earlier runs

- 6041: PR #551 still open and conflicting, not deployed, yet review ready -> testing ready -> deployed -> acceptance in ~30 s.
- 5996: test_confidence 82 pre-set by a session that ran no browser test; card auto-advanced to acceptance.
- 6150: dispatched into `testing backlog` with the TODO template.

6160 is the extreme case: no PR at all.

## How a tester handles it (what worked)

1. Do not trust the lane name. Before any build, prove a change exists: `gh pr list --state all`, `git branch -r | grep`, `git log --all --grep <id>`, and grep develop for the symbols the spec names (use the <ci-account> token from `git credential fill`, never print it).
2. Read `get_task_activity`: a same-second burst of "moved" events by Jengo with no commented/PR event in between is the signature.
3. If nothing exists: do not run a build for show. Overwrite the pre-stamped `test_confidence` with an honest low value (5 here, "80% -> 5%", say it is pipeline-stamped), leave review_confidence and intent_confidence alone (not the tester's fields), and post ONE comment through `invoke_action execute` (target lane 37, `execute backlog`) with the comment inside the call. Re-fetch status, scores and comments afterwards.
4. Flag spec conflicts the implementer will hit. Here a refinement comment proposed `req.session.personId` read at the WebSocket upgrade, while the description says not to use the cookie's personId and develop has no express-session (session = signed `jm_session` cookie, `verifySession`, server.js:160-177).

## Open for the owner

The ready-lane auto-advance should not move a task that has no PR / merged_in_version past `execute ready`. Until it is fixed, every task that sits in `plan ready` with scores set is at risk of reaching acceptance unimplemented. The task also still sits in sprint "Bug Fixes - Data & API" (sprint_plan_lock blocks back-steps other than execute).

Related: taskmanager 6041 / 5996 tester runs, jengo-live-meeting 6150 testing-lane fail.
