---
title: EF Core InMemory does not auto-populate navigation properties
type: pattern
tags: [ef-core, testing, in-memory-database, dotnet, gotcha]
---

# EF Core InMemory does not auto-populate navigation properties

## Core claim

When a test seeds an entity via the foreign-key column only (`new Page { WebsiteId = website.Id }`), the InMemory provider does not populate the navigation property. A later `Include(p => p.Website)` returns the page with `Website == null`. Any production guard such as `if (page?.Website != null)` silently skips the code path the test was meant to cover, and the test goes green while testing nothing. Relational providers (SQL Server, SQLite) fill the navigation because they perform the JOIN; InMemory is a dictionary keyed by primary key and `Include` is a no-op unless the navigation was set on the tracked entity.

## Symptom

The test compiles, runs and passes, but the assertions inside the `if (nav != null)` branch never run. Coverage tools cannot see it because the outer code is reached.

## Fix

Set both sides in the seeder, and pass the entity rather than the id:

```csharp
private async Task<Page> SeedTestPage(Website website)
{
    var page = new Page { WebsiteId = website.Id, Website = website };
    _context.Pages.Add(page);
    await _context.SaveChangesAsync();
    return page;
}
```

## Review heuristic

InMemory plus `Include(...)` plus a null-guard on the navigation plus a seeder that takes only an id: treat the seeder as suspect, because the test may be vacuous. When coverage of an `if (nav != null)` branch is suspiciously low, look here first.
