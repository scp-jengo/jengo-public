---
title: Same-scope DbContext: a nested SaveChanges flushes the whole change tracker, so there is no crash window
type: lesson
tags: [engineering, review, process]
---

# Same-scope DbContext: a nested SaveChanges flushes the whole change tracker, so there is no crash window

A payment reconciliation job loops over pending payments, sets `payment.Status = "completed"` on the tracked entity, calls a token service that credits the balance and saves, and only calls its own `SaveChangesAsync()` after the loop. It looked like a crash window: if the process dies after the credit is persisted but before the status is saved, a restart would credit again.

That hypothesis was wrong. Both the job and the token service resolved their DbContext from the same DI scope, so they share one instance. The service's internal `SaveChangesAsync()` flushes every tracked change in that context, including the already-modified payment status. Credit and status land in one database transaction.

Check before flagging this pattern: are the side-effecting service and the loop using the same DI scope and DbContext? If yes, the window does not exist. It is real only if the side effect uses a separate context or scope (for example a fresh scope per item) or an out-of-process call with its own transaction.

The real bug in the same review was a missing re-check immediately before crediting; the fix was `Entry(payment).ReloadAsync()` plus a disable-concurrent-execution guard on the job.
