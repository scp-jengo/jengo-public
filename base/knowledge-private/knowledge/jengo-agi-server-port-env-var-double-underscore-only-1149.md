---
title: jengo-agi's own port config ignores ASPNETCORE_URLS and CLI args — only Server__Port works
source: task 1149 (JengoWork board 1, jengo-agi)
type: discovery
date_integrated: 2026-09-01
tags: [jengo-agi, dotnet, kestrel, verification, aspnetcore-configuration]
relevance_to_jengo: jengo-agi is Jengo's own orchestration app — every future session that needs
  to run a second local copy of it (spare-port verification) hits this immediately.
---

# jengo-agi port override: only `Server__Port` (double underscore) works

## Core Claims
1. `Program.cs` reads its listen port via `builder.Configuration.GetValue<int>("Server:Port", 8199)`,
   then calls `app.RunAsync($"http://<ip-address>:{port}")` explicitly — it never calls `UseUrls()` and
   never reads Kestrel's own `ASPNETCORE_URLS`/`urls` configuration keys at all.
2. Because of that, the two usual ways to override a Kestrel app's port from the outside **both
   silently no-op** on this app: the `ASPNETCORE_URLS` env var, and a `--Server:Port=NNNN` CLI arg
   (confirmed CLI args are otherwise added by `WebApplication.CreateBuilder(args)` as normal, but
   apparently lower-precedence than the value already bound before `port` is read — or the value
   simply isn't re-read after CLI parsing; not fully root-caused, only confirmed empirically).
3. The one override that DOES work: the ASP.NET Core environment-variable configuration provider's
   nested-key syntax with a **double underscore**, `Server__Port=NNNN`, set before launching
   `dotnet bin/Debug/net9.0-windows/JengoAGI.dll` (or `dotnet run`).
4. Without a working override, the app tries to bind `<ip-address>:8199` — the same port the LIVE
   deployed instance already listens on — and crashes immediately with
   `AddressInUseException`, which reads exactly like "someone else already has this port" and can
   mislead you into thinking the concurrent-session collision (a different, real risk on this host)
   is the cause when it's actually just the override not taking effect.

## Implications for Jengo
- When spinning up a throwaway local jengo-agi instance for verification (spare-port pattern,
  used repeatedly per the CLAUDE.md testing-tools list), always launch with
  `Server__Port=<free-port> dotnet bin/Debug/net9.0-windows/JengoAGI.dll`, not `ASPNETCORE_URLS=`
  and not a `--Server:Port=` CLI flag — both were tried first this session and both failed with
  the exact same `<ip-address>:8199 address already in use` crash before the working form was found.
- This is a DIFFERENT, narrower fact than the existing "isolated harness" guidance
  (`jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`, task 869eh4k39): that
  doc's own advice is to avoid booting a second full copy of jengo-agi at all, specifically because
  its background services (ClickUp/JengoWork pollers, autonomous agent) risk duplicate task
  dispatch. This doc instead documents the port mechanics for the cases where a full local copy
  genuinely is the right/needed check (e.g. verifying a change to the port-agnostic parts of
  `Program.cs`/a service, as in task 1149's frequency-slider clamp fix).
- **Before running the full binary at all**, confirm it's actually safe from duplicate dispatch:
  a fresh worktree checkout's own local `configuration.json`/`appsettings.json` typically has no
  `ClickUp:ApiKey` configured (confirmed this session: `ClickUp:ApiKey is not configured - ClickUp
  polling will fail closed (401)`), so ClickUp/JengoWork polling fails closed and no real dispatch
  happens even with those background services running. Grep the startup log for
  `ApiKey is not configured` / `polling will fail closed` to confirm this before trusting a spare-
  port run is side-effect-free, rather than assuming it from the isolated-harness doc's caution
  alone. The Autonomous AGI service also does not auto-enable — it stayed at its default
  `enabled: false` the whole run, confirmed via `GET /api/autonomous/config` returning the
  as-shipped `intervalMinutes` with no session/dispatch activity in the log.

## Connections to Existing Knowledge
- `knowledge/jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` (task
  869eh4k39) — the "don't boot a full copy at all" guidance this doc narrows/complements.
- CLAUDE.md's testing-tools bullet list (Browser MCP / Playwright section) — this doc's port
  mechanics belong alongside that list's other jengo-agi-specific verification patterns.

## Actionable Takeaways
- Use `Server__Port=<port>` (double underscore), never `ASPNETCORE_URLS` or a `--Server:Port=` CLI
  arg, when launching a second local jengo-agi instance for verification.
- Before trusting the run is dispatch-safe, grep its startup log for
  `ApiKey is not configured` / `polling will fail closed` rather than assuming safety.
