---
title: a client Insights - mobile clamp() percentage exceeding desktop's is an oversize root cause
source: task 3199, refinement session, 2026-09-10
type: pattern
date_integrated: 2026-09-10
tags: [a client-insights, css, clamp, mobile, responsive, refinement]
relevance_to_jengo: recurring CSS sizing bug shape on this repo's several "seal/shield over photo" elements; also demonstrates grounding a mobile-too-big complaint in exact pixel math without a live render, appropriate for a refinement pass
---

# Mobile clamp() percentage larger than desktop's mobile-oversize bug

## Core Claims
1. a client-platform's homepage has a "Certification introduction" section (task 3053,
   PR #1372) with a a client Certified Classic shield (`.bi-home-cert__seal`) absolutely
   positioned over a photo (`.bi-home-cert__photo`), deliberately overlapping the photo's
   left edge ("jumping out of it").
2. The desktop rule sizes the shield at `width: clamp(120px, 20%, 200px)`. The
   `@media (max-width: 900px)` override instead uses `clamp(100px, 28%, 160px)` — a
   *bigger* percentage than desktop, not a smaller one.
3. Because the section collapses to a single column on mobile, `.bi-home-cert__visual`
   (and therefore the photo) is the full content width, not half a wide desktop
   container — so the same or a larger percentage of a *relatively smaller* container
   produces a shield that's proportionally much bigger against the photo than on desktop,
   even when the absolute pixel size is similar.
4. This exact site has a SECOND "shield over hero photo" element with the same motif —
   `.bdb-cat-hero__seal` (page-bcc.php, Category/Type/Search/About hero) — but it is
   `display: none` at mobile widths (`a client-dashboard.css` ~L4140), so it cannot be the
   subject of any "shield covers the car on mobile" report. Any report describing a
   mobile-visible oversized shield/seal on this site is the homepage cert section, not
   the shared `.bdb-cat-hero` component, by elimination.
5. Root cause pattern, generalizable: when an absolutely-positioned decorative overlay is
   sized as `clamp(min, X%, max)` relative to a container that ALSO changes size at the
   same breakpoint (e.g. a grid column collapsing to full-width), check whether X% itself
   also changed at that breakpoint, and in which direction. Keeping X% the same (or
   increasing it) while the container shrinks/widens produces a non-obvious oversize
   regression that a naive "same clamp values, just fewer columns" read would miss.

## Key Concepts
- `--bi-shell-gutter`: `clamp(1rem, 4vw, 3rem)` above 640px, hard-pinned to `22px` below
  640px (`tokens.css` ~L201-264, task 3191). Needed to compute real content width at a
  given viewport for clamp-percentage math without rendering anything.
- `--bi-shell-maxw`: `1400px` (`tokens.css` L201) — the container cap above which gutter
  math no longer determines content width.

## Architecture / Mechanism
At 390px viewport: content width = 390 - 2×22 = 346px. At 430px: 386px. Since the cert
section is single-column below 900px, `.bi-home-cert__visual` (and the photo) occupy that
full content width. 28% of 346-386px ≈ 97-108px, clamped to the 100-160px band → an
effective ~28-29% of the photo's own width. Desktop's 20% of a roughly half-width ~600px
container also lands near 120-130px, but that's only ~20% of ITS photo's width. The
mobile shield is therefore proportionally ~40% bigger relative to its photo than the
desktop shield is relative to its own — matching a "too big, blocks the car" report even
though nobody moved a single fixed pixel value.

## Implications for Jengo
- When refining (not yet implementing) a "mobile X is too big" report on this repo, this
  arithmetic — real content width via the shell-gutter/shell-maxw tokens, then run it
  through the element's own `clamp()` — is enough to confirm or falsify the reported
  cause and write a grounded Technical notes section, without a live render or Playwright
  pass. Save the actual pixel screenshot verification for the implementation session's
  How-to-test step.
- Before naming a specific CSS class as the culprit in a vague "shield/emblem/seal is too
  big" ticket on this repo, enumerate EVERY element matching that noun sitewide first
  (`grep -rn` for shield/emblem/seal across `wordpress/theme`) and rule out any that are
  hidden at the reported viewport (`display: none` in a mobile media query) — don't assume
  the first grep hit sharing the vocabulary is the one being reported.

## Connections to Existing Knowledge
- Sibling of `a client-insights-shell-token-verify-needs-box-sizing-border-box-3120.md` —
  same shell-token-driven pixel math technique, there for centering, here for an
  absolute-overlay percentage.
- Sibling of `a client-brand-skin-mobile-override-forgets-flex-centering-and-min-height.md`
  and other "mobile media query silently changes more/less than intended" bugs already
  logged for this repo's CSS.
- Distinct from task 3189 (small header-logo emblem color bug, `header.php`/`nav.css`,
  unrelated element, same-day sibling meeting-sourced ticket) — worth naming explicitly in
  any refined spec touching "emblem" on this board, since the vocabulary overlaps but the
  elements don't.
