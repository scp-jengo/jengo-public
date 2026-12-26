---
title: jengo-live-meeting - a testing-lane dispatch can arrive before the merge has deployed; deploy_update.py uploads first and restarts last, so prove "live" by manifest hash plus a new process start time (task 6150, round 2)
source: JengoWork board 3 task 6150, testing lane, PR #120 (c7edcc5), 2026-10-20
type: pattern
date_integrated: 2026-10-20
tags: [jengo-live-meeting, deploy, testing-lane, board3, verification, 6150]
relevance_to_jengo: a tester who finds "live still runs the old code" minutes after a merge may just be early; a tester who sees a fresh file mtime may be early the other way round. Both are cheap to settle.
---

# What happened

The second testing round of task 6150 was dispatched at 19:09:19Z, about 3 minutes after PR #120 (the IAM-callback person link) merged at 19:06:33Z. At that moment `C:\meeting\server.js` was still the PR #118 version (no `personForProfile({ subject: user.sub ... })`). The Deploy workflow (tests first, then `deploy_update.py`) landed the files at 19:10:46Z and the Meet process restarted at 19:12:22Z, roughly 6 minutes after the merge. The first round (PR #118) had the same shape: merge 18:19:29Z, restart 18:24:52Z.

# Core claims

1. `deploy_update.py` runs: upload files, then `wait_until_no_active_meetings` (up to 20 minutes), then restart the Windows Scheduled Task "Jengo-Meeting-Server", then smoke-test. A new mtime on `C:\meeting\server.js` therefore does NOT mean the new code is running; the old PID keeps serving until the restart. `lib/db/index.js` was even re-copied 34 seconds after `server.js`.
2. The <ci-account> PAT cannot read Actions runs (403), so the workflow state is invisible from this host. The reliable evidence is on disk and in the process table.
3. Recipe that settled it in a few calls: (a) read the file list out of `deploy_update.py` and compare sha256 of each repo file against `C:\meeting` (59 of 59 identical); (b) list node processes whose command line is a bare `server.js` and compare the newest creation time to the file copy time (a tester's own scratch servers also show as `node server.js`, but with a worktree path in the command line, so filter on that); (c) smoke the public URL (`/meeting/` 302, `/api/attendance` without a key 401).
4. A Monitor that waits for the log line `=== server start ===` fires immediately, because the log already contains older start lines. Watch the old PID exit instead (`tasklist //FI "PID eq <n>"`), then read the log.
5. An agent cannot do the real IAM sign-in on live: the vault holds IAM logins only for real people (a team member, a third party, Geert, the owner), none for agent testing. Signing in as one of them writes a live person row under their name. Leave "sign in through IAM, run the Worklog sync with the real key" as an explicit human check, and say so in the evidence comment. A dedicated agent test account in IAM would close this gap.
6. Live data after a link fix starts at zero by design: `person.iam_subject` is written at each person's next IAM sign-in, so a read-only count right after the deploy shows 0 of 27 linked. That is not a failure.

# Routing (board 3, testing lane)

From `testing backlog` an agent PUTs `{"test_confidence":N,"test_confidence_reason":"...","status":"testing ready"}`; the response was 200 with no `err` and already said `deploy backlog`. Failed test goes to `execute backlog` instead (see the round-1 note).

# Related

[[jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review]] (a merge here is a production deploy), [[jengo-live-meeting-deploy-drift-604]], [[jengo-live-meeting-attendance-attribution-is-name-based-through-transcript-front-matter-6160]] (why only about 2 of 6 live identities will link).
