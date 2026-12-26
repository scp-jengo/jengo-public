---
title: jengo-components — Microsoft.AspNetCore.TestHost integration-test pattern for middleware components, and a misleading CS0246 spam cause (missing `using Xunit;`)
source: JengoWork task 691 (jengo-components: Extract JWT+Cookie dual-auth middleware to dotnet/auth)
type: pattern
date_integrated: 2026-09-05
tags: [jengo-components, dotnet, testhost, xunit, msbuild, testing, auth]
relevance_to_jengo: every future dotnet/* middleware-chain extraction (auth, CSRF, security headers) can use the same TestServer pattern for real end-to-end verification instead of only unit-testing sub-pieces in isolation
---

# jengo-components — TestHost integration-test pattern for middleware, and a misleading CS0246 cause

## Core Claim

Two independent, reusable findings from extracting `JwtCookieAuth` (task 691):

1. **A real `Microsoft.AspNetCore.TestHost`-based integration test is the right tool** for
   verifying a middleware-CHAIN component (multiple auth paths converging on one pipeline) end
   to end, and no prior `dotnet/auth/*` component in this repo had one — `OidcCookieAuth` (683)
   and `BasicAuthMiddleware` (684) shipped with zero tests at all. `WebApplication.CreateBuilder()`
   + `builder.WebHost.UseTestServer()` + `app.GetTestClient()` lets you register the REAL
   extension method (`AddJwtCookieAuth`, `AddOidcCookieAuth`, etc.) and send real HTTP requests
   through the real ASP.NET Core auth pipeline — no mocking of `JwtBearerHandler`/`CookieHandler`
   internals required. This is strictly stronger evidence than unit-testing the
   `OnMessageReceived` callback in isolation (which the repo already did once, for the ORIGINAL
   a client-platform code — see `JwtBearerCookieFallbackTests.cs`): the isolated test proves the
   callback logic is correct, the TestServer test proves it's actually WIRED UP correctly (right
   scheme, right validation parameters, right precedence between header and cookie).
2. **`CS0246: FactAttribute/TheoryAttribute could not be found`, repeated ~40+ times across every
   test file, can be caused by simply forgetting `using Xunit;`** in each test file — NOT only by
   the MSBuild recursive-glob collision already documented in
   [[jengo-components-dotnet-category-csproj-recursive-glob-collision-689]]. The error text is
   IDENTICAL for both root causes. `ImplicitUsings enable` (present in every `.csproj` in this
   repo) does NOT add `Xunit` to the implicit global-using list — it only covers `System.*` and a
   few `Microsoft.Extensions.*` namespaces baked into the SDK's own targets, never a third-party
   package's namespace, even one as central to the file as xunit is to a test file. Every existing
   `Tests/*.cs` file in the repo already has `using Xunit;` at the top (confirmed via
   `WhatsAppInboundTests.cs` and others) — it's easy to write a new test file from a mental
   template and skip it since so much else (`Assert`, `[Fact]`) FEELS like it should be ambient.

## Key Concepts

- Diagnostic order for this exact error signature going forward: check `using Xunit;` in the
  failing file(s) FIRST (10-second fix, `grep -L "using Xunit" **/*.cs` in the Tests folder) —
  only if that's already present should you suspect the category-root glob-collision pattern
  from task 689, which requires editing a DIFFERENT project file (the pre-existing sibling), not
  the new Tests project itself.
- `Results.Ok(someString)` in a minimal-API test endpoint JSON-serializes the string (producing
  `"alice"` with literal quotes in the response body) — a naive `Assert.Equal("alice", body)`
  against `response.Content.ReadAsStringAsync()` then fails on the quoting, not on auth logic.
  Use `Results.Text(...)` for a plain-text integration-test assertion instead, or deserialize the
  JSON in the test.
- The `dotnet/auth/` category in this repo has NO category-root `.csproj` (unlike
  `dotnet/monitoring`, `dotnet/agents`) — every component there (`BasicAuthMiddleware`,
  `OidcCookieAuth`, and now `JwtCookieAuth`) is its own subfolder with its own `.csproj`, so the
  glob-collision risk from task 689 does not apply to new `dotnet/auth/*` components. Still add
  `<Compile Remove="Tests\**\*.cs" />` to the NEW project's own `.csproj` regardless — that part
  of the pattern is unconditional, not category-specific.

## Implications for Jengo

Before adding a Tests project for any new jengo-components middleware/auth component:
1. Copy the TestServer integration-test skeleton from `dotnet/auth/JwtCookieAuth/Tests/
   JwtCookieAuthIntegrationTests.cs` (IAsyncLifetime setup/teardown, `WebApplication.CreateBuilder()`
   + `UseTestServer()` + `GetTestClient()`) rather than only unit-testing sub-pieces — this is now
   the reference example for "how do I test a registered ASP.NET Core middleware chain in this
   repo" going forward (task 693's CSRF component is a strong next candidate: a real POST with/
   without a matching double-submit header, through the real middleware).
2. Add `Microsoft.AspNetCore.TestHost` (Version `9.*`) as a PackageReference in the Tests csproj
   alongside the existing xunit/Microsoft.NET.Test.Sdk trio.
3. Double-check every new test file has `using Xunit;` before troubleshooting a CS0246 spam as an
   MSBuild glob issue — it is cheaper to check than to diagnose.

## Connections to Existing Knowledge

Same MSBuild-recursive-glob family as
[[jengo-components-dotnet-category-csproj-recursive-glob-collision-689]] for the `<Compile
Remove="Tests\**\*.cs" />` requirement, but the `using Xunit;` finding is a DISTINCT root cause
that produces the same error text — worth checking first since it's cheaper to rule out.

## Actionable Takeaways

- `grep -L "using Xunit" dotnet/**/Tests/*.cs` before assuming a fresh Tests project's CS0246
  spam is a glob-collision problem.
- Prefer `Results.Text(...)` over `Results.Ok(stringValue)` for plain-string assertions in
  minimal-API TestServer tests.
- Reuse the `JwtCookieAuthIntegrationTests.cs` skeleton for any future auth/CSRF/security
  middleware-chain component in this repo that needs real end-to-end verification.
