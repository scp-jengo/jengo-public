---
title: Removing the code that registers a Hangfire recurring job does not stop the job
type: pattern
tags: [hangfire, background-jobs, deployment, persistence]
---

# Hangfire recurring job removal

`RecurringJob.AddOrUpdate(id, ..., cron)` stores the definition in Hangfire's persistent SQL store, and it survives restarts. Deleting the C# that called `AddOrUpdate("auto-publish", ...)` does not stop the job in production: the entry persisted from a previous deploy is still there, and Hangfire keeps firing it.

## Fix

In the same deploy that removes the registration, evict the stale entry on startup:

```csharp
RecurringJob.RemoveIfExists("auto-publish");
```

Put it inside `ApplicationStarted.Register(...)`, next to the other `AddOrUpdate` calls. `RemoveIfExists` is idempotent and safe to leave in.

## Generalization

Any persistent registry where code only writes definitions (Hangfire recurring jobs, Quartz triggers, scheduled-task seeders, feature-flag seeders) behaves this way: removing the seed code is not removing the seeded state. Always pair the deletion with an explicit remove in the same deploy. It is the same shape as database migrations: a table you stop referencing is not a table that has been dropped.
