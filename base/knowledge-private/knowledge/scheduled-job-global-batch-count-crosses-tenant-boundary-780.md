---
title: Scheduled job passes a global cross-tenant count into a per-tenant batch-size rule
source: task 780 (SEO God, PR #721, VelocityGuardService enforcement wiring)
type: pattern
date_integrated: 2026-08-26
tags: [code-review, multi-tenant, background-job, rate-limiting, seo-god]
relevance_to_jengo: New, distinct review-checklist pattern not covered by any of the ~59 existing
  "run BEFORE forming verdict" checks accumulated in the JengoWork REVIEW prompt. Confirmed as a
  real, introduced-by-the-PR bug, not a pre-existing one.
---

# Scheduled job passes a global cross-tenant count into a per-tenant batch-size rule

## Core Claims

1. A background job that iterates due work items across MULTIPLE tenants/websites/scopes in one
   run, and enforces a per-scope rate/batch/quota rule for each item, must compute that rule's
   input value per-scope (grouped), not once globally across the whole run.
2. This bug is invisible to unit tests that only ever seed ONE tenant/website per test case —
   which is the natural, minimal way to write a focused test for "does the guard fire once per
   call", and is exactly what this PR's own new tests did (2 tests, each with exactly one
   Website + one BlogPost).
3. The failure mode is not a one-off wrong block — it can be a standing, self-reinforcing
   platform-wide outage: if blocked items are deferred/retried on the next run rather than
   dropped, and the global count stays high (or grows) across runs, EVERY scope's items keep
   failing the check indefinitely, even scopes whose own true per-scope count is well under the
   limit.

## Key Concepts

- **Scope-blind aggregation**: a count/sum computed across an unfiltered query result (e.g.
  `context.Table.Where(due-condition).ToListAsync()` with no tenant/website `Where` clause) is
  then reused unmodified as an argument meant to represent "how many items are we about to
  process **for this one scope**."
- **Rule design intent vs. call-site usage mismatch**: the rule itself (`BatchSizeRule` here) was
  designed to compare against a single global config ceiling (`VelocityOptions.MaxBatchSize`,
  10 in production), but its intended *numerator* was always meant to be scoped per-website
  (mirrored by every other field on the same context object: `WebsiteId`, `ActiveSprint`,
  `GscImpressionsLast28Days` are all website-scoped). Reading the rule's own implementation in
  isolation doesn't reveal the bug — only checking how the CALLER assembles its input does.

## Architecture / Mechanism

In `backend/SEOGod.Services/Background/AutoPublishScheduledPostsJob.cs` (SEO God, PR #721):

```csharp
var postsToPublish = await context.BlogPosts
    .Where(p => p.Status == PostStatus.Scheduled && !p.IsDeleted
             && p.ScheduledPublishAt != null && p.ScheduledPublishAt <= now)
    .Include(p => p.Website)
    .ToListAsync();               // <-- no WebsiteId filter: spans every tenant

foreach (var post in postsToPublish)
{
    await PublishPostAsync(post, wordPressService, velocityGuard, context,
        postsToPublish.Count);    // <-- SAME global total passed for every post,
}                                  //     regardless of which website it belongs to
```

`PublishPostAsync` forwards this straight into `VelocityEnforcement.CheckAsync(..., post.WebsiteId,
proposedBatchSize, ...)` → `IVelocityGuardService.EvaluateAsync(blogPostId, websiteId,
proposedBatchSize, ...)` → `VelocityContext.ProposedBatchSize` → `BatchSizeRule.Evaluate()`:
`if (ctx.ProposedBatchSize > _opts.MaxBatchSize) return Fail(...)`.

Concretely: 3 unrelated customer websites each have 2 posts due in the same 5-minute tick (6
total). `MaxBatchSize` = 10 → no bug yet. But once total due posts across the WHOLE platform in
one tick exceeds 10 — trivial on a multi-tenant SaaS as tenant count grows — every post from
every website fails `batch_size`, even a website whose own batch was 1 or 2. Blocked posts stay
`Scheduled` and are retried next run per the PR's own (correct) design for "no human present to
override an unattended job" — but the global total reproduces (or grows) next run too, so this
can wedge auto-publishing for every tenant indefinitely, not just the tenant that legitimately
tripped a large-batch warning.

## Implications for Jengo

When reviewing ANY PR that wires a rate-limit/batch-size/quota rule into a background job that
processes multiple tenants/scopes per run:

1. Find the job's own top-level query (the thing that produces "the list of due items this run").
   Check for a scope-filter (`WebsiteId`, `TenantId`, `OrgId`, ...) — if there isn't one, the job
   is explicitly multi-scope per run.
2. Find every `.Count`/`.Sum()` computed from that ONE unfiltered list and check whether it's fed
   into a rule/gate whose OTHER inputs (from the exact same context object) are scope-scoped. A
   mismatch — scope-scoped `WebsiteId` sitting next to a platform-wide `Count` on the same
   context object passed to the same rule evaluation — is the tell, independent of whether the
   rule's OWN implementation looks correct in isolation.
3. Check whether the new tests exercise more than one scope in a single job run. Tests seeding
   exactly one tenant/website per test case cannot catch this class of bug by construction —
   note that gap explicitly rather than treating "tests pass" as proof of correct scoping.
4. Weigh severity by the job's retry semantic: if blocked items are deferred (not dropped/failed)
   and the same global list reproduces the trigger condition next run, this is not just a
   single-run false block — it's a potential deadlock across every scope sharing the job.

## Connections to Existing Knowledge

- Adjacent to, but distinct from, `MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED` (a computed field
  nobody reads) and `STATE-ENABLING CHECK` (new reachable state exposes latent code) in the
  JengoWork REVIEW prompt's accumulated checklist — this is neither an unconsumed field nor a
  newly-reachable path, it's a scope mismatch between a rule's grouped-by-design inputs and an
  ungrouped call-site aggregate.
- Same root shape as `FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS` and
  `RATIO-GRADIENT LINEAR-INTERPOLATION-MISPLACES-NEUTRAL` in spirit (a numeric input silently
  computed wrong for a subset of cases) but the mechanism here is aggregation-scope, not a
  default value or an interpolation formula.

## Actionable Takeaways

- Add this as a new numbered "run BEFORE forming verdict" check in the JengoWork REVIEW dispatch
  prompt (`jengo-system-private`), scoped to: "does this PR wire a per-scope rate/batch/quota
  rule into a job or endpoint whose own item-selection query spans multiple scopes?"
- On SEO God specifically: flag `AutoPublishScheduledPostsJob`'s `proposedBatchSize` computation
  as CHANGES REQUESTED (done, PR #721 → task 780 routed back to todo) — fix is to `GroupBy(p =>
  p.WebsiteId)` and pass each group's own `.Count()` instead of the flat `postsToPublish.Count`.
