---
title: Proving an EF Core optimistic-concurrency fix through real HTTP endpoints - inject the competing write from a SaveChangesInterceptor
source: JengoWork task 3961 (<github-org>/taskmanager PR #165, TaskManager.Api.Tests/WorkItemPlacementConcurrencyApiTests.cs)
type: pattern
date_integrated: 2026-09-23
tags: [ef-core, concurrency, testing, sqlite, xunit, race-condition]
relevance_to_jengo: a race fix with no deterministic reproduction is unreviewable; this makes "the loser is rejected" a normal red/green test
---

# Deterministic race tests for EF Core concurrency tokens

## The problem
The window between a request's read and its `SaveChanges` is milliseconds wide; a test cannot hit it
on purpose, so race fixes tend to ship with only a "sequential writes still work" test - which passes
before AND after the fix and proves nothing.

## The pattern (works through the real ASP.NET pipeline, not just two DbContexts)
1. Test factory subclass adds `services.ConfigureDbContext<AppDbContext>(o => o.AddInterceptors(interceptor))`
   (EF Core 9+, `ConfigureDbContext` layers onto the app's own `AddDbContext`).
2. `SaveChangesInterceptor.SavingChangesAsync`: if the context has a `Modified` entity of the raced
   type, `Interlocked.Exchange` a one-shot `Func<Task>` out of a field and await it. The one-shot
   exchange is what stops the competing write's own save (which passes through the same interceptor)
   from re-triggering it.
3. The armed action opens its OWN scope/DbContext and commits the "winner" (here: a cross-board
   move). By then the request under test has already read the row and is about to commit.
4. Assert: HTTP 409, the winner's state intact, none of the loser's columns leaked, the loser's
   audit/activity rows rolled back (one SaveChanges = one transaction), and the reader-facing GET agrees.

Also worth adding: a plain two-DbContext test (both read, one commits, the other's `SaveChanges`
throws), and an ORDERING trick - assert the consistency invariant BEFORE asserting the exception, so
the unpatched run fails with the corruption itself ("task is on board 2 but its lane 8 belongs to
board 1") rather than a bare "no exception thrown".

## Companion checks that earned their keep
- A control test that sequential, non-stale writes still succeed and that only the intended writes
  bump the token (an int token must be bumped by hand on SQLite - there is no rowversion).
- A legacy-schema test (drop the column, reboot on the same file) when the project self-heals schema
  with guarded `ALTER TABLE` instead of migrations; mutation-check it by disabling the ALTER.

## Reuse
Any entity with two or more endpoints that read-modify-write related columns of an invariant no DB
constraint enforces. See [[taskmanager-board-move-race-no-concurrency-token-3961]] for the concrete case.
