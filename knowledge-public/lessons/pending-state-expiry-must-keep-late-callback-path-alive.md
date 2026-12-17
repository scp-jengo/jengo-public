---
title: Expiring a PENDING payment state must keep the late-callback path alive
type: pattern
---

# Expiring a PENDING payment state must keep the late-callback path alive

A mobile-money commission settlement waits in `PENDING` until the gateway calls back. Both callback handlers start with `if (settlement.status !== "PENDING") return;` as an idempotency guard. The obvious fix for stuck rows, "mark stale PENDING rows REJECTED so the user can retry", turns that guard into a money-dropping bug: a callback arriving late for an expired row is silently ignored, so the user has paid and is never credited.

Pattern when adding an expiry to any state that waits on an async external result:
1. Grep every handler that keys on that state for a "not in the waiting state, ignore" guard. Each is a place where a late result is dropped once expiry exists.
2. Make system expiry distinguishable from a genuine terminal failure (a marker note or a nullable `expiredAt`), so a late PAID result can still be applied while a late FAILED result stays ignored.
3. A late paid result needs a double-settle rule: apply it only if the underlying charges are still outstanding, otherwise route it to human review as a duplicate payment.

Acceptance should state the invariant directly: a payment that completed but whose callback was late or lost is never silently dropped.
