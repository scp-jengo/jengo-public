---
title: TaskManager - why a task in Deploy backlog never deploys itself (5969): develop is never deployed, the Deploy phase is passive, and a two-repo task gets the other repo's commit count
source: JengoWork task 5969 (board 3), prioritize-backlog handler run 2026-10-19 (read-only diagnosis; scores V13 / E5 / U13 / IC70)
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, deploy, build-agent, merged-in-version, deploy-verified-gate, cross-repo, board3]
relevance_to_jengo: the next refinement/execute pass on 5969 can start from these verified facts; the "task stays in Deployment" symptom has THREE independent causes and only the third is a bug in code.
---

# 5969: a task sits in "deploy backlog" and nothing deploys it

Live example: task 5848 (PR #531 in taskmanager + PR #294 in jengo-agi), in `deploy backlog` since 2026-10-19 00:22Z, 181 `[DEPLOY CHECK] Not confirmed` comments (every ~5 min, "running 723/748/unknown, needs >= 798").

## Three causes (verified live + origin/develop, 2026-10-19 ~21:40Z)
1. **Nothing deploys develop.** `C:\buildagents\taskmanager` is on `main`; scheduled task `TaskManagerScheduledDeploy` runs hourly and only deploys when `git ls-remote origin main` changed. main moves only on a squash `Release develop to main` PR (gated by `scripts/release-gate.py`). `lastRun.release.developAwaitingRelease` = 12 at 21:00Z. Opt-out exists: `TASKMANAGER_DEPLOY_BRANCH=develop` on the scheduled task (skips the release gate) - not set. README-BUILD-AGENT.md says this itself.
2. **The test gate is all-or-nothing and was red.** The 21:00Z run: `outcome: tests-failed`, 3037 passed / 39 failed, exit 1 (Task Scheduler LastTaskResult 1), so even a pending main release would not ship. Live `/api/version` was `748 / 73fd6199` = develop HEAD, i.e. a MANUAL develop deploy (`build-agent.py --deploy-ref origin/develop`), not the hourly agent (its last release stamp: main = build 736).
3. **Cross-repo merged-in version (the real code bug).** 5848 has `merged_in_sha = 6db84e38` / `merged_in_version = 798`. 6db84e3 is the merge commit of **jengo-agi PR #294** (`git -C jengo-agi rev-list --count 6db84e38` = 798); the taskmanager half (PR #531, merge d517577a) counts 728 and IS in the live build (`merge-base --is-ancestor d517577a 73fd6199` true). `MergedVersionService.DiscoverPrAsync` takes the NEWEST manually linked merged PR from any owner/repo, so the other repo's count wins. `running 748 >= 798` cannot pass until taskmanager develop has 50 more commits. README-BUILD-AGENT.md documents the caveat ("only versions of tasks merged into THIS repo are comparable") but nothing in code enforces it.

Also: board 3's Deploy phase (phase 19, `phaseType: deploy`) has `deployTarget: null`, `versionUrl: null` and an empty lane instruction - the `deploy` PhaseHandler text says "deploy to the phase's configured target" but there is nothing configured, so the phase is only the passive 5-minute `DeployVerificationService` poll. `VerifyTimeoutHours` = 24: the poll gives up ~24h after entering Deployment (5848: ~00:22Z 2026-10-20); a human move out and back in restarts it.

## Probes that worked (reuse)
- Phase/lane config: `GET /api/boards/3/workflow` (same key as v2 API; `/api/v2/list/3` statuses carry no phase info).
- Who is in a lane: `GET /api/v2/list/3/task?statuses[]=deploy%20backlog`.
- Live build: `curl <internal-url>`; agent verdict: `C:\buildagents\taskmanager\build-status.json` -> `lastRun`.
- Which repo a sha belongs to: `git cat-file -t` in each repo, `git rev-list --count <sha>`; compare with develop's own count (`git rev-list --count origin/develop`).
- Handler-run check: `GET /api/items/{id}/handler-runs` was empty for a prioritize-backlog dispatch (plain webhook, trigger log `handlerRunId: null`) - nothing to report an outcome against, so the score PUT + comment + status PUT is the whole job.

## Recommended fix shape (written on the task as a question for refinement)
Ignore PRs outside the board's own RepoWatch repo when filling `merged_in_version` for a board with a version URL (or store a per-repo version and compare only the board's repo); configure `deployTarget` + `versionUrl` on board 3's Deploy phase; keep releases gated (the owner decides on `TASKMANAGER_DEPLOY_BRANCH=develop`); the 39 red tests are a separate triage (cf. 5616).

Related: [[taskmanager-release-runbook-develop-to-main-plus-buildagent-ssh-maxstartups-redeploy-3757]], [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]], [[taskmanager-5613-jengowork-staging-and-gated-releases-refined-deploy-stops-pool-api-health-is-spa-11-hosted-services-conf-70]], [[taskmanager-5616-red-develop-triage-release-gate-first-end-to-end-run-found-parser-bug-exit-2-fails-closed]], [[taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707]].
