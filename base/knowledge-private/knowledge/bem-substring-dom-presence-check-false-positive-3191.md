---
title: innerHTML.includes() on a BEM class name gives false positives — use exact selector match for DOM-presence checks
source: task 3191 (a client Insights, phone gutter token unification), PR #1389 review, 2026-09-10
type: discovery
date_integrated: 2026-09-10
tags: [css, verification-methodology, playwright, bem, a client-platform]
relevance_to_jengo: reusable gotcha for any live-DOM-presence check run before/alongside a Playwright CSS verification
---

# innerHTML.includes() on a BEM class name gives false positives — use exact selector match

## Core Claim

When checking whether a CSS class targeted by a fix is actually rendered on a live
page (a necessary precondition before trusting a computed-style verification), a
substring check like `document.body.innerHTML.includes('bi-era-grid')` is not a
reliable presence test in a BEM-named codebase. `bi-era-grid__header` and
`bi-era-grid__row` (the classes a PR actually modified) can be completely absent
from every template in the repo while `bi-era-grid__all` (an unrelated sibling
element sharing the same block prefix) is very much present and renders — the
substring check reports "found" either way, hiding that the fix's real target is
unreachable.

## Architecture / Mechanism

On task 3191, a PR redefined `--bi-shell-gutter` and pointed ten previously-
hardcoded phone-breakpoint rules at it, including `.bi-shapes__head`/`__rail`
and `.bi-era-grid__header`/`__row`. A first-pass live check
(`document.body.innerHTML.includes('bi-era-grid')`) on `/types/` returned
`true`, suggesting the era-grid fix was live and checkable. A follow-up
`document.querySelectorAll('.bi-era-grid__header').length` returned `0`. Reading
the actual HTML around the substring match showed only
`<a class="bi-era-grid__all" href="...">Explore timeline →</a>` — a completely
different element (a "view all" link) that happens to share the `bi-era-grid`
block prefix with the two classes the PR modified. A repo-wide `git grep` then
confirmed `.bi-era-grid__header`/`__row` have zero template/JSX consumers
anywhere — the CSS the PR touched is dead code sitewide, unrelated to whether
`bi-era-grid__all` renders.

The same session also found `.bi-shapes__head`/`__rail` (another of the ten
named targets) intentionally disabled via a `<?php if ( false ) : ?>` guard from
an earlier, unrelated task (869e55xr6 — "we don't even have all body styles").
Neither dead-code finding blocked the review: the fix is still correct and
harmless (pure CSS, no markup change, ready the instant either section is
reactivated), it just meant those two of the ten named items couldn't be
confirmed by live rendering, only by static reasoning — lowering review
confidence slightly without changing the verdict.

## Implications for Jengo

- For any "is this element/class still live on the page" pre-check before a
  Playwright computed-style verification, use `document.querySelectorAll(sel).length`
  (exact class match) or `el.classList.contains(exactClass)` — never
  `innerHTML.includes(substring)` — whenever the codebase uses BEM-style naming
  (`block__element`), since sibling elements sharing a block prefix will produce
  false positives.
- When a task names several hardcoded values to convert and a live check shows
  some targets don't currently render, don't treat this as a defect in the PR —
  grep the whole template/JSX tree for the exact class (not the fix's own diff)
  to confirm it's genuinely dead sitewide, then note it as a confidence caveat in
  the review comment rather than a blocker. This is a lower-stakes cousin of the
  homepage-section-removal cluster (`a client-homepage-section-removal-coupled-neighbor-css-override.md`)
  — here the removal/disabling predates the reviewed PR entirely and the fix
  itself is inert-but-correct, not broken.

## Connections to Existing Knowledge

- `css-transition-midflight-false-positive-plus-class-specificity-shadowing.md` —
  same review session's live-injection methodology hit this sibling pitfall too
  (a mid-transition computed-style read looked like a failed fix); both are
  "the verification technique itself produced a misleading signal" gotchas for
  the same kind of Playwright CSS-delta-injection harness.
- `review-scope-completeness-via-css-selector-tracing.md` — the inverse
  direction (does the CSS cover every markup site); this doc is "does the
  markup the CSS targets still exist at all."
- `a client-insights-shell-token-verify-needs-box-sizing-border-box-3120.md` and
  `a client-insights-page-template-inline-style-block-orphaned-shell-3120.md` —
  the prior task (3120) that established `--bi-shell-gutter`/`.ch-page` as the
  base mechanism this task's own fix builds on.

## Actionable Takeaways

- Replace any `innerHTML.includes(<class-fragment>)` presence check with an
  exact `querySelectorAll` count before concluding a target element renders.
- When 1-2 of several named fix targets turn out to be dead/disabled code,
  state this explicitly in the review comment as a confidence caveat, not a
  defect — the fix is still correct, just currently unobservable.
