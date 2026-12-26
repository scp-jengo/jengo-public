---
title: seo-god dashboard-health-toast.spec.ts's own mock is stale and would crash the page it tests
source: task 806 (seo-god, PR #744, Dashboard health-score toast stale-onboarding-closure fix, review)
type: pattern
date_integrated: 2026-08-28
tags: [playwright, testing, seo-god, e2e-spec-drift, route-ordering, verification-gate]
relevance_to_jengo: "The task's own acceptance criteria named a specific pre-existing Playwright spec ('scenario (d) passes for real') as the ground truth for done. Trusting that spec's mock helper at face value, or trusting a prior 'couldn't run it' claim without independently reproducing it, would have both missed a second, unrelated, real bug in the spec itself."
---

# frontend/tests/e2e/dashboard-health-toast.spec.ts has a stale, crash-inducing mock (independent of the app bug it targets)

## Core Claims

1. `frontend/tests/e2e/dashboard-health-toast.spec.ts` (seo-god repo, pre-existing,
   untouched by PR #744) ships its own `mockDashboardApis()` helper whose
   `import-summary` mock body is `{ totalPages: 10, totalPosts: 5 }` — but
   `DashboardPage.tsx` reads `importSummary.contentTypeCounts.map(...)` at render
   time. That field is simply absent from the mock, so the real component throws
   `TypeError: Cannot read properties of undefined (reading 'map')` and gets caught
   by the app's `ErrorBoundary` the moment the "import completed" path renders —
   i.e. scenarios (a), (b), (c), (e) (every scenario needing `importStatus:
   'completed'`) would crash on a real browser run, independent of the task 806
   bug the spec exists to catch. Only scenario (d) (`onboardingCompleted: true`)
   happens to dodge it, because in that branch the toast-suppression path returns
   before the crashing render section becomes reachable in the same way.
2. The SAME file's catch-all `page.route(/\/api\/wordpress\//, ...)` — registered
   *after* the more specific `.../import/progress` and `.../plugin-status` routes —
   hits the exact LIFO-shadowing trap documented in
   [[playwright-mock-route-order-and-css-transition-timing]]: since it's the
   *last*-registered matching handler, it runs *first* for any `/api/wordpress/`
   URL (including the specific ones), and its `xhr`/`fetch` branch calls
   `route.fulfill(...)` directly rather than `route.fallback()` — so the specific
   `import/progress` handler underneath it never fires at all. `importProgress.status`
   never becomes `'completed'` in a real run of this spec as currently written.
3. Both bugs are silent in the sense that matters for this repo specifically:
   `owner/seo-god`'s GitHub Actions CI has been non-functional for this
   whole workflow for other reasons (see
   [[seo-god-github-actions-billing-failure-vs-real-ci-failure-764]] /
   [[seo-god-responsive-test-ci-no-dev-server]] — every job fails in 3-4s, identically
   on `develop`) — so this spec has almost certainly never actually executed
   end-to-end in this repo's CI, and nothing forced these two bugs to surface until
   this session ran it for real.

## Architecture / Mechanism

Confirmed by writing an independent Python-Playwright reimplementation of the
spec's own `mockDashboardApis()` (needed anyway — see
[[headless-orchestration-no-browser-mcp-transient-playwright-install]] point 6/13,
the npm-local Playwright chromium build 1208 could not be downloaded on this host,
CDN returned a bare `GatewayExceptionResponse` body for the direct zip fetch, so
Python's already-cached `chromium-1223` was reused instead) faithfully copying the
TS spec's route registration order and body shapes:

```python
# faithful copy of the TS spec's mock -> reproduces both bugs
page.route(re.compile(r"/api/wordpress/websites/\d+/import/progress"), fulfill_import_progress)
...
page.route(re.compile(r"/api/wordpress/"), catch_all_wordpress)  # registered LAST = runs FIRST
```

Running this against the real, merged PR #744 app code: `fulfill_import_progress`
never fired (confirmed via a print in the handler); the toast never appeared even
though the app fix is correct. Fixing the catch-all to `route.fallback()` when the
URL matches a more specific pattern, PLUS fixing the import-summary mock body to
`{ totalItems: 10, contentTypeCounts: [], lastImportDate: null }` (the shape
`DashboardPage.tsx` and the PR's own new `DashboardPage.test.tsx` unit-test mock
already correctly use), made both scenario (a) and scenario (d) pass for real
against the live app.

## Implications for Jengo

The task's own "Done when" explicitly named this spec's scenario (d) as the
acceptance bar ("Spec scenario (d) passes for real (not by timing luck)"), and a
prior implementer session had already flagged suspicion the spec might not be
green in CI. Both were right, but for two additive reasons, not one: the app's
stale-closure bug (now fixed), AND the spec's own stale mock (still present,
untouched, not part of this PR's scope since fixing it wasn't in the task's
acceptance criteria). A future session that either (a) trusts "the spec should now
pass" without running it, or (b) runs it via the real npm test runner once a
browser is available and sees scenarios (a)/(b)/(c)/(e) fail, should not assume
the app regressed — check this doc first; the failure is very likely the spec's
own mock, not `DashboardPage.tsx`.

## Connections to Existing Knowledge

- Direct instance of the general mechanism in
  [[playwright-mock-route-order-and-css-transition-timing]] (LIFO route matching,
  `route.continue()` not falling through) — this doc adds the concrete,
  repo-specific site where it lives and its compounding stale-mock-shape bug.
- Extends [[headless-orchestration-no-browser-mcp-transient-playwright-install]]
  with a new npm-chromium-download failure mode: a CDN gateway error on the exact
  pinned revision (distinct from addendum 6's "revision not cached" case) —
  falling back immediately to Python's already-cached browser rather than
  retrying the npm download is the fast path once any direct `curl -I` to the
  CDN zip URL returns a non-2xx/gateway-error body.

## Actionable Takeaways

1. Before trusting `frontend/tests/e2e/dashboard-health-toast.spec.ts` as ground
   truth in seo-god, know that scenarios (a)/(b)/(c)/(e) will currently crash the
   page via a stale `import-summary` mock shape — this is a pre-existing spec bug,
   not a regression, unless a future PR happens to also touch this file.
2. The fix (not yet applied, out of scope for task 806): change the spec's
   `import-summary` fulfill body to include `contentTypeCounts: []`, and change
   the trailing `/api/wordpress/` catch-all to check the URL against the earlier
   specific patterns and call `route.fallback()` for those before falling
   through to its own generic `fulfill`.
3. When a CDN chromium-zip download stalls/errors, don't wait it out — `curl -sI`
   the exact pinned-revision URL directly; a non-2xx or gateway-error body confirms
   it's not just slow, and the Python-playwright-with-cached-browser fallback is
   faster than debugging the npm download.
