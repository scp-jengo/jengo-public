---
title: Payment reconciliation batch loops must re-check each record's status immediately before crediting
type: pattern
---

# Payment reconciliation batch loops must re-check each record's status immediately before crediting

Review pattern. A new recurring job fixed a real incident where a completed checkout was never credited because the payment provider's test mode had no webhook endpoint registered. It queried all payments with status "pending" once into a list, then looped: one provider API call per payment, and a credit of tokens whenever the provider reports "paid". It did not re-check the record's status right before crediting.

Why that is a real gap: the same code base already had three request-scoped paths doing near-identical reconcile-and-credit logic (a sync endpoint, a cancel endpoint, the webhook handler), and all three re-check the status first. While the batch loop awaits the provider for payment 1, a webhook or user-triggered sync can credit payment 2, and the loop then credits it again. Sharing a DbContext instance does not help if the entity was already loaded into the list.

Rules:
- Idempotency must be enforced at the moment of the side effect: re-read the row (or use an atomic conditional update `WHERE status = 'pending'` and check affected rows) immediately before crediting.
- Prefer a single shared "settle payment" method used by every path, so the guard cannot be forgotten in the next path.
- Add a test that interleaves a webhook credit between the list read and the loop iteration.
