---
title: Refinement can be fully finalized (value+effort+intent_confidence+comment) yet status is still `backlog` — not the same as the interrupted-mid-finalization case
date: 2026-09-07
task: JengoWork 2958 (a client Insights)
---

## What happened

Task 2958 ("Prefer uploaded photos over Wikimedia stock images...") was dispatched as a
BACKLOG-workType refinement task. The Phase 1 GET showed:

- `status.status`: `backlog` (orderindex 1, the genuine floor for this list)
- `description`: a complete Problem/Solution/Done-when/How-to-test/How-to-review/Technical
  notes spec matching the Output Contract exactly
- `value: 8`, `effort: 5`, `intent_confidence: 60` — ALL THREE already non-null
- One prior comment from the "Jengo" account, timestamped ~14.6 hours before `date_updated`,
  starting with "Refined." and giving the full value/effort/intent_confidence rationale exactly
  as the CONFIDENCE SCORE step requires

This is a step further than `[[refinement-interrupted-session-leaves-description-drafted-status-still-backlog-1358]]`,
which documents `intent_confidence: null` as the tell for "drafted but interrupted before the
finalization tail." Here every finalization step had visibly completed — including the mandatory
rationale comment, which 1358's interrupted case never reaches. Only the actual `status: refined`
PUT itself is missing from the visible history, and `date_updated` is ~14.6h later than the
comment, meaning something touched the task after finalization without changing status back.

## Why this is a different case, not the same one

1358's fix requires re-reading the description against the Output Contract and potentially
touching up gaps, because an interrupted-before-`intent_confidence` session never got as far as a
real self-review pass. Here there is nothing to touch up: the description, value, effort,
intent_confidence, and rationale comment are already exactly what a complete refinement pass
produces. Re-running Phase 2/3 analysis or re-drafting the description would be pure waste (and
risks the pitfall #8 destructive-PUT problem for no reason).

## Distinguishing signal

`value` + `effort` + `intent_confidence` ALL non-null, AND a comment matching the mandatory
confidence-rationale shape already exists = refinement is complete in substance; only the status
transition itself is missing or got reverted. Don't run refinement — reconcile status directly:

1. Do not re-draft the description or re-PUT value/effort/intent_confidence.
2. Post one short comment noting the reconciliation (what's already correct, that only the status
   was stuck).
3. `PUT status: refined` directly.
4. Re-GET to confirm.

## Cross-connection

Sibling to [[refinement-interrupted-session-leaves-description-drafted-status-still-backlog-1358]]
(same family: a prior session's real, complete work sitting unflagged at `backlog` with no
comment-side evidence beyond reading the task's own current field values) and to
[[backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog]] (status field
collapsing all the way to the floor despite real completed work, just for a refinement pass
rather than an implementation/PR pass). Distinct from
[[backlog-refinement-own-prior-done-comment-can-be-fabricated-task391]]: that doc warns a task's
own "done" comment can be fabricated and must be checked against an external source (the repo);
here the comment's claim was checked against the task's OWN authoritative server-side fields
(`value`/`effort`/`intent_confidence` read directly via GET, not inferred from the comment text),
which is a stronger, self-contained verification than trusting the comment prose alone.

See also: `jengo-system-private/skills/clickup-refinement.md` pitfall #212.
