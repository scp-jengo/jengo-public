---
title: A a client-platform static CSS fixture without body.bi-brand-skin produces a false layout-break signal
source: task 3200 (a client Insights, PR #1397 review round 2)
type: gotcha
date_integrated: 2026-09-10
tags: [headless-verification, playwright, wordpress, css, a client-platform, code-review, false-positive]
relevance_to_jengo: extends headless-verify-wordpress-css-geometry-via-before-after-playwright-harness-3057.md and a client-brand-skin-scoped-override-plus-cascade-verify-869etqypm.md — a specific, easy-to-hit trap in the static-fixture verification technique itself
---

# `<body class="bi-brand-skin">` is load-bearing for any static-fixture layout check on this theme

## Context

Reviewing task 3200 (PR #1397, round 2): a mobile CSS fix scoping `.bi-reg-bar .bi-cta-group` /
`.site-footer__cta-actions.bi-cta-group` to `flex-direction: row` on phones. Built the standard
static-HTML-fixture-plus-real-CSS-files technique (see
`headless-verify-wordpress-css-geometry-via-before-after-playwright-harness-3057.md`) to verify
the reg-bar button pair renders on one row at 360/390/430px.

First pass used the full real enqueue chain (tokens/main/icons/nav/hero-cinema/brand-home/
buttons.css, verified against the actual `wp_enqueue_style` order in `functions.php`) but no
`<body>` class. Result: the reg-bar's two buttons rendered on **two separate rows even at
1440px desktop width** — looking exactly like a severe, PR-introduced layout regression.

## Root cause

`brand-home.css` overrides `.bi-reg-bar__inner`'s layout with
`body.bi-brand-skin .bi-reg-bar__inner { display: flex; flex-direction: column; align-items:
center; text-align: center; }`. Without `body.bi-brand-skin`, that rule never matches, so
`.bi-reg-bar__inner` falls back to its bare `main.css` definition — `display: flex;
justify-content: center;` with **no** `flex-direction` (defaults to `row`). With the eyebrow,
h2 title, and button group all competing for space in a flex row, the group gets squeezed
narrow enough to trigger its own `flex-wrap: wrap`, producing a "buttons stack on 2 lines" false
signal that has nothing to do with the PR under review — it reproduced at every viewport width
including 1440px, which was the tell that something in the fixture itself was wrong rather than
a real regression (a real regression from this PR's diff could not affect desktop, since the
diff is entirely inside `@media (max-width: 640px)`).

`BrandStyle::enabled()` defaults to `1` and adds `bi-brand-skin` to `body_class()` site-wide, so
every real page load carries this class — omitting it from a fixture silently tests a mode the
live site never actually runs in.

## Fix / rule for next time

Any static-fixture Playwright verification against this theme's shared components
(`.bi-reg-bar`, `.bi-curated-closing__actions`, anything under `.bi-*` that brand-home.css
re-skins) must set `<body class="bi-brand-skin">` in the fixture HTML, same as the real
`body_class()` output. Confirm this is actually necessary for the component under test by
grepping `brand-home.css` for `body.bi-brand-skin .<your-selector>` — components with no such
override (e.g. `.site-footer__cta-actions`, a bare isolated `.bi-cta-group` with no
eyebrow/title siblings) are unaffected and don't need it, but any component nested inside a
brand-home-reskinned ancestor will silently misrender in a fixture without it.

General signal that a fixture problem (not a real PR regression) is in play: the apparent
"break" appears at a viewport width, or in a component, the diff's own `@media`/selector scope
could not possibly reach.

## Cross-references

- `headless-verify-wordpress-css-geometry-via-before-after-playwright-harness-3057.md` — the
  base static-fixture technique this extends.
- `a client-brand-skin-scoped-override-plus-cascade-verify-869etqypm.md` — establishes
  `body.bi-brand-skin` as the live site's default skin and the convention for where new
  brand-skin-scoped rules belong; this doc is the verification-side corollary (what happens if
  your TEST fixture forgets the class the real site always sets).
