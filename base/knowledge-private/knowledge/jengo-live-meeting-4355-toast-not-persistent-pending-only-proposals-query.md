---
title: jengo-live-meeting has TWO differently-scoped "Proposals" UIs sharing one accept endpoint
source: task 4355, PR #86 review (<github-org>/jengo-live-meeting)
type: pattern
date_integrated: 2026-09-30
tags: [jengo-live-meeting, review-pattern, pending-only-query, ephemeral-ui-state, ac-verification]
relevance_to_jengo: prevents future reviewers of this repo from approving a "show the filed task link" fix that only works as a transient toast
---

# jengo-live-meeting: pending-only Proposals query vs. full-history Drafts viewer

## Core claim

`jengo-live-meeting` has **two UI surfaces both effectively called "Proposals"**, backed by
the *same* accept/reject endpoint (`POST /api/past-meetings/:filename/drafts/:id/:action` →
`handleDraftDecision` in `server.js`) but **two different read paths** with opposite
persistence behavior once an item is decided:

1. **Per-meeting Drafts Viewer** (`drafts-viewer` modal, opened via `openDraftsViewer()`,
   titled "Voorstellen — {filename}", nav button `data-i18n-title="meeting.proposalsTitle"`).
   Reads `GET /api/past-meetings/:filename/drafts`, which returns the *entire* `.drafts.json`
   sidecar — every item, every status, forever. `renderDraftItem()` (public/index.html,
   dates back to task 405 / PR #2) already renders a persistent `<a>` link using
   `item.filedTask.url` + the i18n key `proposals.viewTask` whenever `item.status ===
   'accepted'`. **This has worked correctly since the feature's inception — no code change
   needed.**

2. **Site-wide "Proposals" nav page** (`#proposals-body`, nav label "Proposals", opened via
   `openProposalsViewer()` → `loadProposals()`). Reads `GET /api/proposals`, which is backed
   by `jengoDb.pendingItems()` (`lib/db/index.js:868`): `WHERE e.status = 'proposed'`. The
   handler even **hardcodes** `status: 'proposed'` on every mapped item
   (`server.js:4681`) rather than reading the real column. The instant an item is accepted,
   it is **permanently excluded** from this query's result — not delayed, not until next
   sync, *permanently*, on the very next fetch.

## Why this matters — the failure mode

Task 4355 asked for a "view task" link/chip on an accepted item in "the Proposals list",
explicitly requiring it to show **"on the same page load and after a reload"**, with a
literal How-to-test step: *"reload the page and confirm it persists."*

PR #86 (task 4355's portion) added the link as an **ephemeral 8-second DOM toast** inside
`decideProposal()`, prepended to `#proposals-body` right after a successful accept — reusing
the surface-2 (pending-only) page. This satisfies "shows immediately" but **cannot possibly
satisfy "after a reload"**: the toast is pure in-memory DOM state (not persisted anywhere),
and the item it refers to has *already vanished* from `#proposals-body`'s own data source by
the time the toast's own `loadProposals()` call finishes — a real page reload shows nothing
for that item at all, not even a trace it existed.

This is invisible to any test suite in the repo: the touched drafts/live-summary unit tests
(41/41 passing) never exercise `decideProposal`'s DOM/toast logic at all, since that's
pure client-side code with no test harness. Nothing anywhere fails; the gap only surfaces by
tracing the SQL WHERE clause the page's data ultimately depends on.

## Detection method for future reviewers

Whenever a jengo-live-meeting diff adds a "show X after an action succeeds" UI element:
1. Find which endpoint feeds the LIST that the action operates within.
2. If that endpoint's query filters by status/state (`WHERE status = '...'`, or a hardcoded
   status field in the response mapper), the action that CHANGES that status will make the
   item disappear from the very next re-fetch of that same list — a transient toast is the
   only thing that *can* survive that gap, and by definition, a toast alone can never satisfy
   an explicit "persists after reload" acceptance criterion.
3. Check whether a SIBLING view of the same underlying entity (here: the per-meeting Drafts
   Viewer) already solves the "show it after decision, persistently" problem correctly, using
   a full-history read path — that's the pattern to port, not re-invent.

## Fix direction (for whoever re-implements task 4355)

Either:
- Have `GET /api/proposals` also surface recently-decided items with their **real** status +
  `filedTask`/`filedTaskUrl` (not hardcoded `'proposed'`), and render a persistent chip in
  `renderProposalCard`/`renderProposals` the same way `renderDraftItem`/`itemCard` already do
  elsewhere in the same file, or
- Otherwise give the site-wide Proposals page some persistent post-decision state that
  survives a reload — never a DOM-only toast for an AC that explicitly requires reload
  persistence.

## Connections

- [[jengo-live-meeting-4425-restore-saved-meeting-action-items]] (task 4425 — the sibling
  Done-when bullet for task 4355, coordinating on the saved meeting page's own action items
  section; not evaluated in this review, per the task's own explicit non-duplication note).
- General pattern family: "BACKEND-FLAG-UNCONSUMED-BY-FRONTEND" / "DOD-ASSERTS-PRE-EXISTING-
  PROTECTION" checks in the review protocol — here the analogous trap is a *literal test step*
  in the task's own "How to test" section that is structurally impossible to pass given the
  chosen implementation surface, not just an unconsumed field.
