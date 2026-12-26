---
title: EF Core InMemory does not auto-populate navigation properties
source: task 869cyxfx1 — BatchFixControllerTests re-include
type: pattern
date_integrated: 2026-04-19
tags: [ef-core, testing, in-memory-database, dotnet, gotcha]
relevance_to_jengo: Test seeding pattern that silently fails: a test passes "compile" but the SUT's null-guard against the navigation entity short-circuits the code path being tested.
---

# EF Core InMemory does not auto-populate navigation properties

## Core Claim

When a test seeds an entity via the foreign-key column only (e.g. `new Page { WebsiteId = website.Id, ... }`), the EF Core **InMemory provider** does NOT auto-populate the navigation property (`page.Website`). A subsequent query `await _context.Pages.Include(p => p.Website).FirstOrDefaultAsync(...)` will return the page with `Website == null`. Any production guard like `if (page?.Website != null)` will silently skip the code path the test was meant to cover, and the test will green-pass while testing nothing.

The relational provider (SQL Server / SQLite) populates the navigation correctly because it actually performs the JOIN. InMemory does not — it has no concept of foreign-key resolution; navigations live or die based on what was set at insert time.

## Mechanism

EF Core's InMemory provider stores entities in a Dictionary keyed by primary key. `.Include(...)` is a no-op against this store unless the navigation property was explicitly set on the tracked entity. There is no relational engine doing the JOIN.

## Symptom

Test compiles. Test runs. Test passes. But the assertion that fires inside an `if (page.Website != null)` branch is silently skipped. Coverage tools cannot detect this because the code is reached but the inner branch isn't.

## Fix

In any test seeder that creates an entity whose SUT will `.Include(...)` a navigation, set both sides:

```csharp
private async Task<Page> SeedTestPage(Website website, ...)
{
    var page = new Page
    {
        WebsiteId = website.Id,
        Website = website,           // <-- explicit nav assignment
        ...
    };
    _context.Pages.Add(page);
    await _context.SaveChangesAsync();
    return page;
}
```

Pass the entity, not the id. This forces every caller to have the parent entity in scope, which is usually what the test wants anyway.

## Implications for Jengo

When reviewing or writing .NET test PRs that touch:
- EF Core controllers using `.Include(p => p.SomeNavigation)`
- Followed by a null-guard on the navigation
- With seed helpers that take just an `int parentId`

…flag the seeder as suspect. The test may be silently bypassing the production code path. This is a higher-priority review item than usual because it manifests as a passing-but-vacuous test.

## Connections to Existing Knowledge

- Related: any "compile-only" test pattern (e.g. tests that mock everything and assert nothing meaningful) — same family of false-confidence test smells.
- Adjacent to `feedback_misattributed_integration_tests.md` (pre-existing memory): both are about tests that don't measure what they claim.
- Sibling failure mode, same underlying identity-map mechanism: [[ef-inmemory-test-seed-via-root-context-masks-service-scope-update]] — that doc is about a test's own STALE READ (via an already-tracked entity) masking a real update, the mirror image of this doc's stale/missing navigation on first read.

## Actionable Takeaways

1. **Code review heuristic:** EF InMemory + `.Include(...)` + nav-null-guard + seeder-takes-int → check if nav is set explicitly.
2. **When writing test seeders:** prefer entity arguments over id arguments. The compile-time signature forces correct setup.
3. **When a test passes but coverage of an `if (nav != null)` branch is suspiciously low**, this is the first place to look.
