---
title: Refinement — partial-overlap sibling already at review/testing covers a subset
source: Task 869cpkxyz refinement (Trip Planner P4 Business Dashboard & Widget Management, 2026-04-30)
type: pattern
date_integrated: 2026-04-30
tags: [clickup-refinement, sibling-tickets, scope-control, audit-clause, trip-planner]
relevance_to_jengo: Distinguishes the "subset already shipping under a different ticket" case from identical-twin duplicates and from primitive-wrapping. Prevents the implementer from duplicating work already in a sibling open PR while still allowing this ticket to ship its net-new sections.
---

# Refinement — partial-overlap sibling already at review/testing covers a subset

## Core Claim

Three sibling-overlap cases now have distinct refinement plays:

| Case | Both at | Body relation | Right play |
|---|---|---|---|
| **Identical twin** (pitfall #10) | `backlog` | byte-equal | `Audit: <id> identical — close as dup` + AC bullet, do not auto-close |
| **Primitive wrapping** (`refinement-sibling-pr-primitive-wrapping.md`) | one open PR | sibling = single-item processor, new = multi-item orchestrator | reference `<Class>.<Method>` signature, gate on predecessor PR |
| **Partial-overlap superset** (this doc) | sibling at `review`/`testing`, new at `backlog` | new ticket's sections N-M overlap sibling's full scope; sections M+1..K are net-new | `Audit:` clause + AC `[ ] <id> scope reconciled — net-new only`, gate sibling in HARD PREDECESSORS |

## Concrete Case

Task `869cpkxyz` `[P4] Business Dashboard & Widget Management` in Trip Planner list `901216720116`. Body listed 5 dashboard sections (Overview, Widget, Accommodations, Analytics, Settings) + 7 routes + 2 SQL DDL blocks + 12 API endpoints + features list + 7-step test plan.

List scan surfaced a sibling at `review`:

- `869cp02ke [SHOULD] Admin Dashboard - Widget Management` — same widget-management subset, already at `review` (PR open or merged-pending-CI).

If silent: implementer of `869cpkxyz` would rebuild the widget-management UI shipped by `869cp02ke` in parallel, producing two PRs touching the same files. If gated naively (treat `869cp02ke` as predecessor and re-implement): same duplication. If skipped (assume `869cp02ke` covers it all): 4 of 5 sections never get built.

## The Refinement Play

1. **Audit clause in lead paragraph:** `Audit: <id> at <status> ships the <subset> subset; on merge this scopes to net-new sections only.`
2. **HARD PREDECESSORS still includes the sibling.** Even though it's at `review`, its merge to base is a hard gate — the new ticket's UI integrates the sibling's components.
3. **Acceptance Criterion:** `[ ] <id> scope reconciled — net-new only` — forces the implementer to read the merged sibling's PR diff before opening their own and to delete any duplicated files locally.
4. **Per-section scope:** the refined Frontend/Backend specs describe ONLY the net-new entities and routes (in this case `Team`, `Billing`, `API keys`, `Webhooks`, real-time WS, Export, Scheduled reports), referencing the sibling for the rest.

## Detection signals

- New ticket has multiple top-level sections (5+ dashboard tabs, multiple feature columns).
- List scan finds a sibling whose title is a SUBSET of the new title (e.g., "Admin Dashboard - Widget Management" ⊂ "Business Dashboard & Widget Management").
- Sibling status is `review`, `testing`, or `done` — i.e., advanced past `refined`.
- New ticket's spec for the overlapping section is structurally identical to what the sibling presumably ships.

## Distinguishing from identical-twin (pitfall #10)

| | Identical twin | Partial-overlap superset |
|---|---|---|
| Statuses | both `backlog` | sibling advanced, this `backlog` |
| Body equality | byte-equal | new is a strict superset of sibling |
| Action | close one | reconcile scope; both ship |
| AC | `[ ] <id> closed as duplicate` | `[ ] <id> scope reconciled — net-new only` |

## Why This Matters for Jengo

- **Avoids duplicate PR work** when the same list has tickets at different scope granularities (e.g., MUST-level "Widget Config Settings" + SHOULD-level "Admin Dashboard - Widget Management" + P4-level "Business Dashboard & Widget Management" — three concentric specs).
- **Surfaces the reconciliation as an AC checkbox.** The implementer cannot mark the task green without confirming non-duplication; eliminates "I shipped it but didn't notice it was already there."
- **Keeps the new ticket scoped to net-new sections.** The Backend/Frontend specs only describe what the sibling doesn't.

## Connections to Existing Knowledge

- `refinement-greenfield-stacked-predecessors.md` — multiple foundation-level predecessors at `refined`. Different: those siblings haven't shipped yet; the gate is "merge them first." Here the sibling is ALREADY at `review`, so the gate is "merge it AND don't re-implement what it covers."
- `refinement-identical-twin-duplicate-tickets.md` — same-list twin scan applies; this doc adds the case where the duplicate is partial and the older sibling is at advanced status.
- `refinement-sibling-pr-primitive-wrapping.md` — primitive-vs-orchestrator split; this doc is about superset-vs-subset on the SAME architectural layer.

## Actionable Takeaways

- The same-list twin scan in `clickup-refinement.md` pitfall #10 should be extended: not just byte-equal at backlog, but also "title-substring + sibling at advanced status."
- The `Audit:` clause format is reusable: `Audit: <id> at <status> ships <subset>; <action>`.
- Add as pitfall #14 in `clickup-refinement.md`.
