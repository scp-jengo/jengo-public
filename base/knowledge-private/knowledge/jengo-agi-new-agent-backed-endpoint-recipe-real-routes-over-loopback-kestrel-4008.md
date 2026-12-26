---
title: Building and verifying a new jengo-agi endpoint that starts an agent: extension-method routes, a fake agent host, and real HTTP on loopback Kestrel
source: JengoWork task 4008 (jengo-agi /api/tools gateway, PR #212), 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [jengo-agi, verification, xunit, kestrel, agent-coordinator, self-deploy, api-key]
relevance_to_jengo: jengo-agi is the live orchestrator, so a "run it locally and curl it" verification is dangerous; this is the cheap way to still prove the real routes over real HTTP, and the facts a new agent-backed endpoint needs from AgentCoordinator
---

# New jengo-agi endpoint that starts an agent: recipe

## Core Claims
1. **Do not run the real app locally to verify an endpoint.** `Program.cs` registers ~25 hosted services including `SelfDeployService` ("auto-redeploys jengo-agi when origin/develop moves ahead"), the orchestrator poller and the schedulers. A local run from a worktree can redeploy the live service. The task's "local run with a test key and curl" step is not safe on this host.
2. **Make the new surface mountable on its own.** Put the DI wiring in `IServiceCollection.AddX()` and the routes in `IEndpointRouteBuilder.MapX()` (an extension class in the feature folder); `Program.cs` gets three one-line edits (the `AddX()` call, the `MapX()` call, the `unprotectedPaths` entry). Then an xunit test can call the REAL `MapX()`.
3. **Drive it over real HTTP in the existing `tools/JengoAGI.Tests` project.** `WebApplication.CreateBuilder()` + `UseUrls("http://<ip-address>:0")` + `Configuration.AddInMemoryCollection(...)` + `AddX()` + `AddSingleton<IFakeHost>(fake)` (registered after `AddX()`, last wins) + `MapX()` + `StartAsync()`, then `app.Urls.First()` is the bound address. A second tiny `WebApplication` stands in for an upstream (here: Wave, including its "SPA answers 200 + HTML" trap). No TestServer package needed (Kestrel is in the shared framework, the test project inherits it through the ProjectReference). 22 such tests ran in ~3 s. This covers what service-level tests cannot: header handling, status codes on the wire, `Retry-After`, `Location`, JSON casing.
4. **Wrap the coordinator in a one-method host interface** (`IToolAgentHost`: `SpawnAsync(workId, title, brief)`, `GetStatus(agentId)`), with the production class delegating to `AgentCoordinator`. Tests use a fake that records spawns and lets the test set each agent's state. AgentCoordinator itself needs a SignalR hub and the Claude CLI.
5. **This supersedes the copy-the-handler-bodies harness** in `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` for anything new: that harness re-types the handlers, so it proves the copy. Mounting the real extension method proves the shipped code. The old recipe is still right for existing code that lives in `Program.cs`.

## Facts about AgentCoordinator worth knowing (verified in the source)
- `BuildDispatchPrompt`: a `WorkItem.Type` that is not `ClickUpTask_*`/`GitHubPR`/`GitHubIssue` gets `work.Description` **verbatim as the whole prompt** (`_ => work.Description`). A new agent-backed tool therefore needs no AgentCoordinator change: set `Type = "ToolGateway"`, `Source` to something that is not `jengowork`, `Description = brief`.
- The JengoWork pickup/finish hooks (`OnWorkPickedUp`/`OnWorkFinished`) only run for `ClickUpTask*` types, so such an item never touches a task tracker.
- `WorkItem.Description` is logged and broadcast on spawn, and public dashboard views show the work title and current task. Keep meeting titles, keys and free text out of both. A caller-supplied token must never be in `Description`.
- Finished agents are pruned from `_agents` about 10 minutes after completion (`AutoPruneStaleAgents`), and on a service restart. So "job status = agent state" is not enough: the durable artifact (a `report.md` written by the agent into a per-job folder) has to be the source of truth once the agent is gone. Rule used: agent Running -> running; otherwise report present -> done (even if the run then timed out), else failed/cancelled.
- The agent's own session timeout is 30 minutes. Cap concurrent gateway analyses (`MaxConcurrent`) and dedupe per (consumer, resource), or one scoped key can occupy every agent slot that orchestration needs.
- `SpawnAgentAsync` refusal reasons to surface to the caller (not a silent no-op): rate limited (`IsRateLimited`/`RateLimitedUntil`), Claude auth broken (`IsAuthBroken`/`AuthBrokenSince`), no capacity.

## Auth facts (reusable for any M2M endpoint here)
- Human-facing routes sit behind an interactive login gate; machine endpoints are allow-listed explicitly and must check their own key inside the handler.
- A single shared, unscoped key is not enough for a gateway; give each consumer its own key with explicit scopes (filled from the vault at startup). Compare with SHA-256 of both sides via `FixedTimeEquals` and check **all** keys without early exit; ignore keys shared by two consumers (fail closed); rate-limit after authentication so bad keys cannot drain a consumer's budget.
- `ExtractIntakeKey` is a local function in top-level `Program.cs`, so it is not reachable from another file; write the small extractor next to the new endpoints (X-API-Key, and `Authorization: Bearer` because connectors and MCP clients send that).

## Two smaller traps met on the way
- `python vault-api.py credential <project> <id>` prints a `[*] Fetching...` banner before the JSON, so `json.load` on the file fails; parse from the first `{` and write the token to a task-stamped file, never echo it.
- With the ambient `GH_TOKEN` (<ambient-account>) `gh pr list --repo <github-org>/jengo-agi` returns a silent `[]` and `gh api repos/<github-org>/...` 404s; the <ci-account> PAT (vault) is the one that works. `gh pr edit` is unreliable with this PAT; `gh api -X PATCH repos/.../pulls/N -F body=@file` and `gh pr ready N` worked.

## Actionable Takeaways
- New jengo-agi feature = extension-method wiring + host interface + xunit loopback tests; state plainly in the PR that the real app was deliberately not run and what that leaves unproven (here: a real agent writing the report, the live proxy path).
- Keep the live-only checks in the PR's "to deploy" list so the deploy step has a concrete curl to run.

## Connections
- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` (older harness pattern, see its 2026-09-24 update)
- `jengo-agi-tools-gateway-4008-key-scopes-wave-v1-prefix-trap.md` (the refinement facts)
- `dotnet-regex-dollar-anchor-accepts-trailing-newline-use-backslash-z-for-allowlists-4008.md`
- `jengo-live-meeting-4014-process-with-jengo-...` (memory): PR #209 is the sibling meeting-processing endpoint and edits the same `unprotectedPaths` line.
