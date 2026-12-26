---
title: TaskManager tests — forcing a specific numeric-ID collision via direct DbContext renumbering
source: task 3681 (JengoWork board 3, TaskManager)
type: pattern
date_integrated: 2026-09-19
tags: [taskmanager, testing, xunit, ef-core, sqlite, id-collision, webapplicationfactory]
relevance_to_jengo: reusable technique for any TaskManager regression test that needs two records whose auto-increment ids collide in a specific way (substring, digit-run, off-by-one), not just "any two distinct ids"
---

# TaskManager tests — forcing a specific numeric-ID collision via direct DbContext renumbering

## Core Claims
1. `GitHubTestFactory` (and other `WebApplicationFactory<Program>`-based test factories in `TaskManager.Api.Tests`) create a fresh SQLite file per test, so `WorkItem.Id` values are sequential starting near 1 — they will not naturally reproduce a specific numeric relationship (e.g. one id being a digit-run substring of another).
2. `factory.Services.CreateScope().ServiceProvider.GetRequiredService<AppDbContext>()` gives direct, synchronous access to the same SQLite file the running app uses, from inside the test method, with no interference from the app's own per-request scoping (each HTTP call opens its own fresh `AppDbContext`).
3. `db.Database.ExecuteSqlInterpolatedAsync($"UPDATE WorkItems SET Id = {newId} WHERE Id = {oldId}")` renumbers a just-created item to an arbitrary target id, safely, as long as no other row yet references that item's id as a foreign key (true for a freshly created item with no comments/checks/children).

## Key Concepts
- **Sequential test-DB ids vs. crafted collision ids:** a test asserting behavior for "two ids in a specific numeric relationship" (substring, prefix, off-by-one, adjacent digit runs) cannot rely on the natural creation order once more than a couple of items are needed — either pad with many throwaway creates to reach a target id, or directly renumber via SQL. Renumbering is far cheaper (no wasted HTTP round trips) and keeps the test's intent explicit in code (`$"9{idA}3"` directly shows the constructed collision).

## Architecture / Mechanism
Applied in `GitHubApiTests.Branch_matching_requiresStandaloneTaskId_notPartOfLongerDigitRun`:
1. Create item A via the normal API (`CreateItemAsync`), capturing its real id.
2. Create item B via the normal API, capturing its original id.
3. Renumber B's id to `int.Parse($"9{idA}3")` — a longer number containing A's id as a digit run flanked by other digits on both sides, exactly mirroring a real-world collision (task 1732 vs. task 217325).
4. Exercise the real HTTP endpoint (`GET /api/items/{id}/github`) for both A and B against a shared `TestHttpEndpoint` body queue, and assert each panel shows only its own branch.

## Implications for Jengo
Any future TaskManager task needing a specific id-to-id numeric relationship in a test (substring collisions, ordering edge cases, boundary ids) should reach for this renumber-via-`ExecuteSqlInterpolatedAsync` pattern rather than either (a) padding with dozens of throwaway `CreateItemAsync` calls to walk the sequence to a target value, or (b) inventing a parallel/duplicate `TestHttpEndpoint`-body helper that doesn't go through the real endpoint at all.

## Connections to Existing Knowledge
- Sibling to the existing TaskCheckApiTests pattern of using `factory.Services.CreateScope()` + `GetRequiredService<AppDbContext>()` to mutate state directly for test setup (see other TaskManager knowledge notes referencing `TaskCheckApiTests.cs`).
- Same repo's `TestHttpEndpoint.BodySequence` FIFO-queue convention (one body per outbound HTTP call, dequeued in call order) is required knowledge to sequence the branches/compare/PR-search calls correctly across two back-to-back panel fetches in one test.

## Actionable Takeaways
- When a TaskManager regression test's Done-when explicitly names a numeric relationship between two entity ids (not just "two distinct records"), default to direct `AppDbContext` renumbering via `ExecuteSqlInterpolatedAsync` inside a `factory.Services.CreateScope()` block, immediately after creating the record through the normal API.
