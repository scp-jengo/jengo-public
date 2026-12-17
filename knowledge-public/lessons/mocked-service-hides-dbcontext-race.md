---
title: A mocked service hides a scoped-DbContext race in parallel controller calls
type: pattern
---

# A mocked service hides a scoped-DbContext race in parallel controller calls

Shape:
1. A controller fires N parallel calls via `Task.WhenAll` over a service.
2. The service is scoped and holds the request's scoped `DbContext`.
3. Inside the service: `_context.X.Add(...)` plus `await SaveChangesAsync()` (or a tracking `FindAsync`).
4. Tests mock the service, so no DbContext is ever touched and the concurrency never reproduces.

Production symptom: intermittent 500s such as "The instance of entity type X cannot be tracked because another instance with the same key value is already being tracked" or "A second operation was started on this context instance before a previous operation completed". Root cause: DbContext is not thread-safe.

The suite can have full guard-branch and happy-path coverage and still pass, because the mock replaces exactly the code that races. If the contract is "must serialize", assert it: count in-flight invocations of the mock and assert the maximum is 1. `Task.Delay` inside the mock is load-bearing, otherwise the first call completes synchronously and nothing overlaps.

Review heuristic: flag any method body that combines `Task.WhenAll` / `Parallel.ForEachAsync` / `.Select(async ...)` with an invocation that writes to a scoped DbContext. Same family as sharing mutable state across parallel processes without namespacing.
