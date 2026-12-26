---
title: TaskManager 5812 (WF-9) testing lane - PASS on a scratch instance, but live did not carry the merge; the deploy check passed on a stale merged-in version (691 vs real 707)
source: JengoWork task 5812 (board 3), TESTING dispatch 2026-10-18 (agent-8e55ff); change = <github-org>/taskmanager PR #517, squash bf22bf6
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, testing-lane, deploy-verified-gate, scratch-instance, mcp-stdio-probe, workflow-editor, no-how-to-test]
relevance_to_jengo: A tester can be handed a task whose "[DEPLOY CHECK] Confirmed" comment is wrong; proving the live site lacks the change takes three probes, and the scratch-instance + MCP-over-stdio recipe is reusable for any API/MCP-only ticket.
---

# Result

Backend `BoardWorkflow|PhaseLaneExposure` 66/66, wider `BoardsApi|TypedLane|SwimlaneStage|SwimlaneTemplates|Phase` 207/207, MCP `node --test` 154/154 (worktree of origin/develop 0363a0e, contains bf22bf6; `npm ci` in mcp-server first). Live probes on a scratch API: workflow GET/PUT 37 checks, MCP over stdio 33 checks, 0 failed. Outcome posted (`POST /api/items/5812/testing/outcome` -> `next: acceptance`, record-only, never moves the task). test_confidence 77 (threshold 80), task LEFT in testing with a "what a human still checks" comment. Upstream scores were 85/85/85.

# The generalisable finding: a deploy check can pass on a stale "merged in version"

The comment `[DEPLOY CHECK] Confirmed ... running 699, needs >= 691` moved the task to testing. But `/api/version` `version` is `git rev-list --count` of the running commit, and bf22bf6 is version 707 (0363a0e = 711). Live ran sha 0d02562 (699, committed 16:55, merge 20:57). The 691 recorded on the task was simply too low (below even the PR's own head commits, 704/705), so the gate opened for a change that was not live.

Three cheap proofs that live lacks a change (do all three, none mutates anything):
1. `GET /api/version` -> sha; `git merge-base --is-ancestor <merge> <sha>` (rc 1 = not live); `git rev-list --count <merge>` vs the reported version.
2. Probe a route the change adds. **An unknown `/api/...` route on this host answers 200 `text/html` (SPA fallback), not 404** - a 200 alone proves nothing, read content-type. `GET /api/boards/3/workflow` was html on live, JSON on the scratch instance.
3. Compare with an endpoint that pre-dates the change (here `/api/boards/3/phases` is JSON on live) so you know the auth/key itself works.

Handling: record the pass, but score below the lane threshold and leave the task in testing; the comment names the version needed (>= 707) and the one live check left for a human. Do not move to acceptance on the strength of the deploy check.

# Product finding for WF-6 (not a failure, but a trap)

`GET /api/boards/{id}/workflow` on a fresh default board followed by `PUT` of the SAME document is refused: 400 `workflow_invalid` / `missing_backlog` for phase "Plan", because the default template gives Plan only a `blocked` lane ("plan blocked"). Live board 3 has the same shape (Plan = one blocked lane), so the first Workflow Editor save on any default board needs a Plan backlog lane added first. Once it has one, the round trip is idempotent and creates the WorkflowPhase rows (virtual phases come back with `id: null` before the first PUT).

# Scratch-instance recipe for an API/MCP-only ticket (about 20 min, ~2.5 GB of the 4 GB free on C:)

- `git worktree add --detach C:\projects\test-<id> origin/develop`; `dotnet build TaskManager.Api.Tests -c Debug` also builds the Api; run the built dll directly: `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:<port> "ConnectionStrings__Default=Data Source=<scratch>.db" dotnet bin/Debug/net10.0/TaskManager.Api.dll`.
- The Development dev user (userId 1) is NOT admin and has no access to boards created by others (GET/PUT workflow -> 404, which is itself a useful negative check). Seed an admin agent: `Users(Subject,Email,Name,IamRoles,IsAgent=1,ProvisionedFromIam=0,IsActive=1,FirstSeenUtc,LastSeenUtc,Language)` + `ApiKeys(UserId,CreatedByUserId,Name,TokenHash=SHA256(token).hexdigest().upper(),Prefix,CreatedUtc)`; the key goes in `Authorization` without Bearer. `POST /api/boards {"name":..}` then creates a board with the full default template (25 lanes).
- Tasks are created with `POST /api/items {boardId, swimlaneId, title}`, NOT `/api/boards/{id}/tasks` (405).
- MCP over stdio: a 60-line `.mjs` using `Client` + `StdioClientTransport` from `@modelcontextprotocol/sdk` (resolve it by placing the script inside `mcp-server/` so node_modules is found), env `TASKMANAGER_BASE_URL` + `TASKMANAGER_API_KEY`; `client.callTool` returns `structuredContent`, which is what to assert on.
- Kill only your own server: bash `$!` is not the Windows PID. `Get-NetTCPConnection -LocalPort <port> -State Listen` -> OwningProcess, confirm its command line names your dll, `Stop-Process -Id`.
- In Python probes use `python -X utf8 -I`; a probe that creates a board per run leaves boards 1..n in the scratch db, harmless.

# Atomicity check worth copying for any bulk-replace endpoint
One document that BOTH renames a lane and deletes a lane holding tasks -> 409, and a snapshot diff (GET workflow + GET swimlanes) before/after is byte-identical, so the rename did not land. Cheaper than reading the transaction code.

# No "How to test" section
The description had none; the lane prompt says comment and exit, the on-demand dispatch asked for a real build/test/live run. Same resolution as [[taskmanager-5594-sprint-label-testing-lane-pass-live-sha-predates-fix-task-detail-sprint-row-plan-lane-only-inline-edit-swaps-row-markup]]: derive the steps from the description + PR, say so in the comment.

# Connections
[[taskmanager-5812-wf9-atomic-workflow-put-approved-per-child-gate-misses-parent-retype-concurrent-coordinator-review]] (the review of the same PR), [[taskmanager-deploy-verified-gate-4767-implemented-lane-wiring-and-gate-order]] (how the gate is wired), [[taskmanager-4687-testing-lane-four-eyes-agent-key-cannot-prove-two-person-flow-live-local-instance-of-deployed-sha-sqlite-seed]] (scratch seeding precedent).
