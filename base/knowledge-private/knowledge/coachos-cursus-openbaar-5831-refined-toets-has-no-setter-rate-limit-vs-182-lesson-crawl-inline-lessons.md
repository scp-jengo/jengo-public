---
title: Coach OS 5831 (Openbaar flag on Cursus) - "like Toets already has" hid a missing setter, and the shared rate limit cannot carry a 182-lesson crawl
source: JengoWork task 5831, backlog refinement 2026-10-18 (coachingplatform origin/main)
type: pattern
date_integrated: 2026-10-18
tags: [coachos, coachingplatform, refinement, analogy-check, rate-limit, jengo-listings]
relevance_to_jengo: tickets that say "mirror what X already has" are cheap to write and hide work; two checks catch most of it
---

# "Like X already has": check X end to end, and size shared limits against the real consumer

## What the ticket said
Cursus needs a public/open flag "like Toets already has": column + public read endpoints + coach UI toggle. Value 55 / effort 2 / urgency 55 / intent 85 were already on the task (the whole 5829-5832 sibling cluster carried the same 55/55/85 pattern, i.e. creator defaults, not estimates).

## What the code actually had (coachingplatform origin/main)
- Toets.Openbaar = the column, the self-heal ALTER TABLE (TenantInitService, task 1543), the three /api/quiz endpoints and ONE seed row (Seed.cs). Nothing in ToetsVerzoek, ToetsEndpoints or the frontend sets it. So the coach toggle for Cursus is net-new work, not a copy. Effort 2 -> 5.
- The public handlers use their own Openbaar && Status == gepubliceerd query and answer 404 for every miss (no existence leak). They do not go through the group-access filter (FilterOpToegang), so the group-access sibling tasks (bundles, per-participant rules) are not predecessors, only merge-conflict neighbours in CursusEndpoints.cs.
- RateLimiter is one shared counter, 60 requests/hour/IP, also used by /api/chat. The a client project tenant has 4 published courses holding 45+46+41+50 = 182 lessons, so a per-lesson sync (~187 requests, every 4 h from the scraper cron) can never finish. Decision in the spec: the public course read returns lessons inline (~5 requests per sync).
- An anonymous caller tenant = X-Tenant header (TenantContext), otherwise host mapping. The tenant holds 54 courses = 4 published + 50 concept, so the public list needs BOTH flags (Openbaar and gepubliceerd).

## Traps met while refining
1. gh pr view 2 --repo <github-org>/jengo-listings -> could not resolve; git ls-remote origin refs/pull/2/head on the <github-org> clone returned an UNRELATED PR 2 (5211 enrichment). The adapter PR named in the migration task comment is owner/jengo-listings PR 2. Same PR number in two owners repos: take the owner from the comment, not from the local remote.
2. git show origin/main:path > ../../x from a repo under C:/projects wrote to the C: ROOT (two levels up), a protected path that agents cannot delete afterwards. Never redirect to a relative path; pipe into the consumer.
3. The dev server C: drive was at ~0 bytes free during wrap-up (git clone --depth 1 of this repo failed with ENOSPC, then even the Write tool failed). The local knowledge clone is also 1513 commits behind. Integration was therefore pushed through the GitHub contents API in memory (zero local disk), not a scratch clone.

## Reusable checks
- Mirror-X tickets: list what X has as setter -> storage -> API -> UI -> test, and mark each missing link as new work before estimating.
- Any anonymous read endpoint a scheduled consumer will crawl: count the real request volume (courses x lessons) against the shared limiter before choosing per-item versus inline payloads.
- Score fields already filled on a backlog task are not evidence; re-estimate and log old -> new in the comment.

## Connections
- coachos-bundles-5829-refined-no-rules-open-rule-and-group-access-put-replace-all-trap.md (same cluster, same default-open visibility rule)
- coachos-a client project-tenant-4819-already-provisioned-kb-empty-import-via-website-crawler-embed-trigger.md (the tenant)
- shared-tmp-curl-output-race-on-orchestration-host.md (other path-resolution trap family)
