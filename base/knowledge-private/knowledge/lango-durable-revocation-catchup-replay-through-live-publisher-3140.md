---
title: Durable catch-up for a push-based revocation system, without a new event log or per-subscriber idempotency code
source: Lango task 3140, PR #19 (<github-org>/lango)
type: pattern
date_integrated: 2026-09-16
tags: [lango, revocation, push-vs-poll, durability, idempotency, fail-closed, adr-0014, adr-0015]
relevance_to_jengo: Reusable pattern for any push-based notification system Jengo builds or fixes - closing a "disconnected subscriber missed the push" gap is a repeated shape of problem, and the two shortcuts here (reuse an existing durable field instead of a new table; replay through the live publisher instead of hand-writing idempotency) generalize well beyond this one task.
---

# Durable catch-up for a push-based revocation system

## Core Claims

1. A "disconnected subscriber missed a push notification" gap does not need a dedicated
   event-sourced log to close, if the underlying domain entity already durably records the
   fact the notification was about (here: `Lease.RevokedAt`, already written to the DB before
   the broadcast, per the existing `LeaseService.RevokeAsync` ordering). The durable catalog is
   just a query over that existing field.
2. Idempotent redelivery does not need to be hand-coded per subscriber if the catch-up
   mechanism replays missed events through the *exact same* publish/subscribe interface the
   live transport uses. Every subscriber that is already safe against a duplicate live
   notification (because "revoked twice" or "kill an already-dead session" must already be
   safe against ordinary races) is, for free, safe against catch-up redelivering the same
   notice.
3. Bounded retention for this class of problem is often just a query filter, not a cleanup
   job: a revocation only needs to be redelivered while the thing it revoked could still be
   mistakenly honoured. Once that thing has independently expired, dropping the revocation
   from the catch-up response costs nothing (the expiry check refuses it anyway).
4. The correct failure mode for an unreachable durable store, per a fail-closed design (Lango's
   ADR 0014), is to let the read failure propagate out of the catch-up call untouched - not to
   catch it and return "no revocations found." Those two are indistinguishable to a naive
   caller, but only one of them is actually true, and conflating them silently regresses to
   the exact in-memory-only behaviour the durable catalog exists to fix.

## Key Concepts

- **Push, not poll** (ADR 0015): a revocation is delivered proactively rather than discovered
  on the next scheduled check, because the poll interval *is* the exposure window.
- **Catch-up**: the durable half of a push system - what a subscriber reads on reconnect to
  learn what it missed while disconnected, bounded by "since my last known-good checkpoint."
- **Fail closed** (ADR 0014): an infrastructure failure (here, the durable store being
  unreachable) must produce a denial/failure, never quietly fall back to a weaker guarantee.

## Architecture / Mechanism

```
LeaseService.RevokeAsync
  -> writes Lease.RevokedAt to DB (durable, ordered first)
  -> IRevocationPublisher.PublishAsync (live fan-out to whoever is subscribed right now)

RevocationCatchUp.CatchUpAsync(since)
  -> IRevocationCatalog.ListSinceAsync(since)   [reads the SAME durable field, filtered
                                                  to still-valid leases]
  -> for each missed notice: IRevocationPublisher.PublishAsync(notice)   [same call a live
                                                  push would make - existing subscribers
                                                  (RevocationEnforcer, SshSessionSupervisor)
                                                  need zero changes]
  -> returns a new checkpoint, captured BEFORE the fetch ran (so a notice that lands mid-fetch
     is never skipped, at worst redelivered next time - safe because redelivery is idempotent)
```

No new table. No new idempotency logic in either subscriber. The catch-up component is
~100 lines and the two subscribers are literally untouched.

## Implications for Jengo

- When closing a "disconnected/offline consumer missed a live event" gap in any system Jengo
  builds (WhatsApp bridge reconnects, a dashboard's WebSocket reconnect, a webhook consumer
  that was down), check first: (a) does the domain entity already durably record the fact in
  question, avoiding a new event log entirely; (b) can catch-up be modeled as "replay through
  the same publish call a live event would use," avoiding new idempotency code in every
  consumer.
- When a fail-closed requirement is in the task's "how to review" section but there is no live
  process/host yet to wire a hard gate into (as here - `Lango.Proxy.Ssh` has no `Program.cs`),
  the honest scope is: make the primitive's own contract fail closed (propagate, don't
  swallow) and document that the actual gate belongs to whichever future task builds the host.
  Don't invent a fake host just to have somewhere to put a gate.

## Connections to Existing Knowledge

- Sibling to the general "fail closed on infra failure" principle already encoded for other
  Lango tasks (see prior Lango knowledge docs on ADR 0014/0022 break-glass) and to the
  ADR-driven incremental build style of this repo (a task closes exactly the gap its own ADR
  names, no more).

## Actionable Takeaways

- Before designing a new durable store for a "redeliver what was missed" problem, grep for an
  existing field that already durably records the same fact - reuse beats a parallel source of
  truth.
- Route catch-up replay through the live publish path, not a bespoke apply-directly-to-state
  method - it buys idempotency for free from whatever safety the live path already has.
