---
title: a client-platform header.php has a single render owner — no React-side duplicate to update
source: task 869etqynh, PR #1280 (nav wordmark + mobile B-emblem), review session 2026-09-01
type: discovery
date_integrated: 2026-09-01
tags: [a client-platform, wordpress, react, header, nav, dual-owner-check, review]
relevance_to_jengo: prevents wasted review time chasing a React-side "gap" on header/nav changes that doesn't exist
---

# a client-platform header.php: single render owner, unlike front-page.php

## Core Claim
Unlike `front-page.php`/`HomePage.tsx` (documented dual-owner pattern — see
`headless-verify-vanilla-js-serverside-render-via-synthetic-fixture-plus-two-render-path-convention.md`),
`wordpress/theme/header.php` has **no React-side duplicate at all**. It is
server-rendered once on every hard page load (WP or React-shell page) and
persists unchanged across React's soft-nav content swaps — `PublicRouter`
never re-renders the header.

## Evidence
Repo-wide search (git tree at PR #1280's head, `765cfaf...`) for any
`.tsx`/`.ts` file containing "header", "logo", or "nav" in its path under
`wordpress/react-frontend/src` returned zero component files — only two
router *tests* (`PublicRouter.homeSoftNav.test.tsx`,
`PublicRouter.samePageLogoScroll.test.tsx`) reference nav/logo behavior, and
they test scroll/soft-nav interaction with the DOM header, not a rendered
duplicate. A vestigial `react-frontend/public/css/nav.css` exists (an old
text-based `.bi-nav__brand`/`.bi-nav__sub` lockup, structurally stale vs. the
current image-based header.php) but is not linked from `index.html`, which is
itself a Vite dev-only mock-data shell, not the production entry.

## Implications for Jengo
When reviewing a header/nav visual change (logo, menu, language switcher) on
this repo, do **not** run the PARALLEL-IMPLEMENTATION-PATH-UNGATED or
dual-owner check against the React tree — there is nothing there to update.
The task's own "test in both the WP front-end and the React app" instruction
is satisfied automatically once `header.php` is correct, since React never
re-renders it. This is the opposite of `front-page.php`'s homepage content,
which genuinely does need both `.php` and `.tsx` updated.

## Connections to Existing Knowledge
- `headless-verify-vanilla-js-serverside-render-via-synthetic-fixture-plus-two-render-path-convention.md`
  (the dual-owner case this note is the negative/contrast example for)
- `headless-verify-react-spa-router-via-real-vite-build-static-harness-869ervwz0.md`
  (PublicRouter soft-nav mechanics, confirms header persists across soft-nav)

## Actionable Takeaways
Before flagging a "React frontend not updated" gap on a a client-platform
visual-change task, grep `wordpress/react-frontend/src` for a component
actually rendering the affected markup — absence is a legitimate "nothing to
do here," not an incomplete search.
