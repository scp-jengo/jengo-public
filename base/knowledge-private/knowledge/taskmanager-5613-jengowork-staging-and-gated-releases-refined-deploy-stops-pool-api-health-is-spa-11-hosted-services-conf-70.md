---
title: JengoWork staging + gated zero-downtime releases (task 5613) - what the code and the live host say today
source: JengoWork task 5613 (board 3, TaskManager), BACKLOG refinement 2026-10-15
type: refinement-findings
date_integrated: 2026-10-15
tags: [taskmanager, jengowork, staging, deploy, zero-downtime, build-agent, iis, sqlite, refinement]
relevance_to_jengo: the Phase 1 session of 5613 (read-only inventory + plan) can start from these verified facts instead of re-deriving them; also the first record that "Django Work" in a ticket means JengoWork.
---

# 5613: staging + gated releases for JengoWork - verified starting facts

Result: refined (not needs input), intent_confidence 70, urgency 21, risk 60. Value 8 / effort 8 were already set by someone else and were left alone (effort 8 only fits Phase 1; Phases 2-3 are to be sized as child tasks by the approved Phase 1 plan). Original Dutch body preserved as an English-translation comment (3 phases + 7 acceptance points = the 2.5 comment-preserve trigger).

## Facts checked this session (live host + origin/develop)
1. "Django Work" = JengoWork (speech alias of "Jengo"). Production = <internal-url>, A record straight to <server-ip> (not proxied), Let's Encrypt cert expiring 2026-11-06. Zone a client project.com is on Cloudflare. `test-work.a client project.com` is NXDOMAIN today.
2. The current deploy is NOT zero-downtime: `scripts/server/build-agent.py` (hourly SYSTEM task on the dev server, deploys `main`) does `Stop-WebAppPool taskmanager` -> server-side DB backup -> `Expand-Archive` over `C:\stores\taskmanager\app` -> `Start-WebAppPool` -> health poll. Any hour, including meetings. (The README says develop; the code default `DEPLOY_BRANCH` is main.)
3. `/api/health` is NOT a health endpoint: it returns the SPA `index.html` (200, text/html, 970 bytes) - the build agent itself says "the app has no /api/health endpoint; the SPA index answers". A real gate needs a real endpoint. `/api/version` is real (`{version:556, sha}`), from tasks 4599/4767.
4. Program.cs registers ~11 hosted background services (Routing, ApprovalsPoller, SinemaApprovalsPoller, RepoWatch, TaskCheck, IamUserSync, DeployVerification, AgiBoardSyncReconciler, SprintTimebox, ConfidenceMonitor, StateHandlerRetry) plus web push / webhooks / e-mail. A staging instance on prod-shaped data would double-fire all of them: staging needs a mode that switches the services and every outbound channel off.
5. Startup self-heal runs guarded `ALTER TABLE` and writes, so staging must never open the production DB file (task 1434: a self-heal ordering bug took prod down ~27 min; a diagnosis boot also recreated -wal/-shm without app-pool ACLs and caused 'attempt to write a readonly database'). Snapshot copy via the SQLite backup API is the low-risk reading of "read-only production data".
6. Login: OIDC callback `/signin-oidc` -> the IAM client needs a redirect URI for the staging host; data-protection keys live in the app dir (`SetApplicationName("TaskManager")`) so staging needs its own key dir.
7. Siblings 5400 (DTAP phase/lane rules) and 5401 (deployment + release-gate lane) are PRODUCT features inside JengoWork; 5401 says its "actual CI/CD hookup is a separate task" - that is 5613. Not duplicates.

## Choices left for the Phase 1 plan (recommendation first, posted on the task)
prod data on staging: snapshot / live read-only / seeded only; swap: two folders+pools switched after a health check / overlapped recycle; meeting freeze flag; release approval via the 5401 lane.

## Tooling traps hit
- Bash tool: `python C:\projects\...\vault-api.py get taskmanager` returned an EMPTY key (backslashes eaten), and `GET /api/v2/task/<publicId from the URL>` (e.g. `vzbGQumNMm`) answered HTTP 200 with the SPA HTML, not an error. Use PowerShell for the vault call and the numeric task id (5613) for the v2 API.
- PowerShell `Invoke-RestMethod` with a UTF-8 byte body and here-strings (ASCII only) did comment POST + task PUT cleanly; the PUT echo shows the stored description length, so check it there.
- A 3-phase epic does not fit the 2485-char description cap in one pass (six trims): put the detail in the preservation comment first, then write the description to the cap.

Related: [[taskmanager-release-runbook-develop-to-main-plus-buildagent-ssh-maxstartups-redeploy-3757]], [[taskmanager-mcp-sidecar-deploy-and-live-verify-4435]], [[taskmanager-agi-monitored-endpoint-full-sync-wipes-production-badges-if-tested-naively-4160]], [[jengowork-public-id-resolution-via-boards-plus-tasklist-lookup-4093]]
