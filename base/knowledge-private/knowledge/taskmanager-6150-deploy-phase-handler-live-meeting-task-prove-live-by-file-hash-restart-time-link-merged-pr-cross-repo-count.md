---
title: Deploy-phase handler for a jengo-live-meeting task (6150): nothing to deploy, prove the Meet server live by file hash + restart time, link the merged PR, the check passes on a cross-repo count
source: JengoWork task 6150 (board 3), deploy-backlog handler run 185, 2026-10-20 19:19Z
type: pattern
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, deploy, handler, jengo-live-meeting, merged-in-version, cross-repo, board3]
relevance_to_jengo: the next deploy-phase handler on a task whose code lives in a repo other than taskmanager can reuse the live-proof recipe and knows what the green check does and does not prove.
---

# 6150: deploy-backlog handler on a task whose repo is jengo-live-meeting

The task (attendance read endpoint, PR #118, plus IAM-link follow-up PR #120) reached `deploy backlog` from `testing ready` with `merged_in_version = null`. Board 3's Deploy phase has no `deployTarget` / `versionUrl`, so the 5-minute Deploy check compares against the TaskManager `/api/version` (748). Same shape as 5447 and 6064, but the merged PRs are in `<github-org>/jengo-live-meeting`, not taskmanager.

## What worked
1. Live status + `GET /api/items/{id}/handler-runs` first (run 185 `dispatched`, attempt 3 of 3). Comments were read oldest-first by id here (30800 ... 30858), no reversed thread.
2. Prove the product live, not the TaskManager build. The Meet server is `C:\meeting` run by `run-server.cmd` (cmd.exe PID 2436, start 21:12:22 local = 19:12:22Z). Compare `server.js` and `lib/db/index.js` against `git show origin/develop:<file>` with CRs stripped (`tr -d '\r' | sha256sum`): identical for c7edcc5. File mtimes (21:10:46, 21:11:20) are BEFORE the restart, so the running process loaded the new code. A fresh mtime alone is not proof (the uploader waits for no live meeting, then restarts).
3. `POST /api/items/6150/github/references {"url": ".../jengo-live-meeting/pull/120"}` -> `{"id":251,"kind":"pr"}`. The version did NOT appear in seconds this time: about 100 s of polling `GET /api/v2/task/6150` (`merged_in_version`) passed before it filled (198 / c7edcc5), and the task went `deploy backlog` -> `acceptance` in the same sweep (comment: `Confirmed: running 748, needs >= 198`). Run 185 went `superseded` ("moved to 'deployed' by Deploy check without a handler outcome").
4. One `[Handler outcome - deploy backlog: completed]` comment (TL;DR first); no task move, no score write (outcome endpoint unusable, 5958 still in plan backlog).

## What the green check does NOT prove
`198` is `git rev-list --count c7edcc5` in jengo-live-meeting; `748` is the taskmanager build. Different repos, so `748 >= 198` is true by accident of repo size (see [[taskmanager-5969-develop-never-deploys-deploy-phase-passive-cross-repo-merged-in-version-798-vs-748]], where the reverse mismatch blocks a task forever). For a live-meeting task the file-hash proof above is the real evidence; say so in the comment.

## Reuse
Any deploy-phase handler: (a) live status + handler-runs, (b) prove the product's own deployment independently, (c) link the NEWEST merged PR by hand, (d) poll up to ~5 min for the sweep, (e) one TL;DR comment, no move.
