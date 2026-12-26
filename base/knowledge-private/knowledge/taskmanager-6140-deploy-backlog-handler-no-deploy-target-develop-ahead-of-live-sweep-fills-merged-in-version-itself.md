---
title: Deploy-backlog handler on board 3 (6140) - nothing to deploy from an agent session, the sweep fills merged_in_version by itself, and a develop deploy ships every commit ahead of live
source: JengoWork task 6140 (taskmanager PR #616, merge e3cabdb6), deploy-backlog handler dispatch 2026-10-20
type: pattern
date_integrated: 2026-10-20
tags: [taskmanager, board-3, deploy-backlog, handler, merged-in-version, build-agent, release-gate, handler-outcome, 5958]
relevance_to_jengo: the deploy-backlog handler prompt says "deploy to the phase's configured target"; on board 3 nothing is configured and prod deploys are owner-gated, so the job is to diagnose and report, not to deploy.
---

# Situation (extends [[taskmanager-5447-deploy-backlog-handler-no-merged-in-version-link-merged-pr-by-hand-sweep-confirms-and-supersedes-run]])

Task 6140 (PR #616, only `_deploy_mcp.py`, merged into develop at 17:31Z) went testing ready -> deploy backlog at 17:44:31Z.
The handler prompt (TODO template around the lane text) asked for a deploy and a `report_handler_outcome` call.

Facts read in about 10 calls, all read-only:
- Phase 19 (Deploy) has `deployTarget: null`, `versionUrl: null` (`GET /api/boards/3/workflow` -> `phases[].config`); `configJson` is null in `/api/boards/3/phases`.
- Phase 19 has exactly two lanes: deploy backlog (1633) -> deployed (1775, `allowedTransitions: [1775]`). No blocked/input lane exists, so an agent cannot "ask for a human" by a move; the only possible request is the success lane.
- Live build `GET /api/version` = `748 / 73fd6199`; develop head was 751 (`e3cabdb6`). `git merge-base --is-ancestor e3cabdb6 73fd6199` = false. Three develop commits ahead of live (#549, #581, #616).
- `C:\buildagents\taskmanager\build-status.json`: the agent deploys `main` (release 736), `developAwaitingRelease` 14-15, last scheduled run 17:00Z `tests-failed` (40 red, exit 1). Live 748 is a manual develop deploy (see [[taskmanager-5969-develop-never-deploys-deploy-phase-passive-cross-repo-merged-in-version-798-vs-748]]).
- No open `develop -> main` release PR; the open PR list is ~30 feature PRs.

# New: the sweep filled `merged_in_version` without a manual relink

The first automatic check (17:44:46Z, seconds after lane entry) read `running unknown, needs >= unknown ... no merged-in version yet`.
The PR was already listed under `manualPullRequests` (`GET /api/items/6140/github`, id 222) from earlier sessions. At the next sweep (17:50:04Z) the task showed `merged_in_version = 751` and the comment read `running 748, needs >= 751`.
So: when the merged PR is already a manual reference, wait one sweep (~5 min) instead of re-POSTing `/github/references`. The POST route of 5447 is for the case where no reference exists.

# Decision rule for a deploy-backlog handler

1. Read `GET /api/version` and compare the merge sha with `git merge-base --is-ancestor <merge> <live sha>` in `C:\projects\taskmanager`.
2. Live includes the merge -> the sweep confirms and moves the task; nothing to do except one TL;DR comment.
3. Live does not include it -> do NOT deploy. Putting develop on prod ships every commit ahead of live and needs an explicit go-ahead (standing rule + [[taskmanager-release-runbook-develop-to-main-plus-buildagent-ssh-maxstartups-redeploy-3757]]); the release to main is also gated by `scripts/release-gate.py` and a red agent run blocks it. Report instead.
4. Report as a comment in the handler-outcome shape (`[Handler outcome - deploy backlog: failed ...]`, TL;DR first, ASCII only), state what the owner must decide (release PR develop->main, or `python scripts\server\build-agent.py --deploy-ref origin/develop`), do not move the task, write no scores.
5. One probe `POST /api/items/{id}/handler-outcome` with the prompt's `run-...` id still answers 404 ("no handler run on this task has that correlation id; a retry issues a new one"). Handler run stayed `dispatched`, attempt 3/3 (task 5958 unfixed).

The change itself only affects the build agent's MCP sidecar sync script, so nothing user-visible waits on the deploy; say so in the comment so the owner can weigh the urgency.

# Tooling note

A foreground `Start-Sleep` before a poll is blocked in the harness. A Bash `run_in_background` loop with `until`/`for ... sleep 30` that exits on the condition (status, `merged_in_version`, comment count) gives one notification and works.

Related: [[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]], [[taskmanager-6140-board3-testing-lane-agent-moves-testing-ready-lands-deploy-backlog-tester-kit-for-deploy-scripts]].
