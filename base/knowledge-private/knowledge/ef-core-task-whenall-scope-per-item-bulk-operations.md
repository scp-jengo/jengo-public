---
title: EF Core bulk operations — Task.WhenAll requires a fresh DbContext per item
source: seo-god task 869ceckdr (Bulk Operations Manager), backend/SEOGod.Services/BulkOperationsService.cs
type: pattern
date_integrated: 2026-08-03
tags: [ef-core, dotnet, concurrency, dependency-injection, testing, seo-god]
relevance_to_jengo: "Recurring implementation shape (bulk publish/optimize/delete, bulk import, batch AI calls) across every ASP.NET Core + EF Core project Jengo touches. Getting this wrong produces an intermittent 'instance of entity type ... is already being tracked' crash that only reproduces under real concurrent load, not in a naive single-request test."
---

# EF Core bulk operations — Task.WhenAll requires a fresh DbContext per item

## Core Claims

1. A single `DbContext` instance is not thread-safe. Firing `Task.WhenAll` over N items that all close over the *same* injected `DbContext` throws "instance of entity type ... is already being tracked by another instance" under real concurrency (confirmed independently twice in this codebase: `BlogController.GenerateIdeas`, pre-existing comment; this task's `BulkOperationsService`).
2. The fix is not to abandon parallelism — it's to give each parallel unit of work its own DI scope, so each gets its own `DbContext` instance, backed by the same underlying database/connection pool.
3. This codebase already had the correct idiom in `BackgroundJobService`/`AlertDetectionService`/`ChangeDetectionService` etc: constructor takes `IServiceProvider`, each job method does `using var scope = _serviceProvider.CreateScope(); var context = scope.ServiceProvider.GetRequiredService<SEOGodDbContext>();`. The bulk-operations task just needed the same idiom applied *per parallel item* instead of per top-level job invocation.
4. A per-item try/catch inside the `Task.WhenAll` projection (not around the whole `Task.WhenAll` call) is what gives "skip failed items, continue with the rest" — catching outside `Task.WhenAll` would abort the whole batch on the first exception via `AggregateException`.

## Key Concepts

- **Scope-per-item**: `postIds.Select(async id => { using var scope = provider.CreateScope(); ... })` — the scope (and its resolved `DbContext`) is created and disposed entirely within one item's async lambda, so N concurrent lambdas never share one `DbContext`.
- **DI-container test harness (not mocks) for scope correctness**: mocking `IServiceScopeFactory`/`IServiceScope` to unit-test this pattern proves nothing about whether scoping is actually correct — the mock just returns whatever you told it to. The real test is building a genuine `ServiceCollection` with `AddDbContext<T>(... UseInMemoryDatabase(sharedName) ...)` (Scoped by default) plus mocked leaf dependencies (`IWordPressService`, `IBlogPostGenerator`), calling `.BuildServiceProvider()`, and exercising the real `CreateScope()` calls. If the scoping were wrong (e.g. a shared `DbContext` field), this harness reproduces the "already tracked" exception on the same InMemory database name; if it's right, it silently works — same signal a production run would give, just fast and hermetic.

## Architecture / Mechanism

```csharp
var itemTasks = postIds.Select(async postId =>
{
    using var scope = _serviceProvider.CreateScope();      // fresh DbContext, fresh scoped services
    try
    {
        var context = scope.ServiceProvider.GetRequiredService<SEOGodDbContext>();
        // ... do the per-item work against `context` ...
        return (postId, error: (string?)null);
    }
    catch (Exception ex)
    {
        return (postId, error: ex.Message);                 // per-item catch, not around Task.WhenAll
    }
});
var results = await Task.WhenAll(itemTasks);
```

## Implications for Jengo

- Whenever a ClickUp task's spec says "process items in parallel using Task.WhenAll" against an EF Core `DbSet`, check first whether the containing controller/service already injects a bare scoped `DbContext` (most controllers do) — if so, the bulk/batch service needs `IServiceProvider` instead, not the controller's `DbContext` passed through.
- Grep the target codebase for an existing "already being tracked" comment or a `BackgroundJobService`-style class before designing from scratch — if the pattern already exists once in the codebase (as it did here), mirror it exactly rather than inventing a new concurrency idiom.
- When writing the test for this shape, resist the instinct to mock `IServiceScopeFactory` — build a real minimal `ServiceCollection` instead. It's barely more code and it's the only version of the test that can actually fail if the implementation is wrong.

## Connections to Existing Knowledge

- Companion pattern from the same task: when a ClickUp task's own spec sections contradict each other (e.g. "Delete (soft delete)" stated twice in the functional/UI spec vs. "Migration: No database changes" in the Impact section), prefer the more specific, repeated functional requirement over a boilerplate impact-assessment line — especially when the more specific requirement is also the objectively safer/more correct engineering choice (soft delete > hard delete for a bulk destructive action with its own confirmation-dialog requirement).

## Actionable Takeaways

- Default bulk-operation service shape going forward: constructor takes `IServiceProvider`; a private `RunAsync<T>(items, name, Func<IServiceScope, T, Task> action)` helper wraps the scope-per-item + per-item-catch + result-aggregation boilerplate once, and each public method (`PublishAsync`, `DeleteAsync`, etc.) is a one-line call into it. Keeps every future bulk-operation method safe by construction instead of relying on each author remembering the DbContext gotcha.
