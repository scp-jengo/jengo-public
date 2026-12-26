---
title: A partial human answer to a multi-decision needs-input gate requires an incremental description update, not a skip or a full re-refinement
task: JengoWork board 3 task 598, 2026-08-28
---

## What happened

Task 598 ("Bouw klant-takenbord met prijsindicatie, urenbundels en supervisie-gate voor
AI-Programmeerteam") was dispatched as a fresh `backlog` refinement job. Live GET showed
`status.status: "backlog"` (orderindex 0) — below `refined`'s orderindex, so the strict
LIVE-STATUS GUARD didn't fire. Per the LOW-END BLIND SPOT branch, reading the comment
thread anyway (mandatory regardless of orderindex) showed:

1. A prior session (2026-08-26) had already written a complete Definition-of-Ready spec and
   posted a comment naming THREE open decisions blocking `refined` status: which
   execution machine/infra + budget for per-client isolation, which payment provider (and
   which entity invoices), and whether TaskManager (a single-maintainer internal tool) is
   the right host for a paid client product.
2. the owner replied same-day (2026-08-28): "ook dit moet in de task manager zelf. de billing
   is iets wat we later doen." — answering 2 of the 3 (hosting: build in TaskManager itself;
   billing: defer, out of scope for this task) but leaving the execution-machine/budget
   question untouched.

Live status had drifted back to `backlog` (orderindex 0) despite this real prior work and
partial resolution — the same re-queue-to-floor pattern as
`backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md`.

## Why the existing needs-input reconciliation doc didn't quite cover this

`backlog-livestatus-guard-needs-input-reconciliation-not-just-code-verification-585.md`
covers the case where the open question is still **genuinely unanswered** — the correct
action there is to NOT touch the description at all (it's already correct) and just
restate the still-open question in a comment, then `PUT status=needs input`.

Task 598 is a third variant: the owner answered **some but not all** of a multi-item
decision gate. Treating this as "still unanswered, skip untouched" would leave the spec
stating open questions that are no longer open (misleading future readers and risking a
future session re-asking the owner something he already answered). Treating it as "fully
answered, move to refined" would be wrong too — the remaining unanswered item (execution
machine + budget for isolated per-client compute) is a genuine live-infra/budget judgment
call, not something an agent should resolve by assumption.

## The extension

When a needs-input decision gate receives a **partial** answer:
1. Identify exactly which named decisions were answered and which weren't (don't assume a
   short reply resolves everything just because it's the only reply).
2. PUT an updated description: fold the resolved decisions into Solution/Done-when/Technical
   notes as settled facts, and narrow Technical notes' open-question line to only the item(s)
   still genuinely open. This is a real, deliberate description PUT (not a skip) because the
   spec content has materially changed — but it's additive/corrective, not the destructive
   "guessing a rewrite" case pitfall #8 warns about, because the underlying facts (the owner's
   own words) are known with certainty.
3. Post ONE comment summarizing what was resolved and what remains open, so the resolution
   is visible without reading the full thread.
4. `PUT status=needs input` (not `refined` — one real blocker remains; not left in `backlog`
   — that misrepresents "no refinement has happened" and would cause the next BACKLOG-workflow
   dispatch to redo this same analysis from scratch).

This is the "partial-resolution" sibling of task 585's "still fully open, don't touch"
branch and the LOW-END BLIND SPOT's general "status floor doesn't mean no progress"
principle — same root cause (status drifted to the floor while real progress sits in
comments), different resting action because the progress here is a partial answer, not zero
answer or full answer.

## Reuse

On any `needs input` task with a comment thread naming multiple (2+) blocking decisions,
always check EVERY reply comment against EACH named decision individually — a single short
reply can resolve a subset while leaving others untouched. Update the spec to reflect
exactly that subset, no more, no less.
