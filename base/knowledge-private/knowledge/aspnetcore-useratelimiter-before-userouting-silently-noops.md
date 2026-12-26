---
title: ASP.NET Core UseRateLimiter() before UseRouting() silently applies no policy at all
source: JengoWork task 3165, <github-org>/jengo-mcp, 2026-09-19
type: discovery
date_integrated: 2026-09-19
tags: [aspnetcore, rate-limiting, middleware-ordering, oauth, security-review, jengo-mcp]
relevance_to_jengo: recurring class of bug — a security fix that reads correct in a code diff and passes a merge review, but never actually engages at runtime because of pipeline ordering. Jengo write security-hardening PRs across many .NET repos; this exact ordering mistake is easy to reintroduce.
---

# UseRateLimiter() before UseRouting() silently applies no policy at all

## Core Claims

1. ASP.NET Core's rate limiter middleware (`app.UseRateLimiter()`) reads the `RequireRateLimiting("policyName")` metadata attached to an endpoint via `HttpContext.GetEndpoint()`.
2. `HttpContext.GetEndpoint()` is only populated once `app.UseRouting()` has run and matched the request to an endpoint.
3. If `UseRateLimiter()` is registered **before** `UseRouting()` in the middleware pipeline, it always sees a null endpoint, finds no attached policy, and applies **no rate limiting at all** — for every single request, on every endpoint, regardless of how correctly `AddRateLimiter`/`AddFixedWindowLimiter`/`.RequireRateLimiting(...)` are configured elsewhere.
4. This fails completely silently: no exception, no log line, no 500. Every request just succeeds as if no limiter existed. A code review reading the diff top-to-bottom (service registration → endpoint mapping) can easily miss the ordering bug because each piece looks correct in isolation.
5. The fix is a one-line reorder: move `app.UseRateLimiter();` to run immediately after `app.UseRouting();` (still before the endpoint mappings that use `.RequireRateLimiting(...)`).

## Key Concepts

- **Endpoint routing in ASP.NET Core minimal APIs**: even without an explicit `app.UseRouting()`/`app.UseEndpoints()` pair, `WebApplication` still needs routing to have resolved an `Endpoint` object before any middleware that inspects endpoint metadata (rate limiting, authorization policies via `[Authorize]`/`.RequireAuthorization()`, CORS via `.RequireCors()`) can act on it.
- **Fixed window limiter** (`AddFixedWindowLimiter(name, opts)`): a named, un-partitioned global counter shared by every endpoint tagged with `.RequireRateLimiting(name)` — not per-IP unless a partition key is explicitly configured.

## Architecture / Mechanism

Observed pipeline order in the merged PR (<github-org>/jengo-mcp, `Program.cs`):
```
app.Use(securityHeaders);
app.UseRateLimiter();          // <-- runs here, endpoint is still null
app.UseMiddleware<ApiKeyMiddleware>();
app.UseMiddleware<BearerJwtMiddleware>();
app.UseMiddleware<RequireAuthMiddleware>();
app.UseMiddleware<FivePrincipleMiddleware>();
app.UseRouting();              // <-- endpoint only resolved here
// ...endpoint mappings with .RequireRateLimiting("oauth")...
```
Fix: move `app.UseRateLimiter();` to directly after `app.UseRouting();`.

## Implications for Jengo

- Any time Jengo reviews, merges, or deploys a PR claiming to add ASP.NET Core rate limiting, **do not trust a code-level diff read as sufficient verification** — the ordering bug is invisible from the diff alone (both lines individually look correct; only their *relative* position is wrong, and `git diff` context windows often don't show both in the same hunk).
- Live verification is cheap and decisive: fire >PermitLimit concurrent requests at the rate-limited endpoint (`seq N | xargs -P M curl ...`) and confirm at least one 429 appears. Zero 429s across a burst well above the configured limit is the smoking gun.
- This generalizes to any ASP.NET Core middleware that reads endpoint metadata (`RequireAuthorization`, `RequireCors`, `RequireRateLimiting`, `WithMetadata`) — all of them need to run **after** `UseRouting()` (or after the implicit routing point in a minimal-API app with no explicit `UseRouting()`/`UseEndpoints()` calls at all, in which case ordering relative to other middleware still matters if `UseRouting()` IS called explicitly elsewhere, as it was here).

## Connections to Existing Knowledge

- Sibling to other "the code is correct but never actually executes on the live path" findings across the knowledge base (dead-branch checks, wrong middleware order, feature flags defaulting off) — always verify live behavior, not just diff correctness, for security-relevant changes.

## Actionable Takeaways

- When writing or reviewing `.RequireRateLimiting(...)`/`.RequireAuthorization()`/`.RequireCors()` on a minimal-API endpoint, always check that `UseRouting()` — explicit or implicit — precedes the corresponding `Use...()` gate middleware in the pipeline.
- For any "add rate limiting" task, the Definition of Done should include an actual burst-test against the live/local server, not just "the code compiles and calls `AddRateLimiter`".
