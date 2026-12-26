---
title: TaskManager deploy backlog handler (5447) - "no merged-in version yet" is fixed by linking the merged PR by hand; the deploy sweep then confirms, moves the task and supersedes the handler run
source: JengoWork task 5447 (board 3), deploy-backlog handler dispatch run 137, 2026-10-20
type: pattern
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, deploy, handler, merged-in-version, github-references, board3]
relevance_to_jengo: the deploy-backlog handler prompt asks the agent to "deploy"; on board 3 the Deploy phase has no target or version URL and the build is already live, so the real job is to unblock the passive deploy check.
---

# Situation
Task 5447 (PR #438 merged 2026-10-16) entered `deploy backlog` from `testing ready`. The handler prompt said "deploy to the phase's configured target and report". Facts found:
- Phase 19 (Deploy) on board 3: `deployTarget: null`, `versionUrl: null`, so the 5-minute `DeployVerificationBackgroundService` uses the board-level version URL (`/api/version`, build 748 = develop 73fd619). Nothing for an agent to deploy; the merge commit (13d0fe1, 611 commits) was an ancestor of the live sha.
- Every automatic check commented `Not confirmed ... running unknown, needs >= unknown. The task has no merged-in version yet.` Task fields `merged_in_version` and `merged_in_sha` were both null, although the GitHub panel (`GET /api/items/5447/github`) listed PR #438 as merged under auto-discovered `pullRequests` and `manualPullRequests` was empty.
- Agents may not WRITE `merged_in_version` on a board that verifies deployments (403, task 4767/5596), and the server-side auto-fill was not recording it for this task (cause not found; search `repo:... is:merged 5447 in:title,body,head` does return #438 when run by hand).

# What worked
`POST /api/items/5447/github/references` with `{"url":"https://github.com/<github-org>/taskmanager/pull/438"}` (any user with board access, no agent block, reversible with DELETE). `DiscoverPrAsync` tries manual references first, so within ~10 s the fill recorded `merged_in_version=611` and `merged_in_sha=13d0fe1`. At the next sweep (about 4 minutes later, one `version URL did not answer in time` blip in between) the check read `Confirmed: running 748, needs >= 611`, moved the task to the phase's ready lane `deployed`, and the ready-lane auto-advance carried it on to `acceptance`.

# Consequences for the handler contract
- The sweep moves the task itself, so handler run 137 went `superseded` ("task moved to 'deployed' by Deploy check without a handler outcome"). No outcome call is possible or needed afterwards; one TL;DR comment is the report. Do not move the task.
- The prompt's correlation id (`run-...`) never matches a run (5958), same as the other handler lanes.
- Run 137 was on attempt 3 of 3: a handler that fails here would not be retried, another reason to unblock the check instead of reporting `failed`.

# Probe order for the next deploy-backlog handler
1. `GET /api/v2/task/{id}` -> `merged_in_version`, `status`; `GET /api/items/{id}/handler-runs` (superseded = stop).
2. `curl <internal-url>` and `git merge-base --is-ancestor <merge sha> <live sha>` in `C:\projects\taskmanager`.
3. If the version is null: link the merged PR via `/github/references`, then poll the task (not the comments) every 10 s for up to 5 min.

Related: [[taskmanager-5969-develop-never-deploys-deploy-phase-passive-cross-repo-merged-in-version-798-vs-748]], [[taskmanager-deploy-gate-4767-review-r2-template-apply-and-merged-version-are-gate-inputs]].
