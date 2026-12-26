---
title: Mocked service hides scoped-DbContext race in parallel controller calls
source: task 869ck0tek (seo-god BlogController.GenerateIdeas) — 2026-04-18
type: pattern
date_integrated: 2026-04-18
tags: [ef-core, dbcontext, concurrency, unit-testing, aspnetcore, false-positive-tests]
relevance_to_jengo: Direct — recurring false-green pattern in .NET code review. Jengo repeatedly approves "fixed" PRs that still crash in production because the test suite mocks the service whose internals cause the race.
---

# Pattern: Mocked service hides scoped-DbContext race in parallel controller calls

## Shape

1. Controller fires N parallel calls via `Task.WhenAll` over a service (e.g. `_blogGenerator.GeneratePostAsync`).
2. The service is **scoped** and holds a reference to the request's **scoped `DbContext`**.
3. Inside the service: `_context.X.Add(...)` + `await _context.SaveChangesAsync()` (and/or `FindAsync` that tracks an entity).
4. Tests mock the service (`Mock<IBlogPostGenerator>`). The mock returns a POCO — no DbContext ever touched, concurrency never reproduced.

## Symptom (production)

Intermittent 500s with messages like:

> The instance of entity type 'AiValidationFailure' cannot be tracked because another instance with the same key value for {'Id'} is already being tracked.

Or variants: `A second operation was started on this context instance before a previous operation completed.` — both are the same underlying root cause: **DbContext is not thread-safe, and `Task.WhenAll` ran two of its operations at the same time.**

## Why mocked tests pass

The mock replaces the entire service. The controller's test exercises `Task.WhenAll` correctly, each mock call resolves independently, and everything succeeds. The DbContext is never mutated concurrently in the test path — **but it is in production**, because the real service writes to it.

This is the specific failure mode of PR #390 on task 869ck0tek: the suite had 5 tests covering every guard branch and the happy path, all passing. The bug was in code the tests never executed.

## Two valid fixes

1. **Serialize.** Replace `Task.WhenAll` with `for (int i = 0; i < count; i++) await service.Call(...)`. Correctness > latency. Each slot still gets its own try/catch so partial failures don't kill the batch. This is the fix shipped for 869ck0tek — simplest, smallest diff, zero new infrastructure.
2. **Scope-per-task with `IDbContextFactory`.** Each parallel task creates its own `DbContext` via `await using var ctx = factory.CreateDbContextAsync()`. Preserves parallelism but requires refactoring the service to accept a factory or a per-call context. Worth the cost only when latency is the dominant concern.

Do **not** "fix" by wrapping each call in a `SemaphoreSlim` — that's just serialization with extra steps and is easier to regress.

## Regression-test pattern

Since mocking the service hides the bug, the test must assert the **concurrency contract** explicitly. Count the in-flight invocations of the mock and assert max == 1 when the contract is "must serialize":

```csharp
var inFlight = 0;
var maxInFlight = 0;
var gate = new object();
_mockService.Setup(s => s.Call(...))
    .Returns(async () =>
    {
        lock (gate) { inFlight++; if (inFlight > maxInFlight) maxInFlight = inFlight; }
        await Task.Delay(20); // force overlap if parallel
        lock (gate) { inFlight--; }
        return FakeResult();
    });

await controller.Action(...);
maxInFlight.Should().Be(1);
```

`Task.Delay` is load-bearing: without it, the first mock call completes synchronously and nothing overlaps. With it, any parallel implementation trivially fails the assertion.

## Detection heuristic (for code review and Jengo's watchdog)

Scan for this combination in the same method body:

- `Task.WhenAll(` or `.Select(async ...).ToList()` / `Parallel.ForEachAsync`, AND
- any invocation that writes to a scoped `DbContext` (or calls a scoped service that obviously does).

If both are present, the method is either already racing or one refactor away from it. Flag it at review time.

## Related

- `concurrent-agent-tmp-collisions.md` — sibling pattern: sharing mutable state across parallel processes without namespacing. Same root cause class (implicit single-owner resource, parallel use).
- `default-branch-verification.md` — another "tests passed, prod failed" pattern where the verification path differed from production.
