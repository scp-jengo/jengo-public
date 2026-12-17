---
title: A multi-tenant background job feeds a per-tenant limit the platform-wide count
type: pattern
---

# A multi-tenant background job feeds a per-tenant limit the platform-wide count

A scheduled job selected due items across every tenant and passed the platform-wide total as the "proposed batch size" into a guard whose limit (for example 10) is meant to cap one tenant's batch. As soon as the due items across all tenants in one tick exceeded the limit, every item for every tenant was deferred. Deferred items stayed scheduled and were re-selected next run, so the same or a larger total reproduced and publishing stalled permanently for all tenants.

Principle: any guard defined per tenant (per site, customer or account) must be fed a per-tenant number. A cross-tenant job that computes one aggregate and hands it to every tenant's check turns one tenant's overflow into an outage for all, and when blocked items re-enter the next run unchanged the stall is self-reproducing.

Fix: group the due items by tenant and evaluate the guard per group; make sure deferred items do not starve behind a permanently exceeded aggregate.

Test gap: a single-tenant fixture never exposes this. Include a multi-tenant test where tenant A alone is under the limit and the total across tenants is over it, and assert tenant A's items are still processed.
