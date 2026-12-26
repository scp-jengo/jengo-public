---
title: coachingplatform new top-level SPA route must be added to lib/tenant.ts's BEKENDE_ROUTES allowlist
source: JengoWork task 419 (board 8, coachingplatform), 2026-08-16
type: discovery
date_integrated: 2026-08-16
tags: [coachingplatform, react-router, multi-tenant, routing-bug, verification]
relevance_to_jengo: recurring structural trap for every future coachingplatform task that adds a new top-level route
---

# coachingplatform: new top-level route breaks under direct navigation unless allow-listed

## Core Claims

1. `frontend/src/lib/tenant.ts` infers the multi-tenant subpath (`/yys-demo/<slug>`-style hosting)
   by reading the FIRST path segment after the Vite `BASE_URL` and treating it as a tenant slug
   *unless* it's in a hardcoded `BEKENDE_ROUTES` set (`admin, login, app, beheer, intake, widget,
   iam-callback, assets, api`).
2. Any new top-level `<Route path="/x">` added to `App.tsx` that is NOT also added to
   `BEKENDE_ROUTES` gets its own path segment misread as a tenant slug. `appBasename` then
   becomes `${BASE}/x`, `BrowserRouter`'s `basename` swallows the whole path, and the remaining
   pathname resolves to `""` — which matches the catch-all `<Route path="/">` (Landing). The page
   silently renders Landing instead of the intended route, with no console error.
3. This only breaks **direct navigation / hard refresh / bookmarked URL** to the new route — a
   client-side `<Link>` click from an already-loaded SPA still "works" superficially in the sense
   that `tenantSlug`/`appBasename` are computed ONCE at module load from whatever the *original*
   page load's pathname was, so navigating away from `/` via a `<Link>` doesn't re-trigger the
   misdetection. This makes the bug easy to miss in casual manual testing (click-through from
   home) and only surface via `page.goto()`-style direct navigation, or a real user landing
   straight on the URL (shared link, bookmark, browser back after a refresh).

## Key Concepts

- **`BEKENDE_ROUTES`** ("known routes") — the allowlist in `lib/tenant.ts` gating tenant-slug
  detection. Every top-level route added to `App.tsx`'s `<Routes>` must have its first path
  segment added here too.
- **`appBasename`** — computed once at module load (`tenantSlug ? \`${BASE}/${tenantSlug}\` : BASE`),
  passed to `<BrowserRouter basename={appBasename}>`. A wrong basename doesn't throw; it just
  makes routes downstream of it unreachable via direct URL.

## Implications for Jengo

- Any coachingplatform task that adds a new top-level page (`<Route path="/foo">` in `App.tsx`)
  MUST also add `'foo'` to `BEKENDE_ROUTES` in `frontend/src/lib/tenant.ts`. Grep for
  `BEKENDE_ROUTES` before finishing any such task and confirm the new segment is present.
- Verification for a new top-level route must include a **direct `page.goto()`** to the full URL,
  not just a click-through from an already-loaded page — the two exercise different code paths
  here (tenantSlug is computed at module load, so a client-navigated visit doesn't re-run the
  detection that a fresh load does).

## Connections to Existing Knowledge

- [[coachingplatform-live-demo-url-moved-and-tenantslug-null-guard-pattern-task422]] — a prior,
  related tenantSlug-null bug on this same board/file family (subpath hosting + tenant-slug
  detection is a recurring fragile spot in this repo).
- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — general board-8 context:
  most sibling tasks ship through one shared sprint PR (#9); this task (419) was independent of
  that PR and built directly against `main`.

## Actionable Takeaways

- Fixed as part of task 419 (PR #12): added `'privacyverklaring', 'ai-disclaimer',
  'verwerkersovereenkomst'` to `BEKENDE_ROUTES`.
- Caught only because the VERIFICATION GATE's live-Playwright check used `page.goto()` directly to
  each new route rather than clicking through from Landing — a click-through-only test would have
  passed while the bug shipped.
