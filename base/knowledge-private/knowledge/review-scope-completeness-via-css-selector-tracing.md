---
title: Verify frontend scope completeness/precision by tracing PHP call sites against the exact CSS selectors carrying the shared constant
source: task 869ehpfc5 (a client Insights, brand image crop derivatives), PR #1026 review, 2026-08-14
type: framework
date_integrated: 2026-08-14
tags: [code-review, scope-check, css, wordpress, verification-gate]
relevance_to_jengo: a reusable reviewer technique for "unify N rendering call sites under one shared constant/derivative" tasks — distinct from the review protocol's existing branch-diff SCOPE CHECK (line-count/file-area heuristic), this checks scope at the markup/selector level instead.
---

# Verify frontend scope completeness/precision via CSS selector tracing

## Core Claim

When a task's own technical notes name the specific CSS selector(s) that carry a
shared visual constant (an aspect-ratio, a fixed size, a shared class), a reviewer
can verify BOTH completeness and precision of a PR's scope — not just "did every
named call site get touched" — by treating the CSS file itself as the source of
truth for which markup elements are actually governed by that constant:

1. Grep the CSS for every selector that references the new/updated shared
   variable (e.g. `var(--bi-img-ratio)`) — this is the definitive list of markup
   classes the constant is meant to control. Count them; the task's technical
   notes may cite a stale or incomplete count (e.g. "1400/860 on
   `.bdb-cat-nav-card__media` only" when it had actually spread to 4 selectors
   by review time).
2. For each such selector, grep the PHP templates for every element rendered
   with that class, and confirm each one's image source now goes through the
   new derivative/crop function rather than the old unconstrained one.
3. For any element with a SIMILAR name or purpose that the task's prose might
   plausibly also mean (e.g. `.bi-tf-card__img` "Featured Types" section vs.
   `.bi-type-card__img` "featured-type-card" inside an era grid — both could
   textually match a Done-when bullet like "featured-type-card image"), check
   that element's OWN CSS rule specifically. If it lives in a different
   stylesheet with its own deliberately different sizing (fixed height +
   `object-fit: cover`, no `aspect-ratio` at all) rather than the shared
   selector list from step 1, it is confirmed out of scope — not a missed site.

This closes a gap plain damage/diff-size scope checks can't: a PR can touch
exactly the right number of files and lines while still (a) missing a site the
CSS reveals is governed by the same rule but the task's own notes forgot to
name, or (b) wrongly appearing incomplete to a reviewer who assumes a
similarly-named element must also be in scope, when the CSS itself proves it
isn't.

## Architecture / Mechanism

```bash
# 1. Find every selector actually carrying the shared constant (source of truth,
#    not the task's prose, which can be stale by review time — see
#    refinement-technical-notes-stale-by-implementation-time.md for the general
#    "technical notes go stale" pattern this is a specific case of).
grep -n "aspect-ratio" wordpress/theme/assets/css/brand-home.css
# -> 4 hits, all now `var(--bi-img-ratio, 1400/860)`

# 2. Grep the PHP templates for every element rendered with each selector's class,
#    confirm each now calls the new derivative function.
grep -n "bi_grid_image\|bi_crop_image" wordpress/theme/*.php

# 3. For a lookalike element the task's prose could also mean, check ITS css rule
#    specifically — different stylesheet + different sizing strategy (fixed
#    height, object-fit, no aspect-ratio at all) is confirmatory, not just
#    circumstantial.
grep -n "\.bi-tf-card__img" wordpress/theme/assets/css/*.css
# -> main.css, `height: 150px`, no aspect-ratio — confirmed a genuinely
#    different, deliberately out-of-scope card style, not a missed site.
```

## Implications for Jengo

- Use this whenever a review task's Done-when says "every X image/card/slot" and
  the technical notes name a specific CSS rule as the mechanism — the CSS file is
  a more reliable scope boundary than either the task's prose (can be stale) or
  a class-name pattern-match (can be misleading when two elements share
  vocabulary like "featured type card" but not implementation).
- Pairs with the existing SCOPE CHECK branch in the review protocol
  (`orchestrator-review-status-reque-loop`-adjacent, branch-diff/line-count
  heuristic) — that one catches "way more changed than the task described";
  this one catches "the right amount changed, but is it the right *set* of
  things."
- When the technique confirms a candidate site is correctly OUT of scope, say so
  explicitly in the merge comment/registry note (named the specific lookalike
  and why it's excluded) — this pre-empts a future reviewer or QA pass wasting a
  cycle re-litigating the same "did they miss X" question.

## Connections to Existing Knowledge

- Sibling technique to `headless-verify-gd-image-pipeline-via-cli-extension-flag-plus-eval-extraction.md`
  (same task/PR, same review session) — that one verifies the derivative
  pipeline's *correctness*; this one verifies the derivative pipeline's
  *coverage*. Both were needed to fully clear this PR's Done-when criteria.
- Related to `refinement-technical-notes-stale-by-implementation-time.md` — the
  general principle that a task's own technical notes are a claim to verify
  against current code, not a fact to inherit; this doc is the specific
  CSS-selector-count instance of that (a team member's own correction — 4 sites instead
  of the ticket's originally-cited 1 — was itself already right by the time
  this PR was reviewed, but a reviewer should still verify it directly rather
  than trust either version of the count).

## Actionable Takeaways

- Before approving a "unify N rendering sites under one constant" PR, grep the
  stylesheet for the constant's own selector list as the authoritative scope
  boundary, not the task description's cited count.
- Don't flag a similarly-named element as a missed site without checking its
  own CSS rule first — vocabulary overlap ("featured type card") is not proof
  of shared implementation.
