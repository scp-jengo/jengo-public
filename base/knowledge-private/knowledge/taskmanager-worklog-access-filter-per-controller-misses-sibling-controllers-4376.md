---
title: Per-controller access gate does not cover controllers added later under the same route prefix (TaskManager worklog 4376)
source: JengoWork task 4376 review, <github-org>/taskmanager PR #270, 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [taskmanager, review, authorization, key-scopes, tenant-isolation, sibling-controllers, merge-composition]
relevance_to_jengo: A security gate attached with [ServiceFilter] to one controller silently misses every sibling controller added under the same route prefix by later PRs; no conflict, no test, only a probe on the merged tree shows it.
---

# Gate attached per controller, route prefix shared

PR #270 added an access filter (tenant isolation + key scopes) as a [ServiceFilter] on one controller only, plus a middleware that confines scoped keys to a path prefix. Three sibling tasks landed further controllers under the same prefix in parallel. After merging develop, the middleware let a scoped key reach them and nothing checked the scope, while the original controller correctly refused. The PR was fixed before release.

## Review check
When a PR adds an authorization filter to ONE controller but confines callers by a PATH PREFIX, grep every controller whose [Route] starts with that prefix on the merged tree. Prove with a throwaway probe (scoped read key POST to the sibling, tenant customer GET) before and after; a green suite cannot show it because each PR's tests only know its own controllers.
Fix used: [ServiceFilter(typeof(WorklogAccessFilter))] on the siblings plus a regression test that names them. Better long-term: attach the filter by route convention or a global filter keyed on the prefix.

## Connections
[[taskmanager-worklog-inference-review-4370-live-recipe-shifted-activitylog-and-regenerate-untouched-race]] (same worklog family), [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]].
