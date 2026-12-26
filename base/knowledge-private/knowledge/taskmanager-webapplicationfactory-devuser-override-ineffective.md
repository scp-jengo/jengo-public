---
title: "TaskManager's WebApplicationFactory test config can't override Auth:DevUser — every dev-bypass login in the whole suite actually signs in as the fixed appsettings.Development.json identity"
source: JengoWork task 1494 (TaskManager, board 3, 2026-09-05)
type: discovery
date_integrated: 2026-09-05
tags: [taskmanager, testing, webapplicationfactory, aspnetcore-configuration, dev-bypass-auth, gotcha]
relevance_to_jengo: affects every future TaskManager test that needs to simulate "a specific person's" dev-bypass login, not just this task's own tests
---

# TaskManager test factories that set `Auth:DevUser` via `ConfigureAppConfiguration` are silently ignored — the dev-bypass identity is always "the owner"

## Core Claims

1. **`Program.cs` reads `Auth:DevUser` into a local variable synchronously, before `builder.Build()` runs** (`var devUser = builder.Environment.IsDevelopment() ? builder.Configuration["Auth:DevUser"] : null;`, near the top of the file, right after `WebApplication.CreateBuilder(args)`). `WebApplicationFactory<Program>.ConfigureWebHost`'s `ConfigureAppConfiguration` callback — the standard, documented mechanism for per-test config overrides — only takes effect as part of the deferred `.Build()` pipeline for minimal-hosting `Program` entry points. Since Program.cs's own top-level statement reads the value *before* that override lands, every dev-bypass login in the entire test suite resolves to whatever `appsettings.Development.json` says (`"the owner"`), never to a per-test factory's configured value.

2. **Confirmed empirically, not just reasoned about.** A test factory setting `["Auth:DevUser"] = "newhire-<guid>"` then hitting `/api/auth/login` followed immediately by `/api/auth/me` returned `{"email":"the owner@localhost", ...}` — the configured value never took effect. This is NOT specific to a hand-rolled factory subclass: `SwimlaneTemplatesTestFactory` and `AttachmentsTestFactory` (both pre-existing, used across most of the suite) set their own distinct `Auth:DevUser` values ("swimlane-template-tester", "attachments-tester") via the exact same `ConfigureAppConfiguration` pattern — those values are provably just as ineffective. No existing test happened to notice, because no existing test asserted on the *specific* dev-bypass identity/email value; they only relied on "some fixed, real, non-agent human" — which "the owner" satisfies just as well as any configured name would have.

3. **`ConnectionStrings:Default` overrides via the identical mechanism DO work reliably** (this is why per-test DB isolation across 100+ tests in this suite has never broken) — because that value is read *lazily*, inside a DI-registered `AddDbContext` options lambda that only actually executes when a scoped `AppDbContext` is first resolved (well after `.Build()` completes and the test's config override has already merged in). The difference isn't the config mechanism — it's WHEN Program.cs reads the value. Any future Program.cs value read eagerly at the top of the file (before `.Build()`) will have the same override gap; anything read lazily via DI resolution or from `IConfiguration` injected into a controller/service is fine to override.

## Key Concepts
- **Eager vs. lazy config read** determines whether a `WebApplicationFactory` test override can reach a given `Program.cs`-level value at all. This is a general ASP.NET Core minimal-hosting testing gotcha, not TaskManager-specific — but it's the exact reason a distinct-per-test dev-bypass identity is unreachable in this codebase today.
- **The dev-bypass login is fixed, not test-configurable**, for as long as Program.cs's `devUser` line stays where it is. Any test that needs to prove "a SPECIFIC new/distinct identity's first login does X" cannot do so through the real HTTP `/api/auth/login` pipeline in this suite.

## Architecture / Mechanism
Program.cs (`taskmanager/TaskManager.Api/Program.cs`):
```csharp
var builder = WebApplication.CreateBuilder(args);
...
var devUser = builder.Environment.IsDevelopment() ? builder.Configuration["Auth:DevUser"] : null; // read HERE, before .Build()
...
var app = builder.Build(); // WebApplicationFactory's ConfigureAppConfiguration override lands around here
```
vs. the working override:
```csharp
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseSqlite(builder.Configuration.GetConnectionString("Default") ?? ...)); // lambda, executes later, at DI resolution time
```

## Implications for Jengo
- **Don't attempt a per-test `Auth:DevUser` override in this repo's test suite** — it will silently no-op, producing a test that looks correct but asserts against the wrong identity, or (worse) a flaky-looking failure that isn't about the feature under test at all.
- **To test "a specific/new identity's first login" behavior**, extract the logic that depends on the specific identity into its own directly-unit-testable service (taking `AppDbContext` + primitive params, no HTTP/claims dependency) and unit-test that directly, rather than trying to drive it through the dev-bypass HTTP round trip. This is exactly what `PendingBoardAccessService.ApplyAndConsumeAsync` does (task 1494) — pulled out of the `app.Use(...)` auto-provision middleware specifically for this reason.
- **A real fixed-identity end-to-end smoke test is still valuable and possible** — just target the ONE identity that always shows up ("the owner@localhost") instead of trying to parameterize it. Confirmed working: stage something for `the owner@localhost` on a *fresh* per-test factory/DB (so "first login" is still genuinely first), log in via the real dev-bypass, assert the effect landed.
- If a future task ever needs genuinely parameterizable dev-bypass identities in tests, the actual fix is moving Program.cs's `devUser` read to be lazy (e.g., resolved inside the `/api/auth/login` handler itself via injected `IConfiguration`, not a captured closure variable) — that's a real code change to Program.cs's auth setup, not just a test-side fix, and wasn't in scope for task 1494.

## Connections to Existing Knowledge
- Sibling to the general "headless verification" pattern library in `jengo-system-private/CLAUDE.md` (the many `headless-verify-*` entries) — this is the same class of "don't assume the obvious test mechanism reaches the code path" trap, specific to ASP.NET Core minimal-hosting config precedence.
- Relevant to any future TaskManager task touching `Program.cs`'s auto-provision middleware, OIDC claims handling, or any other top-level `var x = builder.Configuration[...]` read.

## Actionable Takeaways
- Any TaskManager test needing a distinct per-test identity: write a direct unit test against the extracted service/logic instead of the HTTP dev-bypass flow.
- Any TaskManager test needing the ambient dev-bypass identity: assume it is always `"the owner"` / `"the owner@localhost"`, regardless of what a factory's `Auth:DevUser` claims to configure — don't hardcode a *different* assumed value.
- If this friction resurfaces often enough to be worth fixing at the source, the fix is making Program.cs's `devUser`/email resolution lazy (read at request time, not captured once at startup) — flag as a small refactor candidate, not urgent on its own.
