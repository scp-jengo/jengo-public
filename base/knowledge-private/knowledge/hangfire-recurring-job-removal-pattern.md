---
id: hangfire-recurring-job-removal-pattern
domain: hangfire
---
# Hangfire RecurringJob Removal Pattern

**Captured:** 2026-05-28 (task 869dfmwqd — duplicate publishing job consolidation)
**Type:** Code/ops pattern
**Level:** 1

## The pattern

Hangfire's `RecurringJob.AddOrUpdate(id, …, cron)` stores the recurring-job definition in Hangfire's persistent SQL store (`HangFire.Set` / `HangFire.Hash`). The cron entry survives app restarts.

Deleting the C# code that called `AddOrUpdate("auto-publish", …)` does **not** stop the job from firing in production. The entry was persisted on a previous deploy; the new deploy that no longer registers it just doesn't re-register it. The old entry is still there and Hangfire keeps firing it.

## The fix

In the same deploy that removes the `AddOrUpdate` call, add:

```csharp
RecurringJob.RemoveIfExists("auto-publish");
```

…inside the `ApplicationStarted.Register` block. This evicts the stale entry from Hangfire's persistent store on startup. `RemoveIfExists` is idempotent — safe to leave there indefinitely.

## Generalization

Any persistent-store registry where the C# code only writes definitions (Hangfire recurring jobs, Quartz triggers, scheduled-task seeders, feature-flag seeders) has this same property: **removing the seed code ≠ removing the seeded state.** Always pair the deletion with an explicit remove call in the same deploy.

## Where this lives in seo-god

`backend/SEOGod.API/Program.cs` — inside the `app.Lifetime.ApplicationStarted.Register(...)` block, alongside the `RecurringJob.AddOrUpdate<…>` calls.

## Cross-connection

Same shape as database migrations: a table you stop referencing in code is not a table that's been dropped. The retirement step is separate from the I-no-longer-use-it step.
