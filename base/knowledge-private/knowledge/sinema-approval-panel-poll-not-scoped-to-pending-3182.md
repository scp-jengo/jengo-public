---
title: Sinema approval-records retention fix (task 3182) — the busier of two named polls stayed unscoped
source: JengoWork task 3182 (board 27, Sinema), review session, 2026-09-14
type: pattern
date_integrated: 2026-09-14
tags: [review, sinema, polling, frontend, backend-flag-unconsumed, performance]
relevance_to_jengo: recurring review-checklist pattern (BACKEND-FLAG-UNCONSUMED-BY-FRONTEND family) — a new concrete instance worth indexing under its own name since it's a periodic-poll-scoping gap, not a wholly-unused field
---

# Sinema approval-records retention fix — the panel's 1.5s poll still reads full history

## Core Claim

A backend PR can correctly implement a cheap, filterable list endpoint (archive+index
design, `status=pending` returns O(pending) work) while the actual live traffic pattern
never exercises the cheap path for the higher-frequency of two named call sites, because
a frontend component needs BOTH the cheap slice AND the expensive slice in one response to
render a combined UI (a pending list plus a collapsible "history" section) — and nothing
forces it to fetch them on different cadences.

## Key Concepts

- **Two-poll task shape**: task 3182 named two concrete polls as evidence of a "map grows
  forever, and gets read more often as it grows" problem — a 1.5s panel poll and a 5s tab
  badge poll. PR #50 fixed the badge poll (App.tsx correctly requests `status=pending`) but
  left the panel poll (ApprovalsPanel.tsx) calling the list endpoint with NO status filter,
  because the panel's own UI needs the decided/history list too, not just pending items.
- **Combined UI need masks a scoping gap**: `GenerationApprovalService.List(projectId, null)`
  concatenates `ListPendingApprovals()` (cheap, O(pending)) with `ListDecidedApprovals()`
  (reads/deserializes the WHOLE `index.jsonl`, O(total decided ever)). The endpoint's design
  is correct; the caller's usage pattern is what defeats it.
- **AGENT_PROGRESS/PR claims can be locally true and globally false**: the PR's own progress
  note said "Pending-only polls (panel 1.5s, tab badge 5s) now only ever read the small
  pending folder + one index file" — true for the badge (which passes the filter), false for
  the panel's actual default call (no filter, every 1.5s, for the whole time the panel is
  mounted).

## Key Relations

- This is the same family as `BACKEND-FLAG-UNCONSUMED-BY-FRONTEND CHECK` and
  `DUAL-SYSTEM SETTINGS TOGGLE ORPHANED CHECK` in the review protocol, but the shape differs:
  those are about a field/toggle nobody reads at all; here the frontend DOES read the field,
  just at a cadence that defeats the backend's own optimization for the busier of the two
  named call sites.
- Detecting it required tracing the literal frontend call site
  (`frontend/src/approvals/ApprovalsPanel.tsx:52-65`, `api.listApprovals(project.id)` with no
  status arg) against the sibling correctly-scoped call
  (`frontend/src/App.tsx:67`, `api.listApprovals(project.id, 'pending')`) — a grep for the
  endpoint's call sites, not just a read of the backend diff, is what surfaced the asymmetry.

## Implications for Jengo

- When a task names MULTIPLE call sites/polls as evidence of a problem, and a fix PR only
  touches the backend, always grep every frontend caller of the touched endpoint before
  approving — a partially-fixed caller can hide behind a green build/test suite that only
  exercises the backend's own unit tests (which correctly prove the FILTERED path is O(1),
  never that the UNFILTERED path — the one a real caller actually uses most — was ever
  changed to use the filter).
- The correct fix direction in this shape: keep the periodic/high-frequency poll scoped to
  the cheap filter, and fetch the expensive/combined data on-demand (e.g. only when a
  collapsed "show history" section is opened) rather than on every tick.

## Connections to Existing Knowledge

- Review-protocol checks: `BACKEND-FLAG-UNCONSUMED-BY-FRONTEND CHECK`,
  `DUAL-SYSTEM SETTINGS TOGGLE ORPHANED CHECK`, `PARALLEL-LOGIN-CONTROLLER-DUPLICATES-COOKIE-LITERAL CHECK`
  (same "backend correctly threads a value, but not every caller uses it" shape).

## Actionable Takeaways

- CHANGES REQUESTED sent on PR #50 (commit 13e4a04): scope `ApprovalsPanel.tsx`'s 1.5s
  `refresh()` to `status=pending`, fetch decided/history separately and on-demand.
- Everything else in the PR (archive move, index.jsonl format, full-record retrievability,
  test coverage) was solid — build clean, 213/213 tests independently re-verified.
