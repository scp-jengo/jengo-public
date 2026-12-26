---
title: Composite urlId resolver cross-tenant IDOR + FirstOrDefaultAsync int-vs-int? gotcha
source: JengoWork review task, multi-tenant .NET controller, 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [security, idor, ef-core, multi-tenancy, csharp, code-review-checklist]
relevance_to_jengo: recurring class of bug across every multi-tenant .NET controller Jengo touches — a shared "resolve external id -> internal id" helper is a natural place to skip tenant scoping because it looks like pure parsing, not a security boundary
---

# Composite urlId resolver cross-tenant IDOR + FirstOrDefaultAsync int-vs-int? gotcha

## Core Claims

1. A private "parse this external composite id into an internal database id" helper
   (`page-123` -> `Pages.Id`) is exactly as security-critical as the public endpoint that calls
   it, but reads like plumbing — reviewers (and the original author) instinctively check the
   *endpoint's* `[Authorize]` attribute and stop there, missing that the endpoint only
   authenticates the caller, never authorizes *which row* they may reach.
2. `Where(x => x.WordPressId == externalId).Select(x => x.Id).FirstOrDefaultAsync()` on a
   `Task<int>` (non-nullable) silently returns `0`, not `null`, when no row matches. Any caller
   comparing the result to `null` (`if (pageId == null) return NotFound()`) never trips for a
   genuinely-missing id — only `Task<int?>` shapes (`Select(x => (int?)x.Id)`) round-trip a
   real absence back out of EF Core.
3. Both bugs can exist independently, but they compound: even after adding tenant scoping to
   the `Where` clause, forgetting to also fix the `int` vs `int?` projection means a
   cross-tenant / not-found request still resolves to `0` and gets passed downstream instead of
   producing the intended 404.

## Key Concepts

- **Shared resolver as an unguarded trust boundary**: any method used by 2+ public endpoints
  that turns an attacker-controlled string into a primary key is a single point where a missing
  ownership check leaks across every caller at once — fixing it once fixes all call sites, but
  missing it once breaks all of them too.
- **The `int`/`int?` FirstOrDefaultAsync trap**: `IQueryable<int>.FirstOrDefaultAsync()` returns
  `default(int)` = `0` on an empty sequence; `IQueryable<int?>.FirstOrDefaultAsync()` returns
  `null`. A C# switch expression mixing `await ...FirstOrDefaultAsync()` int-typed arms with a
  `_ => null` fallback arm compiles fine (int implicitly widens to int?) and hides the bug
  completely until you specifically test the not-found path.

## Architecture / Mechanism

In one multi-tenant controller, three endpoints shared one private resolver that did:
```csharp
"page" => await _context.Pages
    .Where(p => p.WordPressId == wordPressId)
    .Select(p => p.Id)
    .FirstOrDefaultAsync(),
```
The resolver applied no tenant/owner filter at all, so the lookup was not scoped to the caller's own data.

Fix pattern (reusing an existing per-repo current-user/admin helper convention already used elsewhere in the same codebase):
```csharp
var isAdmin = IsAdmin();
var userId = GetCurrentUserId();
...
"page" => await _context.Pages
    .Where(p => p.WordPressId == wordPressId && (isAdmin || p.Website.UserId == userId))
    .Select(p => (int?)p.Id)
    .FirstOrDefaultAsync(),
```
The `(int?)p.Id` cast is not cosmetic — without it the scoping fix alone does NOT produce a 404
for a cross-tenant request; it silently resolves to `0` and continues.

## Implications for Jengo

- When reviewing or writing ANY controller method named `ParseXxx`, `ResolveXxx`,
  `GetXxxId(string externalId)` — treat it as a security-relevant chokepoint. Check: (a) does it
  filter by the current tenant/user, not just parse; (b) does its "not found" path actually
  return a value the caller's null-check will catch.
- Before trusting any `Select(p => p.Id).FirstOrDefaultAsync()` (or `.SingleOrDefaultAsync()`)
  on a non-nullable projection anywhere in a .NET codebase, check what the caller does with a
  `0`/`default` result — it is very rarely intentional.
- When multiple public endpoints share one private lookup helper, fixing the helper fixes every
  call site in one PR — worth grepping for other callers before scoping a security fix narrowly
  to the one endpoint named in a bug report.

## Connections to Existing Knowledge

- [[jengowork-task-put-description-utf8-mojibake-task397]] and other JengoWork operational
  gotchas are unrelated mechanically but the same "trusted convention that silently
  misbehaves on the untested path" shape.
- Multi-tenant SaaS pattern generally: see the base controller's website-lookup helper for
  the established admin-bypass-else-owner-scoped convention this fix reused rather than
  inventing a new one — always check for an existing per-repo scoping helper before writing a
  bespoke one.

## Actionable Takeaways

- Add "does every id-resolution helper scope by tenant?" as an explicit line item when
  reviewing/auditing any multi-tenant .NET controller, not just the specific endpoint named in a
  bug report — the same controller had several other endpoints with the identical unscoped-id pattern, filed as a follow-up task rather than folded into the PR. Write paths are more severe than the read path that was reported, so audit those first.
- When writing a regression test for an IDOR fix, always include a `git stash` sanity check
  proving the new tests fail against the pre-fix code — a test that would have passed either
  way proves nothing about the fix.
