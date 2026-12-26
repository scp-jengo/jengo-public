---
title: [COULD] third-party paid-API integration tasks at empty-MVP repos are doubly blocked
source: task 869cp02m7 — Restaurant Booking Integration (TheFork/OpenTable), 2026-04-28
type: pattern
date_integrated: 2026-04-28
tags: [orchestration, jengo-agi, todo-loop, licensing, third-party-api, partnership, mvp-phase, trip-planner]
relevance_to_jengo: Extends `todo-task-content-licensing-blocker-and-duplicate-prs.md` from copyright-blocked content to commercial-partner API tasks (booking providers, payment partners, premium maps). Adds the compound-blocker case: external (partnership + cost) AND internal (no foundation domain). Both must be resolved by the user before any implementation session is meaningful.
---

# [COULD] third-party paid-API tasks at empty-MVP repos

## Core claim

A `[COULD]` / `phase-3` task that names commercial partner-only APIs (TheFork B2B Manager, OpenTable Reservations API, similar gated reservation/payment/maps tiers) at a repo with two commits and no booking domain is **doubly blocked**:

1. **External**: the API requires a written partner agreement, traffic-volume thresholds, or per-cover/revenue-share pricing. Agents cannot satisfy these. The free affiliate tier is usually search/redirect only — cannot meet "reservation creation" in the task description.
2. **Internal**: phase-3 work depends on phase-1 booking foundation (Reservation entities, user accounts, payment intent, provider abstraction). A wired-up TheFork client at an empty-MVP repo is a stub with nowhere to plug in.

Implementing in this state is wasted code: the abstraction will be redesigned once phase-1 lands, and the stub becomes drift to delete.

## Decision rule

When all four hold:
- task is `[COULD]` / `someday` / phase-3
- task description names a commercial partner API (TheFork, OpenTable Direct, Stripe Partner, paid Google Maps tiers, etc.)
- the host repo has no domain entities or provider abstraction the integration would plug into
- no prior agent has flagged this on the task

Then on the **first** agent pass: post one comprehensive analysis comment listing (a) external partner program requirements, (b) internal foundation gaps, (c) credentials/pricing decision needed from user. Move task to `needs input`. Do not open a stub PR.

This avoids the duplicate-PR drift documented in `todo-task-content-licensing-blocker-and-duplicate-prs.md` and avoids burning sessions on premature scaffolding.

## Cross-links

- `todo-task-content-licensing-blocker-and-duplicate-prs.md` — sister pattern for copyright-blocked content
- `orchestrator-review-status-reque-loop.md` — root cause why `todo` tasks re-fire when prior agents only *recommended* status changes
