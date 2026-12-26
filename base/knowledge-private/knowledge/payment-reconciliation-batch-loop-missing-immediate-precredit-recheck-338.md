---
name: payment-reconciliation-batch-loop-missing-immediate-precredit-recheck-338
description: "Review pattern: a new Stripe/payment reconciliation batch job that reads a list of 'pending' records once and credits them in a loop can double-credit if it doesn't re-check each record's status immediately before crediting, even when it shares a DbContext instance and even when a sibling request-scoped method in the same file already established this exact idempotency guard."
metadata:
  type: project
  node_type: memory
---

Confirmed 2026-09-01, task 338 (seo-god) / PR #815 review: `PaymentReconciliationService.ReconcilePendingPaymentsAsync`
(new Hangfire recurring job, added to fix a real 2026-08-26 incident where a completed Stripe
checkout was never credited because Stripe TEST mode had zero webhook endpoints registered)
queries all payments with `Status == "pending"` once into a list, then loops over them making a
Stripe API call per payment and crediting tokens (`ITokenBalanceService.AddPurchasedTokensAsync`)
whenever Stripe reports `PaymentStatus == "paid"` — with no re-check of `payment.Status` immediately
before the credit call.

**Why this is a real gap, not just theoretical:** the exact same file (`PaymentController.cs`) already
has THREE call sites doing near-identical Stripe-reconciliation-and-credit logic
(`SyncCheckoutSession`, `CancelCheckoutSession`, the `checkout.session.completed` webhook handler),
and all three explicitly re-check `payment.Status != "pending"` immediately before crediting — the
codebase's own documented idempotency guard (see the doc comment on `CreditCompletedPaymentAsync`:
"Callers must check Status != 'completed' first — that check is the idempotency guard against
duplicate webhooks/callbacks"). The new batch job is the ONE caller that skips this check, precisely
because it reads its whole worklist upfront rather than checking-then-acting per record inline.

**Concrete race:** payment sits pending past the job's grace period (10 min) because a webhook was
delayed (Stripe retries delivery for hours after a transient failure — this is exactly the failure
class the job exists to catch). At T, the job's batch query loads it as "pending". Before the job's
loop reaches this specific record (it processes payments sequentially, each with a real Stripe API
round-trip), the delayed webhook FINALLY arrives on a separate request/DbContext, credits the tokens,
and marks it "completed". The job's in-memory copy is stale (never refreshed mid-loop), so when the
loop reaches it, it calls Stripe again, sees "paid" again, and credits AGAIN — with no
DB-level uniqueness guard to catch the duplicate. The same root cause also allows two overlapping runs of the SAME
recurring job (if one run is still processing when the next tick fires) to double-credit each
other's worklist.

**Why a diff-only/test-only read misses it:** the PR's own 6 new unit tests are all single-payment,
sequential, no-concurrent-writer scenarios — this bug is invisible to any test that doesn't inject a
concurrent write between the batch query and the credit call. A green build + full test suite pass
(confirmed independently in review: 1021/1021, only a pre-existing unrelated failure) says nothing
about it.

**Fix pattern:** before crediting inside a batch-processed loop, re-check the record's current status
(reload the entity, or re-query it, or use an atomic conditional `UPDATE ... WHERE Status='pending'`
and only credit if it affected a row) — mirroring whatever check-immediately-before-act idiom already
exists elsewhere in the same codebase for the identical entity. Don't trust an upfront batch SELECT's
snapshot to still be valid by the time a per-record side effect fires, especially when each iteration
does a slow I/O call (external API, in this case) that widens the race window far beyond a single
request's normal duration.

**Generalization:** this is the batch/background-job variant of the well-established
check-then-act idempotency guard pattern. Whenever a new recurring/batch job in ANY codebase
duplicates the *purpose* of an existing per-request reconciliation endpoint (both settle the same
kind of pending external-payment state), diff the batch job's credit-application code against the
existing endpoint's own idempotency guard — the batch job's "read many, then act on each in a loop"
shape is structurally more prone to dropping that guard than a copy-paste of the endpoint's logic
would suggest.
