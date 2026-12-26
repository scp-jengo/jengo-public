---
title: BackgroundService batch tick with one trailing SaveChangesAsync loses the whole batch on a concurrent delete race
task: 1460 (jengomail, PR #7, OutboxService)
---

## Pattern

A .NET `BackgroundService` tick loop that processes N due items and calls
`SaveChangesAsync()` **once, after the whole loop**, is not atomicity-safe against a
concurrent request that deletes one of those rows mid-tick (e.g. an "undo"/"cancel"
endpoint using `ExecuteDeleteAsync` on the same table). EF Core's default row-count
check makes the final `UPDATE ... WHERE Id = X` for the deleted row affect 0 rows,
which throws `DbUpdateConcurrencyException` regardless of whether an explicit
concurrency token is configured — this is EF Core's baseline behavior, not an opt-in
feature.

The dangerous part: that single exception aborts the **entire batch's**
`SaveChangesAsync` call, not just the one conflicting row. Every other item in the
same tick that already had its real side effect performed (here: an actual SMTP send)
never gets its "sent"/"done" status persisted. If the outer catch only logs a warning
(the common pattern for a resilient BackgroundService tick), the next tick re-queries
the same "still pending" rows and **re-performs the side effect** — a real duplicate
send, not a hypothetical.

## Detection

Grep any `BackgroundService`/scheduled-tick service for:
1. A `ToListAsync()` (or similar) pulling multiple due/pending rows into one batch.
2. A per-item side effect (network call, external API, SMTP, webhook) inside a loop
   over that batch.
3. Exactly ONE `SaveChangesAsync()` call after the loop, rather than per item.

Then check whether any endpoint elsewhere in the same codebase can delete or otherwise
invalidate one of those rows out from under the tick — an undo/cancel/retract endpoint
on the same table is the classic trigger.

## Verification technique

This doesn't need Playwright or a live server — a tiny throwaway console app
referencing the target project via `<ProjectReference>`, using two separate
`DbContext` instances against the same SQLite file, reproduces it in under a minute:
context A loads+tracks a row (simulating the tick), context B does the
`ExecuteDeleteAsync` (simulating the concurrent cancel), then context A's
`SaveChangesAsync()` is shown to throw `DbUpdateConcurrencyException` live. Far more
convincing than static reasoning about EF's row-count semantics, and fast enough to
run inline during a review session.

## Fix direction

Claim each item atomically before performing its side effect — an
`ExecuteUpdateAsync` flipping status (e.g. `queued` → `sending`) with a `WHERE Status
== "queued"` filter, checking rows-affected == 1 before proceeding. Skip the item if
the claim fails (it means a concurrent cancel/delete won the race — correct, safe
outcome). Persist each item's own final outcome with its own `SaveChangesAsync`
(or otherwise isolate failures per item), so one item's conflict can never roll back
or block every other item in the same batch.

## Cross-reference

Same root shape as [[review-idempotency-gate-tied-to-record-not-action-success-474]]
(a side effect already performed but never durably recorded due to an error path) —
different trigger (concurrent delete vs. a downstream API failure), same consequence
(the side effect silently repeats on the next cycle).
