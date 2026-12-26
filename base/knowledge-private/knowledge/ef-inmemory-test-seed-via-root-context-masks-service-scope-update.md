---
title: "EF Core identity-map staleness in tests: pre-seeding via the cached root DbContext masks a service's own scoped-DbContext update, producing a false test failure"
source: task 771 — SEO God Directory/Listicle Citation Tracker
type: pattern
date_integrated: 2026-08-26
tags: [ef-core, entity-framework, in-memory-provider, xunit, testing, identity-map, gotcha, seo-god]
relevance_to_jengo: SEO God's background-job-style services (DirectoryCitationService, AiVisibilityService, ListicleCitationService, and any future "*AllWebsitesAsync" Hangfire service) all follow the same "each per-website method calls `_serviceProvider.CreateScope()` and resolves its own DbContext" convention. Their unit tests all resolve a single cached DbContext from the ROOT test ServiceProvider for seeding and assertions. That combination has a specific, non-obvious failure mode this task hit and fixed.
---

# EF Core identity-map staleness in tests: pre-seeding via the cached root DbContext masks a service's own scoped-DbContext update

## Core Claim

When a test does ALL of the following:
1. Resolves `SEOGodDbContext` directly from the ROOT test `ServiceProvider` (not a scope) — the established pattern in this codebase's `BuildServiceProvider()` test helpers, since a Scoped service resolved straight from root is cached as a single instance for that provider's lifetime,
2. Seeds an entity (e.g. a `ListicleSource` row) through THAT root context,
3. Calls a service method that internally does `_serviceProvider.CreateScope()` and mutates + saves that SAME row via a DIFFERENT, freshly-resolved DbContext instance,
4. Then reads the row back via the ROOT context again to assert on it —

...the assertion sees the STALE, ORIGINAL values from step 2, not the update from step 3. The underlying InMemory *store* was updated correctly (a fresh scope with no tracked entities queries the store for real) — but the root context's change tracker already has that primary key in its identity map from step 2, and by default EF Core's identity resolution returns the EXISTING TRACKED INSTANCE for any query matching an already-tracked key, discarding whatever the query just fetched from the store. This is documented, intentional EF Core behavior ("if the context is already tracking an entity with that key, the tracked instance is returned rather than the value from the database"), not a bug — but it produces a **false NEGATIVE test result**: the test fails as if the service silently no-oped, when the service actually worked correctly.

## Symptom (confirmed this session)

Three `ListicleCitationServiceTests` cases (`CheckListingStatusForWebsiteAsync_Marks{Listed,NotListed,CheckFailed}...`) all failed with `Expected: Listed, Actual: Unknown` (the enum's default value) even though a debug probe proved:
- the seeded row genuinely existed with the expected `WebsiteId` and a null `ListingCheckedAt`,
- the SAME query the service runs, executed manually against a fresh `CreateScope()`, found and would have matched that row.

The service's own try/catch never even threw (which would have set `CheckFailed`, not left `Unknown`) — the loop body's mutations simply never round-tripped back to the tracked object the test was reading.

## Why this doesn't affect the sibling tests it was modeled on

`DirectoryCitationServiceTests` and `AiVisibilityServiceTests` (the templates this task's test file was copied from) don't hit this, because in their affected tests the entity being asserted on (`DirectoryListing`, `BrandMention`, a newly-created `AiVisibilityRun`) is CREATED by the service itself inside its own scope — never pre-seeded via the root context first. The root context has never tracked that primary key before the post-call read, so the query is a genuine first-time fetch from the store, not an identity-map hit. The staleness only bites when a test pre-seeds an entity of the SAME type/key it later re-queries after a scoped mutation — which `ListicleCitationServiceTests` needed to do, since `CheckListingStatusForWebsiteAsync` operates on EXISTING rows rather than creating new ones.

## Fix

Add `.AsNoTracking()` to any post-service-call read-back query in a test, whenever the test pre-seeded that same row before invoking the service:

```csharp
var context = sp.GetRequiredService<SEOGodDbContext>();
var source = await context.ListicleSources.AsNoTracking().SingleAsync(s => s.WebsiteId == 1);
```

`.AsNoTracking()` bypasses the identity map entirely — the query always reflects the store's current state, which is what a post-mutation assertion actually wants.

## How this was actually found

Not by inspection — the bug was invisible on read (the service code and the test both looked correct in isolation). Diagnosed by adding a temporary `[Fact]` that threw an `Exception` carrying interpolated diagnostic values (row counts, a manually-replicated version of the service's own query run against a fresh `CreateScope()`, and the post-call read values) — `dotnet test --filter` on just that one fact surfaced everything needed in one run. The manual replicated query finding the row (proving the store WAS updated) while the real assertion still saw the stale value was the discriminating signal that pointed at identity-map staleness rather than a real service bug. The temporary diagnostic fact was deleted before the final commit — it existed only to produce evidence for this debugging pass, not to widen the test suite.

## Implications for Jengo

- **Test-writing rule for this codebase's "`_serviceProvider.CreateScope()` per call" service family:** before asserting on an entity after calling such a service, ask "did THIS TEST already load/seed a row with this same primary key through the root/shared context earlier?" If yes, either (a) add `.AsNoTracking()` to the read-back query, or (b) assert on the object the service itself returned (when it returns the mutated entity directly, as `ListicleCitationService.UpdateSubmissionStatusAsync` does) rather than re-querying at all — no requery, no staleness risk.
- **A misleading debugging trap:** the symptom (`Actual: Unknown`, the enum default) looks exactly like "the query that finds rows-to-process returned zero rows" or "an exception was silently swallowed before any field was set." Both of those were the first two hypotheses tried and ruled out before the identity-map explanation was found. When a service's mutation appears to be a no-op in a test but a manually-replicated version of its own query (run fresh) finds the target row, suspect READ staleness in the test's assertion, not a bug in the service's WRITE path.
- **Applies to any future SEO God service following this same convention** (a "*AllWebsitesAsync" Hangfire entry point whose per-website method creates its own scope) whenever its test needs to seed a PRE-EXISTING row and then verify the service's in-place UPDATE to that row, as opposed to verifying a newly-CREATED row.

## Connections to Existing Knowledge

- Same underlying mechanism as [[ef-navigation-fixup-leaks-tracked-entity-into-json-response]] and [[ef-inmemory-navigation-not-autopopulated]] — EF Core's change-tracker identity resolution, deduplicating entities by primary key within one DbContext's lifetime. That doc is a PRODUCTION leak (fixup populates a navigation that then serializes); the InMemory-navigation doc is a TEST false-positive-via-missing-navigation; this doc is a TEST false-negative-via-stale-tracked-values — three distinct-polarity consequences of the exact same identity-map mechanism. Worth reading together as the complete map of ways EF Core's per-DbContext-instance identity resolution can surprise you, in both directions (over-populating in prod, over-trusting stale state in tests).
- [[ef-identity-map-captured-reference-mutated-in-place-1331]] — a fourth polarity, the inverse of this doc's stale-requery bug: a captured "before" local variable isn't a snapshot at all, it's a live handle, and a LATER mutating call through a differently-named reference to the same row is visible through it immediately with no requery needed to trigger the surprise.

## Actionable Takeaways

1. When writing a unit test against a "CreateScope() per call" service in this codebase, and the test pre-seeds a row of the SAME entity type the service will mutate, use `.AsNoTracking()` on every post-call read-back query — make it a reflex, not something to debug into after a confusing failure.
2. Prefer asserting on a service method's own DIRECT RETURN VALUE over re-querying via the test's DbContext whenever the method returns the mutated entity — it sidesteps the whole class of staleness risk.
3. When a service mutation looks like a silent no-op in a test (default/zero value where an updated value was expected), and the service has NO code path that would produce that exact default on failure, suspect the test's own read, not the service's write — write a throwaway diagnostic `[Fact]` that manually replicates the service's query in a fresh scope to check whether the store itself has the expected data before concluding the service is broken.
