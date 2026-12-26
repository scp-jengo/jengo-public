---
title: Multi-tenant background job feeds a per-tenant limit the platform-wide count (self-reproducing cross-tenant stall)
source: JengoWork task 780 (board 5, seo-god), PR #721 review round 1 -> round 2, 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [multi-tenant, background-job, hangfire, rate-limit, velocity-guard, seo-god, test-gap, review-pattern]
relevance_to_jengo: Any guard/limit that is defined per tenant (per website, per customer, per account) must be fed a per-tenant number. A cross-tenant job that computes ONE aggregate and hands it to every tenant's check turns one tenant's overflow into an outage for all tenants - and when blocked items re-enter the next run unchanged, the stall is permanent.
---

# Multi-tenant background job feeds a per-tenant limit the platform-wide count

## Core Claims
1. `AutoPublishScheduledPostsJob` (seo-god) queries due `Scheduled` posts across EVERY website, then passed `postsToPublish.Count` (the platform-wide total) as `proposedBatchSize` into `VelocityEnforcement.CheckAsync` for each post. `BatchSizeRule` compares that number against a single `VelocityOptions.MaxBatchSize` (10 in prod) that is meant to cap ONE website's batch.
2. Consequence: as soon as due posts across all tenants in one 5-minute tick exceeded 10, every post from every website was deferred with `batch_size`. Deferred posts stay `Scheduled` and are re-queried next run, so the same (or larger) total reproduces - auto-publishing stalls platform-wide, permanently, the opposite of the rule's intent (it exists to stop ONE site flooding Google).
3. The wiring looked correct in isolation and 13 new tests passed: none of them created more than one website or more than one due post, so the scope of the count was never exercised. The reviewer caught it by reading the query (no `WebsiteId` filter) against the rule's semantics (per-website cap), not by running anything.
4. Fix: `postsToPublish.GroupBy(p => p.WebsiteId).ToDictionary(g => g.Key, g => g.Count())` and pass `batchSizeByWebsite[post.WebsiteId]`. Two regression tests: the guard receives 3/3/3/1 (never 4) across two websites; with a guard mock that fails when `batch > cap`, the over-cap website is deferred while the other website still publishes.

## Key Relations
- per-tenant rule + cross-tenant aggregate input => one tenant's overflow blocks all tenants (scope leak turns a soft limit into a global outage).
- "blocked item is retried unchanged next run" + global aggregate => self-reproducing stall (no natural recovery; needs a human to delete/reschedule posts or raise the cap).
- Request-scoped entry points (`BulkPublishPosts` on `website/{websiteId}/bulk-publish`) were correct for free because the route already scopes to one tenant; the bug only exists on the path that resolves work from a fresh DI scope outside any request - exactly the fire-and-forget/Hangfire class the task description warned about.

## Implications for Jengo
- When wiring a guard into a background job, ask for EVERY numeric argument: "is this number scoped to the same entity the rule is scoped to?" A `Count` on an un-filtered multi-tenant query is a red flag whenever the consumer is per-tenant.
- Test-gap heuristic: a per-tenant limit wired into a cross-tenant job MUST have at least one test with 2+ tenants where one tenant is over the cap and the other is not. "Fires once per post" tests (`Times.Once` on one post) prove nothing about scoping.
- Review heuristic: read the producing query's `Where` clause next to the consuming rule's doc comment. Mismatched scope words ("all posts" vs "per-batch maximum") are the whole bug.

## Connections to Existing Knowledge
- `seo-god-multichannel-publisher-fanout-gap-301-303.md` - #713 wired fan-out into the same job the same day; the develop merge had to keep both the guard and the fan-out in `PublishPostAsync`.
- `one-pr-per-page-siblings-batch-conflict-drift.md` - same-day sibling PRs touching one file; here it was the job, BlogController and three test fixtures (both sides added a ctor dependency - resolve by keeping both, ours then theirs, and turning positional `BuildProvider(...)` args into named args).
- `code-complete-pr-held-draft-blocked-on-sibling-deploy-ordering-780.md` - what happened to this PR after the fix (held for task 784).

## Actionable Takeaways
- Grep any `IServiceProvider.CreateScope()` job that calls a per-tenant guard for `.Count` / `.Count()` fed into the guard; group by tenant id first.
- Add the 2-tenant/one-over-cap test whenever a per-tenant cap is enforced in a job.
