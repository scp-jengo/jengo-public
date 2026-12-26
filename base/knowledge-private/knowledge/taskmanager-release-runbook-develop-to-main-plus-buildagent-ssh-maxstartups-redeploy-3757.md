---
title: taskmanager - how to actually ship develop to tasks.a client project.com (release PR + build agent) and the SSH MaxStartups deploy failure
source: JengoWork task 3757 (board 3), TODO dispatch 2026-09-21 with the owner's on-demand instruction "so this is not deployed yet? can you do the deployment"
type: runbook + failure-mode
date_integrated: 2026-09-21
tags: [taskmanager, jengowork, deploy, build-agent, release, paramiko, maxstartups]
relevance_to_jengo: the 5th "merged but not live" round on taskmanager (see [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]]); this is the first time an agent was explicitly told to do the release itself, so the steps and the one trap are worth having in one place.
---

# taskmanager release runbook (the owner explicitly asked for the deploy)

## When this applies
Only when the human explicitly asks for the deploy (the standing rule "never rebuild/redeploy without explicit permission" still holds, see [[taskmanager-jengowork-deploy-permission-gate-inconsistency]]). A go-ahead comment like "can you do the deployment so we do not need to do it manually" counts.

## Steps that worked (about 12 minutes end to end)
1. `git fetch origin`; `git log origin/main..origin/develop` = what would ship. `git merge-tree --write-tree origin/main origin/develop` -> compare its tree hash to `git rev-parse origin/develop^{tree}`: identical means main only lacks develop content (main's own extra commits are old release-merge commits), so the release is a pure fast-forward-equivalent.
2. Verify the gate yourself in a throwaway worktree of `origin/develop` (`dotnet test TaskManager.Api.Tests`, `npm ci && npm run build && npm test`). The agent's own gate is 347 backend tests; a red test blocks the deploy silently.
3. Open PR `develop -> main` and merge with a MERGE COMMIT (`gh pr merge --merge`), matching #137/#139. Use the CI account's token (from the vault) as inline `GH_TOKEN` (the ambient gh account cannot see the repo).
4. The build agent (`C:\buildagents\taskmanager\scripts\server\build-agent.py`, scheduled task `TaskManagerScheduledDeploy`, hourly, SYSTEM) deploys `main` (code default `DEPLOY_BRANCH=main`; its README wrongly says develop). `schtasks /run /tn TaskManagerScheduledDeploy` starts it immediately; `build-status.json` shows stage results.
5. Verify live: index.html -> `assets/index-*.js` hash changed; grep the bundle for a string only the new UI has; Playwright with `extra_http_headers={"Authorization": <taskmanager key>}` bypasses OIDC (set `service_workers='block'`; the font-CORS console errors it produces are caused by that header, not the app).

## The trap: "Deploy failed" with no log
`build-status.json` showed tests success + `deploy: failed`, and nothing in `build-logs/` explained it - the scheduled task's stdout goes nowhere (`agent-run.log` is from Aug 10). Cause: the shared box <server-ip> intermittently answers SSH with `Exceeded MaxStartups` (raw TCP banner probe shows it), and `ssh_connect()` in build-agent.py has no retry, so one rejected connect fails the whole deploy. Two runs in a row hit it. `.last-commit` is not advanced on failure, so the hourly run would have retried on its own, just up to an hour later.

Diagnose in one command: `python -c "import socket;s=socket.create_connection(('<server-ip>',22),10);print(s.recv(60))"` - `SSH-2.0-OpenSSH...` = fine, `Exceeded MaxStartups` = transient saturation.

Fix used (no repo change): a wrapper that imports build-agent.py via importlib, replaces `ssh_connect` with a retrying version (12 x 15 s), takes the agent's own `acquire_lock()`, calls the agent's unchanged `deploy(secrets, sha)` (reuses the already-built `build/deploy.zip`), then writes `build-status.json` + `.last-commit` exactly like `_run()` does. Deploy then completed in ~1 minute: DB backup OK, pool restarted, health 200, marker verified. Run the direct agent with `python build-agent.py > <task-stamped log>` (not via schtasks) whenever you need to see stdout.

Structural fix worth doing (not done here, human/owner call): add a retry around `ssh_connect` in build-agent.py, and log stdout of the scheduled task to a file.

## Other lessons
- A build agent's local secrets file can hold tokens in plain text; printing the whole dict to check one field leaked a token into tool output. Print only the specific non-secret fields you need.
- A release ships every pending develop commit (here 7, incl. three other tasks). State that in the comment; the reviewer's earlier "4 other pending changes" note was correct in kind.
- After release the PWA service worker can still serve the old bundle to a human: say "hard-refresh".
- Nothing automates develop->main. Option for the owner: set `TASKMANAGER_DEPLOY_BRANCH=develop` for the scheduled task (script already supports the env override), which removes the manual release step entirely but makes every merged PR go live within the hour.
