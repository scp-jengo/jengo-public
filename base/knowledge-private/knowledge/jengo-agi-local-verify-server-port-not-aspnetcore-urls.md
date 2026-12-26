---
title: jengo-agi standalone local run listens on Server:Port, not ASPNETCORE_URLS
source: task 659 (Live SignalR updates for the Nodes tab), 2026-08-25
type: discovery
date_integrated: 2026-08-25
tags: [jengo-agi, aspnetcore, local-verification, kestrel, headless-verification]
relevance_to_jengo: jengo-agi is repeatedly built, run, and verified locally by orchestration
  sessions working on it. A wrong port env var wastes a build-run-diagnose cycle and, worse,
  can produce an AddressInUseException against the REAL live orchestration instance running
  on this same host (port 8199) if the session doesn't notice the bind attempt targeted the
  live port instead of an isolated one.
---

# jengo-agi standalone local run listens on Server:Port, not ASPNETCORE_URLS

## Core Claims
1. `Program.cs` reads `builder.Configuration.GetValue<int>("Server:Port", 8199)` and binds
   Kestrel to that port directly — it does NOT read the standard ASP.NET Core
   `ASPNETCORE_URLS` environment variable for port selection.
2. Setting `ASPNETCORE_URLS=http://localhost:8299` before launching
   `dotnet bin/Debug/net9.0-windows/JengoAGI.dll` (or `dotnet run`) is silently ignored —
   the app still binds <ip-address>:8199, the same port the real live orchestration instance on
   this host uses.
3. The correct override is the config-key env var form: `Server__Port=8299`.

## Key Concepts
- ASP.NET Core's default `WebApplication.CreateBuilder` normally honors `ASPNETCORE_URLS`
  automatically, but only when nothing else in the app explicitly overrides Kestrel's
  listen address. jengo-agi's own `Server:Port` config read (feeding an explicit listen
  URL construction) takes precedence over that default.

## Implications for Jengo
- Any future session verifying a jengo-agi change locally (per the existing
  `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` and
  `headless-verify-agentcoordinator-cancel-via-reflection-harness-545.md` patterns, or by
  running the real built app standalone as this task did) must set `Server__Port=<port>`,
  not `ASPNETCORE_URLS`.
- A bind failure (`AddressInUseException` on 8199) when trying to run an isolated copy is
  actually a useful sanity signal — it confirms the live instance is still up and that the
  session's own env var didn't take effect, rather than silently double-binding to the same
  port as production.

## Connections to Existing Knowledge
- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — for cases where
  running the real app (even standalone) risks duplicate ClickUp/task dispatch; this doc
  covers the case where running the real app standalone IS safe (e.g. no ClickUp key
  configured, so ClickUpMonitor/OrchestrationService fail closed) but the port still needs
  the right env var.
- `headless-verify-agentcoordinator-cancel-via-reflection-harness-545.md` — sibling
  jengo-agi verification pattern using a reflection harness instead of a full standalone run.

## Actionable Takeaways
- Use `Server__Port=<isolated-port>` (double underscore, standard .NET config env-var
  binding) whenever launching a standalone jengo-agi instance for local verification.
- Leaving ClickUp/OIDC config unset when running standalone is itself a safe default: those
  services fail closed (401) rather than reaching real external systems, and the dashboard's
  own pages remain reachable without a login gate for browser-based (Playwright) checks.
