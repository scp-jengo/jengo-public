---
title: WebApplicationFactory eager Program.cs config reads break test overrides, and a stacked compile break can hide behind an old failure count
source: IAM System, JengoWork task 3419 (refinement session), 2026-09-14
type: discovery
date_integrated: 2026-09-14
tags: [aspnetcore, webapplicationfactory, dotnet, testing, iam-system, minimal-hosting, refinement]
relevance_to_jengo: reusable diagnostic pattern for ANY .NET minimal-hosting (top-level Program.cs) repo whose integration tests boot the real app via WebApplicationFactory<Program> — applies beyond iam-system
---

# WebApplicationFactory eager config reads + stacked compile break (IAM System task 3419)

## Core Claims

1. In a minimal-hosting `Program.cs` (`var builder = WebApplication.CreateBuilder(args); ... var app = builder.Build();`), any `builder.Configuration[...]` read written as a BARE top-level statement (not inside a lazily-invoked options-configure lambda) executes before `WebApplicationFactory<Program>`'s `ConfigureWebHost`/`ConfigureAppConfiguration` test override is applied — because that override is only injected at `builder.Build()` time, not at `WebApplication.CreateBuilder()` time.
2. Fluent builder chains that register a configure delegate through ASP.NET Core's own options infrastructure (`.AddJwtBearer(options => {...})` via `AddScheme`, `services.Configure<T>(...)`) run that delegate LAZILY — only when `IOptions<T>.Value` is first resolved, which happens post-`Build()`. A value captured from `builder.Configuration` OUTSIDE such a lambda (a local variable computed before the lambda, then closed over) does not get this protection — the read already happened eagerly, before the lambda existed.
3. A stale-looking "119/160 tests fail" bug report can be a snapshot from before a LATER, unrelated commit broke the build outright. Always re-run the failing command yourself during refinement rather than trusting the reported numbers — the real current state can be strictly worse (0/160 running, i.e. a compile error) than what's described.

## Key Concepts

- **Minimal hosting model**: `WebApplication.CreateBuilder(args)` / `builder.Build()` (as opposed to the classic `Host.CreateDefaultBuilder().ConfigureWebHostDefaults(...)`). `WebApplicationFactory<TEntryPoint>` supports both via `HostFactoryResolver`, but the interception timing differs subtly from the classic model in ways that aren't obvious from the WebApplicationFactory docs.
- **Eager vs. lazy config read**: a `builder.Configuration["X"]` read is eager the instant it executes as a plain statement; it is lazy only when it's the body of a delegate registered for later invocation (an options-configure callback, a middleware factory, etc.).

## Architecture / Mechanism

`Program.cs:258` in IAM.API did:
```csharp
var jwtSecretKey = builder.Configuration["Jwt:SecretKey"] ?? throw new InvalidOperationException(...);
var key = Encoding.UTF8.GetBytes(jwtSecretKey);
builder.Services.AddAuthentication(...).AddJwtBearer(options => {
    options.TokenValidationParameters = new TokenValidationParameters { IssuerSigningKey = new SymmetricSecurityKey(key), ... };
});
```
`IAMTestWebApplicationFactory.ConfigureWebHost` adds `Jwt:SecretKey` via `builder.ConfigureAppConfiguration(...)` — correctly, by the book. But that override only lands on the SAME `WebApplicationBuilder.Configuration` instance when the host-building interception fires, which for minimal hosting happens at `builder.Build()` (line 343) — after line 258 already ran and threw. The `.AddJwtBearer(options => {...})` lambda body itself (lines 274-275, reading `Jwt:Issuer`/`Jwt:Audience`) is fine because it's genuinely deferred — only the two lines OUTSIDE that lambda are the bug.

A sibling read at `Program.cs:185` (`builder.Configuration["Jwt:Issuer"]`, inside OpenIddict's `.AddServer(options => {...})`) has the identical eager-timing flaw but never throws — it just silently skips `SetIssuer()` when empty, so it never surfaced as the reported crash. Worth checking after the SecretKey fix ships, in case any test exercises a real OpenIddict-issued token and hits an issuer mismatch.

Compile-break layer (independent root cause, found only because this session actually ran `dotnet test`): commit `996462a` ("Security: IAM token security & medium hardening", 2026-09-10) added a required `ILogger<AuthService>` constructor parameter; two test files (`TokenLifetimeConfigurationTests.cs:54`, `EmailTwoFactorLoginTests.cs:58`) still call the old 6-arg constructor, so the WHOLE test assembly fails to build — not just 119/160 runtime failures, actually 0/160 running.

## Implications for Jengo

- When refining ANY "N/M tests fail" backlog ticket, don't just trust the reported numbers — run the failing command once during refinement. A newer commit can have broken the build entirely since the report was filed, changing the scope of the fix needed (in this case: two unrelated fixes, not one).
- For any future .NET repo using `WebApplicationFactory<Program>` with the minimal hosting model: any config read gating startup (a `?? throw` on a required secret) needs to live INSIDE a lazily-invoked configure delegate, never as a bare statement before `builder.Build()`, or test overrides can never reach it.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/iam-system-openiddict-cng-keyset-blocks-token-signing-tests-1741.md` — same repo, same test-infra area (OpenIddict/WebApplicationFactory), different failure mode (this orchestration host can't sign OpenIddict tokens at all, unrelated to config timing).
- General pattern family: `jengo-knowledge-private/knowledge/headless-verify-aspnet-cookie-auth-pipeline-via-testserver-2975.md` (TestServer/WebApplicationFactory verification patterns on ASP.NET Core).

## Actionable Takeaways

- Move the `jwtSecretKey`/`key` computation inside `.AddJwtBearer(options => {...})` itself (verify this is the actual fix applied when task 3419 reaches implementation).
- Pin `OpenIddict.*` package versions to the resolvable `6.0.0` in `IAM.API.csproj` instead of the currently-unresolvable `5.9.0` float.
- General rule for future refinement sessions on ANY repo: re-run the cited failing command before writing Done-when criteria — a stale number is a common and easy-to-miss trap.
