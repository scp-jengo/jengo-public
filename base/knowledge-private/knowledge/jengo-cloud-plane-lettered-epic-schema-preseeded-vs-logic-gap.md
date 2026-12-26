---
title: jengo-cloud-plane lettered-epic tasks — domain schema pre-seeded ahead of the logic that uses it
source: JengoWork task 3642 (board 31, epic 3629), TODO dispatch, 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [jengo-cloud-plane, jengo-cloud-workspace, dependency-check, upstream-dependency-short-circuit, epic-3629]
relevance_to_jengo: prevents a false "already implemented" read on any future K-R lettered task in epic 3629, and generalizes to any other epic where an early foundational task pre-seeds a shared domain schema
---

# jengo-cloud-plane lettered-epic tasks: schema exists before the logic that populates it

## Core Claims

1. Epic 3629 ("[Besturingsvlak] commercieel besturingsvlak Jengo Cloud Workspace", board 31)
   is a strict A→...→R dependency chain (see the identical dependency-map comment posted on
   every lettered task: "A->B->{C,D}; E na D; F na B; G/H na B+D; I na C; J na H/I; K na B;
   L na K; M na L; N na M+F; O na M; P na M; Q na B..I; R laatst").
2. Task B (3631, "domein + tenancy-backbone") already seeded the **full** commercial domain
   schema up front, per its own architecture decision (`ARCHITECTURE.md` §2 decision 3):
   User, Organization, Membership, Invitation, Tenant, Workspace, Node, Session, Plan,
   Subscription, **UsageEvent, UsageLedgerEntry, RateCard, Charge** — all defined in
   `jengo-cloud-plane/CloudPlane.Api/Models/Domain.cs` and registered in `AppDbContext`.
3. This means a class-existence grep (`grep -r "class RateCard"`) for a downstream lettered
   task's subject (K = ledger, L = internal cost calc, M = pricing engine, ...) returns a
   FALSE POSITIVE for "already implemented" — the schema is real, but as of 2026-09-19 there
   is ZERO service/controller logic anywhere touching `InternalCostCents`, `CustomerChargeCents`,
   or `RulesJson` outside `Domain.cs` itself. No ingest, no allocation, no rule evaluation.
4. Confirmed on task 3642 (M, pricing engine): both its declared hard predecessors — K (3640,
   usage-event/ledger-architectuur) and L (3641, interne-kostprijsberekening) — were still
   `todo` with zero worktrees/PRs/comments beyond the shared dependency-map comment. Blocking
   M without first checking Domain.cs would have looked like a routine "nothing built yet"
   call; the interesting/reusable part is that the schema DID already exist, and that fact
   alone is not evidence the task is unblocked.

## Key Relations

- Schema existence (Domain.cs class definition) ⊄ service-logic existence (ingest/allocation/
  pricing-rule evaluation). The former is task B's scope; the latter is K/L/M/N/O/P's scope.
- The correct verification grep for "has task K/L/M actually been built" is NOT
  `grep -r "class RateCard"` but `grep -rl "InternalCostCents\|CustomerChargeCents\|RulesJson" --include="*.cs" . | grep -v Domain.cs`
  (or the equivalent field-usage grep for whichever entity the task under review targets) —
  i.e. grep for the field being READ or WRITTEN somewhere other than its own declaration.

## Architecture / Mechanism

Prompt's own UPSTREAM-DEPENDENCY SHORT-CIRCUIT protocol says to cite "file:line evidence that
the required code/tables don't exist yet" before blocking. On this repo, "tables" is the
wrong noun to check in isolation — the tables (EF Core entity classes + DbSet registrations)
exist for the entire epic's target domain already. The evidence that actually matters is
absence of business logic reading/writing the entity's non-trivial fields.

## Implications for Jengo

- Any future TODO dispatch on tasks 3637-3647 (H through R) on this epic should re-run this
  same two-step check before concluding either "nothing exists yet" (grep class names first
  — they may already exist from B) or "this is already implemented" (grep field USAGE outside
  Domain.cs before trusting a class-existence hit) — don't stop at the first grep result.
- This generalizes beyond this one epic: any project where a "domain + backbone" foundational
  task front-loads a full schema (a common, deliberate pattern — see ARCHITECTURE.md decision
  3's own rationale: avoid schema churn across the parallel-implementable K/E/F slice) will
  produce the same false-positive risk for every downstream task that references the same
  entities. Check for schema-only vs. schema+logic before either blocking or shipping.

## Connections to Existing Knowledge

- General upstream-dependency check protocol: prompt's own "PROSE-DECLARED PREDECESSOR" /
  "UPSTREAM-DEPENDENCY SHORT-CIRCUIT" sections (BuildTodoTaskPrompt in jengo-agi).
- Sibling project pattern of schema pre-seeded ahead of the feature that populates it: compare
  to `jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150.md` (a different shape
  of the same underlying caution — don't assume a task's real status/completeness from a single
  surface signal).

## Actionable Takeaways

- When investigating a lettered task in epic 3629 (or any future JCW commercial-control-plane
  epic task), always check `jengo-cloud-plane/CloudPlane.Api/Models/Domain.cs` FIRST for the
  target entities, then grep field usage OUTSIDE that file before drawing a conclusion either
  way.
- Task 3642 (M) blocked 2026-09-19 pending 3640 (K) and 3641 (L) landing; re-check both when
  next dispatched to M.
