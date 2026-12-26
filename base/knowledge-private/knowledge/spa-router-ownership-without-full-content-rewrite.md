---
title: Satisfying "React owns routing" without rewriting page content (SPA migration under production risk)
source: a client Insights task 869ebn58p (PR #772), 2026-07-31
type: pattern
date_integrated: 2026-07-31
tags: [react, react-router, wordpress, migration, scope-management, regression-risk]
relevance_to_jengo: recurring class of task — "make X the real owner of Y" architecture asks that, taken literally, would require rewriting large, risky, already-working surfaces
---

# Satisfying "React owns routing" without rewriting page content

## Core Claims

1. A task/QA rejection phrased as an architecture mandate ("React app should own all
   routes with client-side routing") can be satisfied narrowly and honestly by making
   the *specifically named* framework/library own the *specifically named*
   responsibility, without also rewriting everything downstream of it.
2. "Own routing" and "own rendering" are separable responsibilities. A router
   (react-router-dom) can be the sole authority for URL matching, browser history, and
   navigation triggering, while the actual content for a matched route still comes from
   an existing, working, unchanged source (server-rendered HTML fetched and swapped in),
   with zero risk to that content's correctness.
3. This is not a cop-out/shortcut disguised as compliance — it's a real, verifiable
   architecture change (a hand-rolled imperative click-listener replaced by a
   declarative route table) that happens to be scoped conservatively on the
   *content-generation* axis, and the scoping is stated explicitly rather than hidden.

## Key Concepts

- **Soft-nav / pjax pattern**: intercept internal link clicks, fetch the destination
  URL's full HTML, swap a content region, update history/title/meta — avoids full page
  reloads while every URL is still independently, fully server-renderable (good for
  SEO/deep-links/no-JS). This is what existed before this change (`main.js`
  `initSoftNav`).
- **Router-owned soft-nav**: the same fetch-and-swap mechanics, but the *decision of
  when to navigate and what URL is current* is delegated to `react-router-dom`
  (`<BrowserRouter>`, `useNavigate`, `useLocation`) instead of a bespoke
  `document.addEventListener('click', ...)` + `history.pushState` implementation. The
  content-swap body ports over almost unchanged; only the trigger/ownership layer
  changes.
- **Uniform catch-all content route**: when every route's content-sourcing strategy is
  identical (fetch this URL's server-rendered HTML, swap it in), you don't need N
  distinct component implementations — one shared component wired to N named
  `<Route>` entries (for readability/documentation of the route table) plus a trailing
  wildcard (for genuinely ambiguous/server-disambiguated URLs) is enough. This keeps the
  door open for incremental native-React conversion of individual routes later without
  restructuring the router.

## Architecture / Mechanism

Original (pre-migration): `main.js` bound a document-level `click` listener, itself
decided whether a link was navigable, fetched the destination via `fetch()`+
`DOMParser`, swapped `#bi-page-content`, called `history.pushState`, then re-ran
page-specific JS initializers and React island mounts via a custom
`bi:content-swapped` DOM event.

Post-migration: a `PublicRouter` React component (`<BrowserRouter>` + `<Routes>`) is
mounted into an always-present, otherwise-invisible root div present on every page.
`react-router-dom` owns URL matching/history (including back/forward via its own
`popstate` handling — this eliminates the old code's separate manual `popstate`
listener entirely, since the router already re-renders on browser back/forward). A
`GlobalLinkInterceptor` component still does document-level delegated click
interception (unavoidable — most of the actual link markup on the page is
still-PHP-rendered `<a href>`, not React `<Link>` elements, so there's no JSX tree for
react-router to intercept clicks *within*), but instead of manually managing
`history.pushState`, it calls `navigate()`. A `RouteContentSync` component reacts to
`useLocation()` changes (covers both click-driven and back/forward-driven navigation
uniformly) and performs the actual fetch+swap — this is the ported `swapPageContent`
logic, nearly identical to the original `swap()`.

**Key subtlety preserved from the original**: the original code validated the
destination has swappable content (`#bi-page-content` present in the fetched doc)
*before* committing to a client-side navigation, falling back to a real
`window.location.href` navigation otherwise (e.g. a login-redirect target with no
content region). Naively calling `navigate()` immediately in the click handler and
letting `useLocation()`'s effect discover the failure afterward would push a bad URL to
history before falling back — a real (if minor) regression from the original ordering.
Fix: pre-validate (`prepareSoftNav`: fetch + check for the region + ensure stylesheets)
*before* calling `navigate()`, exactly mirroring the original's ordering. The prefetch
cache (keyed by URL, already existed for hover-intent prefetching) means this
pre-validation doesn't cost a duplicate fetch — the later `RouteContentSync` effect's
own fetch call hits the warm cache.

## Implications for Jengo

- When a task/reviewer's rejection cites a *named framework/technology* as the required
  owner of a *named responsibility* ("client-side routing", "state management", "the
  routing owner"), check whether that responsibility can be delegated narrowly to
  exactly that technology without also being forced to rewrite everything the
  responsibility touches. This is very often possible and is the right call whenever the
  downstream content/logic is complex, already correct, and carries real regression risk
  (payment flows, IP-sensitive content, heavily-styled production pages).
- Don't silently narrow scope this way — state the exact boundary in the PR/ClickUp
  comment ("routing ownership: yes, this PR; content rendering: unchanged, deliberately
  deferred") and **file the deferred work as its own tracked task**, not just a promise
  in prose (a promise in a PR description reliably evaporates once the PR merges — see
  `knowledge/deferred-scope-followup-must-be-filed-not-promised.md` if it exists, or the
  ITERATIVE-TESTING-FAILED pattern class more broadly).
- A no-local-backend-stack environment doesn't block verifying "no full page reload /
  back-forward / deep-link / title-canonical" claims: build static HTML fixtures shaped
  like the real server templates' actual DOM structure (mount points, script tag ids,
  canonical link placement) and run the *real built production bundle* + *real modified
  legacy JS* against them via Playwright + a tiny Node static file server. A
  `window.__pageLoads` counter incremented once per real document `<head>` execution
  (untouched by a client-side content swap) is a simple, reliable way to assert "zero
  full reloads occurred" without relying on Playwright's navigation-event heuristics.

## Connections to Existing Knowledge

- Complements the general "DEFERRED-SCOPE FOLLOW-UP MUST BE FILED, NOT JUST PROMISED"
  guardrail already in the TODO-task orchestration prompt.
- Sibling pattern to `headless-orchestration-no-browser-mcp-transient-playwright-install.md`
  for verifying UI behavior without an interactive session — this task additionally
  needed to fabricate the *server-rendered fixture* side (no WP/MySQL stack at all, not
  just no browser), which that doc doesn't cover.

## Actionable Takeaways

- Before attempting a full-surface rewrite in response to an architecture-purity
  rejection, ask: "can the specifically-named technology own the specifically-named
  responsibility without me needing to also rewrite what's downstream of it?" If yes,
  that's very likely the responsible scope — do that, state the boundary explicitly, and
  file the rest as tracked follow-up work rather than either overreaching (risky) or
  under-delivering (re-litigating the rejection).

## Addendum (review session, same day): a Playwright full-reload detection gotcha

Independently reviewing PR #772, re-verification used the exact static-fixture +
real-built-bundle technique this doc recommends, built from scratch by the reviewer
(not reusing the implementer's harness) — 18/18 checks passed, corroborating the
pattern is reproducible by a second, context-free session.

One methodology bug surfaced and is worth recording since it isn't obvious: an initial
draft asserted "no full reload" by listening for Playwright's `page.on('framenavigated')`
and expecting zero events on a client-side (pushState-driven) navigation. This is
**wrong** — Chromium/Playwright fires `framenavigated` for *same-document* navigations
too (History API pushState/replaceState, and hash changes), not just real document
loads, so the assertion false-failed on a correctly-working router. The fix: assert on
`page.on('load')` instead (or the `window.__pageLoads`-counter approach this doc already
recommends) — `load` only fires once per real full document navigation, which is what
"no full reload" actually needs to prove. `framenavigated` answers "did the URL change,"
`load` answers "did the document reload" — they are different questions and only the
second one is the acceptance criterion.

**Takeaway**: when building a Playwright check for "this navigation did not cause a full
page reload," never use `framenavigated` (or a frame-URL-change listener) as the signal —
use `page.on('load')`, a `window.__pageLoads` counter set once in the initial document's
inline script, or `performance.getEntriesByType('navigation').length` compared
before/after. All three are blind to pushState-only URL changes; `framenavigated` is not.
