---
title: Deploy-phase handler on JengoWork (6064) - a task whose work merged under an earlier PR sits in "deploy backlog" with "running unknown, needs >= unknown"; the way out is linking the merged PR, not typing merged_in_version
source: JengoWork task 6064 (board 3), Deploy-phase handler run under the TODO template, 2026-10-20
type: pattern
date_integrated: 2026-10-20
tags: [jengowork, taskmanager, deploy-phase, handler, merged-in-version, deploy-check, github-references, board3]
relevance_to_jengo: the next Deploy-phase handler run on a "re-merged stale branch" ticket can finish in minutes instead of looking for something to deploy.
---

# 6064: nothing to deploy, but the task cannot leave "deploy backlog"

## Situation
Review ticket for a stale-branch re-merge (PR #576, 0 files changed) whose feature had already shipped as PR #394 (merged 2026-10-15, released to main in #395, live on v748 = develop HEAD 73fd6199). Review closed #576 unmerged and the task went testing -> deploy backlog via the ready-lane auto-advance. The only `[DEPLOY CHECK]` comment read: "Not confirmed (automatic re-check): running unknown, needs >= unknown. The task has no merged-in version yet."

## Facts (all verified live 2026-10-20)
- Board 3's Deploy phase (phase 19, lanes `deploy backlog` 1633 -> `deployed` 1775) still has `deployTarget`, `versionUrl`, `handlerInstruction` all null (`GET /api/boards/3/workflow`). A Deploy handler has nothing to push; its job is to verify the version is live and ask for the `deployed` lane. Never rebuild/redeploy for it.
- `merged_in_version`/`merged_in_sha` were null because the only linked PR was the CLOSED #576. `MergedVersionService.DiscoverPrAsync` fills from the newest *manually linked* merged PR (any owner/repo), then from the board repo's merged PRs that reference the task id. #394 names the old feature task (3180), not 6064, so auto-discovery missed it.
- An agent cannot type the version: PUT `merged_in_version` is refused with 403 on a verifying board (4767 `CheckMergedVersionWriteAsync`) and over an API key/bearer token (5596 `CheckMergedWrite`). The designed route is the PR link: `POST /api/items/{id}/github/references {"url":"https://github.com/<owner>/<repo>/pull/<n>"}` (DELETE `.../references/{refId}` undoes it). Linking is reversible and leaves the evidence to be computed by the server (rev-list count of the merge commit, here 31c6204e = 540; live build 748 >= 540).
- The background `DeployVerificationService` re-check (about every 5 min) calls `FillMergedVersionAsync` for a deploy-lane task with a null version, then compares against `/api/version`, and on `Confirmed` moves the task to the phase's own ready lane itself (needs value/effort/urgency/intent/implementation/review confidence all set). So after linking, the handler should not move anything.
- Proof the code is live without a browser: `31c6204e` is an ancestor of `73fd6199` (`git merge-base --is-ancestor`), live `sw.js` contains `sinema-approval`/`vault-approval`/`human-lanes-*`, live bundle contains `sinemaPending`, `/api/approvals` anonymous = 302.
- `POST /api/items/6064/handler-outcome` with the prompt's `JENGO_RUN_ID` (`run-...`) still 404s (5958 still in `plan backlog`), so the outcome goes in a comment and the task is not moved by the session.

## Result (confirmed)
Linked #394 at ~18:26Z; the next re-check (18:30:55Z) stored `merged_in_version` 540 / sha 31c6204e, posted `[DEPLOY CHECK] Confirmed ... running 748, needs >= 540 ... moved on to 'deployed'`, and the ready-lane auto-advance carried the task on to `acceptance`. The handler run (id 182) ended `superseded`, statusDetail "task moved to 'deployed' by Deploy check without a handler outcome" - the expected end state while 5958 is open; the session's own outcome went in as a `[Handler outcome - deploy backlog: completed]` comment. No score was written (implementation/review/test confidence were already 85/90/80 from earlier stages).

## Reuse
For a Deploy-lane task with `[DEPLOY CHECK] ... running unknown, needs >= unknown`: (1) find the PR that really carried the work (review comments, `git log --grep`), (2) check its merge commit is an ancestor of the live `/api/version` sha, (3) link the merged PR on the task, (4) comment the outcome and let the verifier move it.

Related: [[taskmanager-5969-develop-never-deploys-deploy-phase-passive-cross-repo-merged-in-version-798-vs-748]], [[taskmanager-merged-in-version-4599-build-number-via-merge-base-refined]], [[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]], [[taskmanager-deploy-verified-gate-4767-implemented-lane-wiring-and-gate-order]].

## Case 6063 (same lane, same evening, 2026-10-20): the link filled the version, the confirm did not follow in 17 minutes

- Situation: review of a 'merge branch' ticket (PR #575, +5/-5 record move, no behaviour change) closed it unmerged; the retry feature had shipped as PR #455 (merge b1ef3ddc, 2026-10-16) and #451, both ancestors of live 73fd6199 (v748). The task went testing ready -> deploy backlog and the check read 'running unknown, needs >= unknown'.
- Mistake worth not repeating: I first read 'do not move the task yourself' as 'do not link either', posted the outcome comment and asked the owner to link. Only while writing this wrap-up did I find the 6064 insight written 10 minutes earlier. Before choosing the handler action, grep the last day of insights.jsonl for the same lane/board; a same-day sibling had already solved it. Linking cost a correction comment (comments cannot be deleted).
- Link: `POST /api/items/6063/github/references {"url":".../pull/455"}` -> 200, reference id 238. Link PR #455 (the one that carries the task's own feature), not #451.
- Fill worked at once: merged_in_version 631 / sha b1ef3ddc within about a minute (the sweep calls FillMergedVersionAsync first).
- Confirm did NOT follow: the first check at +40 s commented 'running unknown, needs >= 631. The version URL did not answer in time' (8 s fetch budget, `DeployVerificationService.FetchRunningVersionAsync`). The service comments only when its numbers change, so later identical failures are silent; the task stayed in deploy backlog through 3 more sweeps (17 min watched) although the public /api/version answered 748 in under 100 ms from this host. So the server's own fetch of the board's version URL was timing out; cause not found (prod logs not read, out of scope for the handler). It retries every 300 s for 24 h, then posts a give-up comment; a human can move the task to deployed meanwhile.
- Outcome endpoint: an invalid enum answers 400 'outcome must be one of: completed, needs_input, failed' (checked before the correlation id); a valid body with the prompt's run- id still 404s (5958 open); a `failed` outcome cannot carry a transition.
- Reuse: after linking, watch status + comment count for one or two sweeps (~6 min). If the check says 'did not answer', stop, say so in the final summary and leave the task; do not debug prod from a handler session.
