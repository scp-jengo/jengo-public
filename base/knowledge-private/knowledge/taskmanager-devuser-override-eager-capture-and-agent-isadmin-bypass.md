---
title: taskmanager - Auth:DevUser test override never applies + API-key clients always bypass HasBoardAccessAsync
source: JengoWork task 626 (move task to a different project/board), <github-org>/taskmanager
type: discovery
date_integrated: 2026-08-25
tags: [taskmanager, testing, aspnetcore, webapplicationfactory, integration-tests, dotnet-run, windows-paths]
relevance_to_jengo: two structural gotchas that will silently produce a false-positive ("access denied" test that never actually denies access) or a wasted hour re-deriving the same root cause, on any future taskmanager test that needs a second distinct human actor or a manually-launched dev instance.
---

# taskmanager: Auth:DevUser test override never applies + API-key clients always bypass HasBoardAccessAsync

## Core Claims

1. `WebApplicationFactory<Program>`'s `ConfigureAppConfiguration(AddInMemoryCollection(...))` override for `Auth:DevUser` NEVER takes effect in this repo, for ANY test factory, even though the identical mechanism correctly overrides `ConnectionStrings:Default`.
2. Every `HumanClientAsync()`-style dev-bypass login across the ENTIRE existing test suite has always silently resolved to the same real "the owner" user (from `appsettings.Development.json`), regardless of what `Auth:DevUser` each factory class claims to configure.
3. Any API-key (agent) authenticated client is *always* full-access — `IamAuthorization.IsAdmin` returns true for every API-key principal unconditionally — so `HasBoardAccessAsync` can never be exercised as "denied" via an agent client, no matter what board-access grants exist.
4. On this Windows host, a Git-Bash-style path (`/c/temp/x.db`) passed as a real process environment variable (not a shell command-line arg) is NOT translated by MSYS — .NET/SQLite resolves it literally as `C:\c\temp\x.db`, silently reusing/accumulating stale state across "fresh" manual test-server restarts.

## Key Concepts

- **Eager vs. lazy config capture in minimal-hosting `Program.cs`.** `Program.cs` reads `var devUser = builder.Environment.IsDevelopment() ? builder.Configuration["Auth:DevUser"] : null;` as a top-level statement, evaluated synchronously right after `WebApplication.CreateBuilder(args)`. This value is captured into a closure used later by `/api/auth/login`. `WebApplicationFactory.ConfigureWebHost`'s `ConfigureAppConfiguration`/`UseEnvironment` customizations are only applied to the builder at `.Build()`-time (during the special host-factory-resolver interception), which happens AFTER that eager read — so the override is invisible to it.
- **Lazy config capture, for contrast.** `builder.Services.AddDbContext<AppDbContext>(options => options.UseSqlite(builder.Configuration.GetConnectionString("Default") ?? ...))` reads `builder.Configuration` inside a lambda that only runs when the DbContext is first resolved (per-request), well after ALL config sources (including test overrides) have been finalized — so `ConnectionStrings:Default` DOES get overridden correctly. Same object (`builder.Configuration`), same `AddInMemoryCollection` call, opposite outcome — purely a timing difference in *when* each value is read.
- **`IamAuthorization.IsAdmin(ctx) = IsAgent(ctx) || Roles(ctx).Contains("admin")`** where `IsAgent(ctx)` is TRUE for any request authenticated via `ApiKeyAuthHandler.SchemeName` — this is a deliberate design choice ("API-key principals (agents) are taskmanager-local service accounts with full access", per the class doc comment), not a bug. It means `VerifyGateApiTests.cs`'s `AgentWithBoardAccessAsync` helper granting explicit board access to an agent is effectively redundant for the access CHECK itself (agents always pass `HasBoardAccessAsync`) — it's still meaningful for `VerifyGateService.CheckTargetLane`, which is a completely separate, actor-`IsAgentUser`-gated check independent of `IsAdmin`.

## Implications for Jengo

- **Never write a taskmanager integration test that expects a second, distinct human cookie session by configuring a different `Auth:DevUser` on a second `WebApplicationFactory` instance.** It will silently resolve to the SAME real dev user every time, and any assertion depending on two different identities will pass or fail for the wrong reason.
- **Never write a taskmanager integration test asserting `HasBoardAccessAsync`-driven 404 using an agent/API-key client.** It structurally cannot deny access — `IsAdmin` bypasses it. To test that specific check, either (a) use the single shared dev-bypass human and directly manipulate `BoardAccesses` rows via `_factory.Services.CreateScope()` to simulate a missing grant (bypassing `BoardsController`'s own API-level "can't remove the last grant" guard, which is a UI safety net, not a data invariant), or (b) accept that only the `VerifyGateService` LaneKind gate is agent-testable, and scope the access-check test to the human path.
- **When manually launching a `dotnet run` instance from Git Bash on this host for a throwaway Playwright/manual-verification pass, ALWAYS pass a native `C:/...` path in `ConnectionStrings__Default` (or any file-path env var), never a `/c/...` MSYS-style one.** `rm -f /c/temp/x.db` in Bash and the app's own `Data Source=/c/temp/x.db` are NOT talking about the same file — Bash resolves the former via the MSYS mount table, .NET resolves the latter literally, landing at `C:\c\temp\x.db`. This produces a specific, recognizable symptom: board/user IDs keep incrementing across "fresh" restarts, and a dropdown that should show 2 boards shows 2×N after N restarts.

## Connections to Existing Knowledge

- Extends the existing `write-tool-tmp-vs-bash-tmp-divergence` MSYS-path-trap pattern already documented in `jengo-system-private/CLAUDE.md` (which covers Python `open()` and a `dotnet ef database update` connection string) — this is the same root cause (.NET never consults the MSYS mount table) hitting a THIRD surface: an env-var-supplied SQLite connection string for a manually-launched `dotnet run` dev server, with a distinctive accumulating-state symptom rather than a hard failure.
- Sibling to the existing `AgentClientAsync`/`AgentWithBoardAccessAsync` pattern in `VerifyGateApiTests.cs` — this doc explains WHY that pattern grants board access to agents (for the LaneKind gate, not the access check) so a future reader doesn't mistake it for proof that agents can be access-denied.

## Actionable Takeaways

- Added a `RevokeAllAccessAsync` DB-scope test helper pattern (direct `BoardAccesses` deletion) to `MoveBoardApiTests.cs` — reusable for any future taskmanager test needing a genuine `HasBoardAccessAsync`-denial scenario without fighting the DevUser/IsAdmin traps above.
- If this DevUser eager-capture behavior is ever considered worth FIXING (not just working around in tests) — e.g. because a real multi-actor test suite becomes necessary — the fix is moving the `devUser` read in `Program.cs` from an eager top-level `var` into the same kind of lazy closure `AddDbContext`'s connection string already uses (read `builder.Configuration["Auth:DevUser"]` inside the `/api/auth/login` handler itself, not before `.Build()`). Out of scope for task 626; noted here for whoever hits this next.
