---
title: seo-god backend has two DbContexts — `dotnet ef migrations add` fails without `--context`
source: JengoWork task 1517 (SEO God, 2026-09-04)
type: pattern
date_integrated: 2026-09-04
tags: [ef-core, migrations, seo-god, dotnet-ef, dbcontext]
relevance_to_jengo: mechanical gotcha for any future seo-god migration; generalizes to any repo that embeds a second library's DbContext (here: Hazina.Auth.Identity)
---

# seo-god: `dotnet ef migrations add` needs `--context SEOGod.Infrastructure.Data.SEOGodDbContext`

## Core fact

`backend/SEOGod.API` wires in TWO `DbContext` types via its project references:
`SEOGod.Infrastructure.Data.SEOGodDbContext` (the app's own context — this is
almost always the one you want) and `Hazina.Auth.Identity.Data.ApplicationDbContext`
(pulled in transitively by the Hazina auth/identity library dependency).

Running the standard migration command without `--context` fails with no other
diagnostic than:

```
More than one DbContext was found. Specify which one to use. Use the '-Context'
parameter for PowerShell commands and the '--context' parameter for dotnet commands.
```

It does NOT say which two contexts it found, so it's easy to assume something is
broken rather than realize this is expected and just needs the flag.

## Fix

```
dotnet ef migrations add <Name> \
  --project "backend/SEOGod.Infrastructure/SEOGod.Infrastructure.csproj" \
  --startup-project "backend/SEOGod.API/SEOGod.API.csproj" \
  --context SEOGod.Infrastructure.Data.SEOGodDbContext \
  --output-dir Migrations
```

If unsure of the exact context name, `dotnet ef dbcontext list` (same
`--project`/`--startup-project` flags) prints both discovered contexts by full
name first — cheaper than guessing.

## Also note

- `backend/` has no `.sln` file at all (checked while diagnosing this) — build/test
  each project directly by `.csproj` path (`dotnet build "<path>/SEOGod.API.csproj"`),
  not `dotnet build` from the `backend/` directory.
- This repo has TWO separate xUnit test projects that must both be run for any
  change — see the existing `seo-god-dual-test-project-hidden-regression-332-pr834.md`
  (found and confirmed still applicable this same session: `backend/SEOGod.Tests`
  1050/1050 and `backend/tests/SEOGod.Tests.Unit` 891/891 both needed a full run).
