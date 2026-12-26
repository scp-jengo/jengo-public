# Expiring a PENDING payment state must keep the late-callback path alive (a client-ride 4055)

**Date:** 2026-09-24 | **Task:** JengoWork 4055 (board 42, a client-ride) | **Depth:** Level 1-2 (engineering pattern)

## The trap
a client-ride's STK commission settlement sits in `PENDING` until the gateway calls back. Both callback handlers
(`handleStkCallback`, `handleJengoCommerceCallback`) open with `if (settlement.status !== "PENDING") return;` as their
idempotency guard. The ticket's obvious fix, "mark stale PENDING rows REJECTED so the driver can retry", turns that
guard into a money-dropping bug: a callback that arrives late for an expired row is silently ignored, so the driver has
paid M-Pesa and is never credited. The ticket's own Done-when ("a payment that completed but whose callback was lost is
never silently dropped") is only reachable if the guard is changed too.

## Pattern
When adding an expiry to a state that waits on an async external result:
1. Grep every handler that keys on that state for a "not in the waiting state, ignore" guard. Each one is a place a late
   result gets dropped once expiry exists.
2. Make system-expiry distinguishable from a genuine terminal failure (marker note or a nullable `expiredAt`), so a late
   PAID result can still be applied, but a late FAILED result stays ignored.
3. A late paid result needs a double-settle rule: apply only if the underlying charges are still outstanding, else route to
   human review as a duplicate payment. Never settle twice, never drop.
4. Expire and settle updates must be compare-and-set on the waiting state (`updateMany where status PENDING`) so the
   sweeper and the callback cannot both win.
5. Lazy expiry alone (only on the user's next attempt) never reconciles a user who paid and does not retry; pair it with a
   short periodic sweep.
6. An unverified status-query route means "cannot ask" must fail toward human review, not toward rejection.

## Context facts (a client-ride)
- The gateway provider's status-query method exists only on one branch and is unused; its route is unverified, so
  "cannot ask" must be handled as in point 6.
- Direct Daraja has no STK Query implemented; Safaricom always sends a timeout result so it is the less exposed path.
- Description cap trap again: first draft of the refined spec was 3037 chars against a 2485 cap; the PUT script's length
  gate (throw before any write) kept the live task untouched until the draft fit.

