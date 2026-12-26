# Shared scoped DbContext makes a reconciliation loop's status+credit atomic — not a second double-credit window

Task 338 (SEO God, PR #815) had a real double-credit race flagged in a prior review round:
`PaymentReconciliationService.ReconcilePendingPaymentsAsync`'s batch loop credited tokens for a
Stripe payment without re-checking the payment was still "pending" immediately before crediting,
so a webhook landing mid-loop (or an overlapping run of the same Hangfire job) could double-credit.
That was fixed correctly: `await context.Entry(payment).ReloadAsync()` right before crediting, plus
a `[DisableConcurrentExecution(timeoutInSeconds: 30)]` guard on the job method.

While re-reviewing the fix, a second hypothesis came up worth ruling out before approving: the loop
sets `payment.Status = "completed"` on the tracked entity, then calls
`tokenBalanceService.AddPurchasedTokensAsync(...)`, and only calls `context.SaveChangesAsync()`
once, *after* the entire `foreach` loop finishes. That looked like it could leave a crash window —
if the process dies after `AddPurchasedTokensAsync` persists the token credit but before the
loop's own trailing `SaveChangesAsync()` commits `payment.Status = "completed"`, a restart would
re-fetch the same payment as still "pending," pass the `ReloadAsync()` check (nothing else changed
it), and credit it a second time.

That hypothesis was wrong, and tracing it down matters as a general check: `TokenBalanceService`
takes `SEOGodDbContext _context` via constructor injection, and both it and
`PaymentReconciliationService` resolve their `SEOGodDbContext` from the *same* `IServiceScope`
(`scope.ServiceProvider.GetRequiredService<...>()` for both, one scope per job run) — so they are
the literal same DbContext instance. `AddPurchasedTokensAsync`'s own internal
`_context.SaveChangesAsync()` call flushes *every* tracked change in that context, not just the
`TokenTransaction`/`TokenBalance` entities it directly touches — including the already-modified
`payment.Status`/`CompletedAt`/`ExternalPaymentId` set earlier in the same loop iteration. So the
token credit and the payment-status update land in the exact same database transaction, with no
crash window between them. The loop's own trailing `SaveChangesAsync()` is only load-bearing for
the "expired" branch, which never calls `AddPurchasedTokensAsync` at all.

**Generalized check:** before flagging a "loop does A internally-saved side-effect, then batches
the row's own status update to a later SaveChanges call" pattern as a crash-window double-action
risk, confirm whether the side-effect's own service and the loop's own DbContext are resolved from
the *same DI scope* — if so, EF Core's SaveChanges flushes the whole change tracker atomically
regardless of which specific save call triggers it, and the hypothesized window doesn't exist. Only
flag it as real if the side-effect uses a *separate* DbContext/scope (e.g. `IServiceScopeFactory`
creating a fresh scope per item, or an out-of-process call with its own transaction).

See also [[payment-reconciliation-batch-loop-missing-immediate-precredit-recheck-338]] (the real
bug this fix addressed) and [[seo-god-token-pricing-webhook-reconciliation-338-pr815-changes-requested]].
