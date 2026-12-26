---
title: Explicit human-deferral parking ticket ("someday") vs. self-gating measured-signal tracking ticket
source: JengoWork task 3206 (a client Insights, board 2, 2026-09-10)
type: pattern
date_integrated: 2026-09-10
tags: [clickup-refinement, jengowork, a client-insights, status-selection, someday]
relevance_to_jengo: refines the existing `refined`/`someday`/`needs input` guidance in refinement-self-gating-deferred-work-tracking-ticket.md — that doc's "default to refined, don't invent someday" rule does NOT apply when a real `someday` status exists on the list AND the ticket explicitly asks for it.
---

# Explicit human-deferral parking ticket vs. self-gating tracking ticket

## Core Claims

1. `refinement-self-gating-deferred-work-tracking-ticket.md` says default to `refined`, not a
   "novel status (`someday`)" — but that rule is scoped to tickets gated on OBJECTIVE MEASURED
   SIGNALS (traffic volume, row count). It explicitly reasons that `needs input`/novel statuses
   are for human judgment calls, and a measured-signal gate isn't one.
2. A DIFFERENT ticket shape exists: a ticket whose own text is a direct instruction from a human
   ("not now, in the future... please move to the someday lane") relayed by the filing agent.
   This is a human JUDGMENT deferral, not a measured-signal gate — and critically, THIS list
   (JengoWork board 2 / a client Insights) has a REAL `someday` custom status
   (`GET /api/v2/list/2` → orderindex 4, directly after `refined`'s 3). Using it here is not
   "inventing" anything — it's honoring an explicit instruction against a real, board-specific
   status that exists for exactly this purpose.
3. Rule of thumb: before defaulting to `refined` on a self-referential "park this" ticket, always
   `GET /api/v2/list/{list_id}` first — if a `someday` (or equivalent parking) status exists AND
   the ticket text explicitly asks to land there, honor it. Only fall back to `refined` when no
   such status exists on the list, or the ticket's deferral is a measured-signal gate rather than
   a bare human "not now."

## Key Concepts

- **Self-gating tracking ticket** (existing pattern): Done-when items are objectively unmet
  until a measured trigger fires; correct status is `refined` because gating is not a the owner
  judgment call.
- **Explicit-deferral parking ticket** (this pattern): the whole point of the ticket is "hold
  this idea, don't act until a human says go" — a real judgment-based park, and the correct
  resting status is whatever board-specific parking lane exists for that purpose (`someday` on
  this board), set explicitly rather than defaulted to `refined`.
- Still fully passes VALUE/EFFORT/INTENT_CONFIDENCE requirements — a parked ticket is not exempt
  from scoring. Intent_confidence can legitimately be HIGH here even though no code will be
  written soon, because the ask is a direct quote from the human, not an inference.

## Architecture / Mechanism

Refined description still follows the normal Problem/Solution/Done-when/How-to-test/How-to-review/
Technical-notes shape, but every "unparked" Done-when item is explicitly conditioned
("(once unparked) ..."), and the top Done-when item is the parking gate itself ("Deliberately
parked - no implementation work starts without an explicit go-ahead from the owner"). Technical
notes still cite concrete files/components (per this board's i18n Definition of Ready) so the
ticket is immediately actionable the moment it's unparked, without a second research pass.

## Implications for Jengo

- Don't mechanically apply "always `refined`, never invent a status" — check the actual list's
  status set first. The self-gating-ticket doc's guidance was correct for ITS ticket shape but
  is not a blanket rule against ever using a non-`refined` resting status.
- A `[SOMEDAY]`-prefixed title (or similar bracket convention) filed by Jengo itself, citing "gate-
  blocked at creation" for a parking status, is a strong signal this shape applies — look for the
  matching real status on the list before assuming `refined` is the only valid target.

## Connections to Existing Knowledge

- `refinement-self-gating-deferred-work-tracking-ticket.md` — the sibling case this pattern is
  distinguished from (measured-signal gate vs. human judgment deferral).
- `jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md` — the 4-field PUT
  (description+value+effort+intent_confidence together) reliably keeps the task at `backlog`
  instead of auto-advancing to `refined`, which is exactly the behavior needed here before the
  explicit follow-up status PUT to `someday`.

## Actionable Takeaways

- On any ticket whose title/body signals "park this for later" (bracket tags, explicit "not now"
  language, "gate-blocked at creation into X" phrasing), `GET` the list's status set before
  drafting, and prefer an explicit board-specific parking status over defaulting to `refined`
  when the ticket's own text asks for it.
