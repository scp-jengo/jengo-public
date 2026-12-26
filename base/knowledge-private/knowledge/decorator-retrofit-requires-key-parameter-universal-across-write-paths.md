---
title: A cross-cutting guard's decorator retrofit is only as wide as its key parameter's coverage
source: SEO God task 780 / PR #721 (VelocityGuardService enforcement decision)
type: pattern
date_integrated: 2026-08-26
tags: [decorator-pattern, audit-verification, wiring-gap, seo-god, velocity-guard]
relevance_to_jengo: Recurring class of task — "wire this already-built guard/service into all N call sites" — where the naive full-coverage answer is actually wrong, not just large.
---

# A cross-cutting guard's decorator retrofit is only as wide as its key parameter's coverage

## Core Claims

1. Before retrofitting a decorator (or explicit calls) to enforce a guard across every write
   path an audit lists, check whether the guard's REQUIRED key parameter is actually available
   at every one of those call sites. If it isn't, "guard everything" is not just large — it is
   the wrong design, not merely an incomplete one.
2. An audit document claiming "every write path documented, N total" should be independently
   spot-checked for a PARALLEL, DUPLICATE enforcement implementation of the same policy that
   never calls the shared/canonical service — these are invisible to a call-graph search rooted
   at the guard, because they don't call it at all.
3. Before adding new server-side enforcement for a rule that already exists client-side
   (advisory-only), check what friction the client-side version already causes today. If the
   client already forces users through an override flow, mirror that override mechanism
   server-side rather than introducing new, un-escapable blocking behavior.

## Key Concepts

- **Key-parameter coverage gap.** `VelocityGuardService.EvaluateAsync(int blogPostId, int
  websiteId, ...)` requires a real `BlogPostId`. Of 32 documented write entry points, ~23 have no
  corresponding blog post at all (FAQ pushes, category-taxonomy sync, KB sync, media upload,
  technical SEO auto-fixes). A decorator wrapping the full `IWordPressService`/
  `IWordPressSyncService` surface would need to fabricate a `blogPostId` for those — the giveaway
  that "wrap everything" is the wrong shape for this particular guard, not just more work.
- **Audit-invisible duplicate enforcement.** `SprintsController.ShipBatch` /
  `SprintService.ShipBatchAsync` re-implements the exact same cooldown + capacity policy
  (`SprintGateException`, hard-blocking, no override) inline, entirely independent of
  `IVelocityGuardService`. A two-round-reviewed audit (Revision 2, 4 prior CHANGES REQUESTED
  cycles) still missed it, because every search was rooted at "who calls the guard" — this path
  never does. Found by chance while reading the config value (`ActualPageCount`) the guard's own
  `SprintCapRule` reads, and noticing a second writer of that same field.
- **Client-side friction precedent.** `PrePublishGatePanel` (already shipped, advisory-only) has
  ALREADY been hard-blocking Publish for any website with no open pSEO `Sprint` — `SprintCapRule`
  fails unconditionally without one, and `isPublishDisabled` treats any hard-fail the same,
  requiring a 20+ char override reason every time. This is pre-existing behavior, not something
  new enforcement introduces — but it means new server-side enforcement should replicate the
  SAME override escape hatch (a recent `PublishGate` `Override` row within a time window), not
  invent a stricter one.

## Implications for Jengo

When a task says "wire this guard into every one of the N documented call sites":
1. Read the guard's own required parameters FIRST. If a parameter is domain-entity-specific
   (an id, a specific record type), partition the N call sites into "has this entity" vs.
   "doesn't" before assuming full coverage is correct.
2. Grep for the config VALUE the guard's rules read (not just callers of the guard itself) to
   catch a parallel/duplicate policy implementation an audit missed.
3. Check whether the SAME rule already runs client-side (advisory) before adding server
   enforcement — reuse its override mechanism rather than introduce new blocking friction.
4. A partial/scoped answer, explicitly justified and documented (ADR), beats a literal
   full-coverage implementation that silently breaks unrelated write paths.

## Connections to Existing Knowledge

- [[opt-in-wiring-gap-cluster]] — same family: something built but never wired in. This task is
  the mirror case — deciding HOW to wire it in is itself the hard part, not just doing it.
- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same investigative move
  (grep the claimed shared value/function's actual call sites) applied to find the audit-missed
  `ShipBatch` duplicate.

## Actionable Takeaways

- On any "wire guard X into every entry point Y" task, do the key-parameter partition before
  writing any code.
- On any "audit says N total write paths" claim being used as a scope boundary, grep by the
  policy's OWN state/config field name, not just by caller-of-the-service, before trusting N.
