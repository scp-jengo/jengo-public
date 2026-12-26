---
title: Sinema project ownership (task 3181, PR #47 round 2) — opt-in helper replaced by path-segment middleware, verified with a real route-table walk
date: 2026-09-14
tags: [fix, sinema, authorization, access-control, minimal-api, testing]
relevance_to_jengo: reusable pattern for "an opt-in per-handler authorization call will always under-cover a large route table" plus a concrete recipe for proving a fix like this with a real test rather than a source-grep
---

## What happened

Round 1 of task 3181 (PR #47) added a real, correct ownership check but called it manually
at 3 of ~50 `/api/projects/{id}/...` routes in Sinema's Minimal-API `Program.cs`, missing the
exact spend-approval endpoints the task was filed for — see the prior knowledge doc
[[sinema-ownership-check-coverage-3181]] for the full review finding. This doc covers
the fix that shipped in round 2.

## The fix: path-segment middleware, not a bigger call-site list

Adding the missed call sites one by one would have reproduced the same failure mode for the
next new route. Instead, the fix moved the check into a single `app.Use(...)` middleware
registered once, after the auth middleware (so `ctx.Items["UserEmail"]` is populated) and
after `app.UseRouting()`/`UsePathBase()` (so the path is already stripped of any reverse-proxy
prefix):

```csharp
app.Use(async (ctx, next) =>
{
    var segments = ctx.Request.Path.Value?.Split('/', StringSplitOptions.RemoveEmptyEntries) ?? [];
    if (segments is not ["api", "projects", var projectId, ..])
    {
        await next();
        return;
    }
    var store = ctx.RequestServices.GetRequiredService<ProjectStore>();
    if (OwnershipCheck(store.GetProject(projectId), ctx, iamOptions != null) is { } denied)
    {
        await denied.ExecuteAsync(ctx);
        return;
    }
    await next();
});
```

Key properties that make this structurally different from the round-1 helper:
- It keys off the RAW REQUEST PATH, not endpoint metadata or a per-route opt-in call — a brand
  new `app.MapPost("/api/projects/{id}/whatever", ...)` route is covered automatically, with
  no line added inside that handler.
- Registration ORDER in `Program.cs` relative to the `app.MapGet/Post/...` calls does not
  matter for correctness. In ASP.NET Core's minimal-hosting model, `app.Use(...)` middleware
  runs in the order it's *registered*, but endpoint execution itself is always the last step
  in the pipeline regardless of where in the source file the `Map...` calls appear — so this
  single middleware, added once near the top of the file, intercepts every route mapped
  anywhere below it.
- It naturally covers READS too (`GET /api/projects/{id}` had no check at all before this),
  not just the writes the round-1 helper targeted.
- The 3 old manual call sites (and their now-unused `HttpContext ctx` handler parameters) were
  deleted — leaving them in would have been harmless but would have re-created the appearance
  of an opt-in pattern for the next person reading the file.

## A related gap the review didn't name: the list endpoint

`GET /api/projects` (no `{id}` segment) returned every project's full `ProjectInfo` — including
`OwnedByEmail` and settings — to any authenticated caller, regardless of ownership. The
middleware above structurally cannot cover this route (there's no id to check against). Since
it's the same field and a 6-line fix, it was folded into the same PR rather than filed as a
separate follow-up:

```csharp
app.MapGet("/api/projects", (ProjectStore store, HttpContext ctx) =>
{
    var all = store.ListProjects();
    if (iamOptions is null) return Results.Ok(all);
    var caller = ctx.Items["UserEmail"] as string ?? "";
    return Results.Ok(all.Where(p => p.OwnedByEmail is null
        || string.Equals(p.OwnedByEmail, caller, StringComparison.OrdinalIgnoreCase)));
});
```

Judgment call worth naming explicitly: this is scope adjacent to, not identical to, the task's
literal framing ("wie een projectid kent" — whoever knows a project id). A list endpoint leak
doesn't even require knowing an id. Given the fix was small, obviously in the same spirit as
the field already being added, and directly related to the "before the first external login"
hard boundary the task itself states, it was safer to close it in the same pass than to leave
a known, adjacent, easily fixable hole for a future review round to catch (which would just
bounce the task again, per the DEFERRED-SCOPE FOLLOW-UP MUST BE FILED pattern in
`jengowork-task-dispatch` prompts — scope creep silently deferred is worse than scope creep
fixed).

## Verifying "a test that fails as soon as an endpoint routes around it" — for real

The task's own Definition of Done explicitly asked for a test with this property. The round-1
tests (`ProjectOwnershipTests.cs`) tested a *duplicated* copy of the ownership logic in
isolation — by construction, no route could ever fail that test, since the test never touched
a route at all.

The round-2 fix instead walks the app's REAL registered route table at runtime via
`EndpointDataSource`, using a `WebApplicationFactory<Program>` integration test:

```csharp
services.GetRequiredService<EndpointDataSource>().Endpoints
    .OfType<RouteEndpoint>()
    .Where(e => e.RoutePattern.RawText == "/api/projects/{id}"
             || (e.RoutePattern.RawText?.StartsWith("/api/projects/{id}/") ?? false))
```

For every endpoint this finds (~90, once GET/POST/PUT/PATCH/DELETE variants are counted), the
test fills the route template (`{id}` → a real project owned by "owner@test", any other
`{param}` → a dummy value — never reached, since the middleware denies before any handler
resolves it) and asserts a non-owner gets 403 and the owner never does. This is strictly
stronger than a hand-maintained list of routes to check: a future new route is exercised
automatically with zero maintenance to this test file, because `EndpointDataSource` reflects
whatever is registered at the moment the test runs, not a snapshot written when the test was
authored.

**The verification step that actually mattered:** before trusting the test, the middleware was
temporarily disabled (`await next();` with the real body commented out) and the test suite was
re-run. It failed, correctly flagging 90+ unprotected routes by name. Then the middleware was
restored and the suite passed clean (223/223). This "break it on purpose, confirm the test
catches it, put it back" step is what turns "I wrote a test" into "I confirmed the test has
teeth" — a test that would pass whether or not the guard exists is worse than no test, because
it creates false confidence. Restoring cleanly required a real backup file
(`cp Program.cs /tmp/Program.cs.bak`, verified to exist before mutating) — not a diff/patch
round-trip — since the point was to prove the CURRENT committed code (not a reconstruction of
it) makes the test pass.

## Generalizable pattern

1. **An opt-in per-handler authorization call in a Minimal-API-style codebase (no
   controllers/attributes/route groups) will always under-cover a large or growing route
   table** — the fix is a single choke point keyed on the request path (middleware) or route
   metadata, not a longer list of call sites. See also
   [[sinema-ownership-check-coverage-3181]] for the family this belongs to
   (`PARALLEL-IMPLEMENTATION-PATH-UNGATED`, `GATE-CONFIGURATION-WRITE-PATH-UNPROTECTED`).
2. **A "test that fails when an endpoint routes around a guard" is only real if it walks the
   ACTUAL registered route table, not a hand-maintained list of routes the author remembered
   to include** — `EndpointDataSource` (or the equivalent route-introspection API in another
   framework) is the mechanism; a hardcoded list of URLs in the test file has exactly the same
   coverage-gap failure mode as the hardcoded list of call sites in the production code.
3. **Never trust a new regression test without breaking the thing it's supposed to catch and
   confirming the test goes red.** A green test suite after adding a "should deny X" test
   proves the ALLOW path works; it says nothing about whether the DENY path is actually wired
   up unless you've seen it fail once.
