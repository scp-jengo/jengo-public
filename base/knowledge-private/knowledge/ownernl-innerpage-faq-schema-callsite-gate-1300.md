---
title: example.com inner-page FAQPage schema blocked by a call-site gate duplicating the resolver's own logic
source: JengoWork task 1300, PR #3 (owner/owner-wp-theme)
type: pattern
date_integrated: 2026-09-03
tags: [wordpress, seo, structured-data, faq-schema, example.com, gating-bug]
relevance_to_jengo: recurring bug class on this theme — a resolver function already handles the general case correctly, but a redundant condition at the call site silently narrows it back down
---

# example.com inner-page FAQPage schema blocked by a call-site gate

## Core Claims

1. Task 1298 added `mdj_get_homepage_faq_items()` to `functions.php` — it already branches
   correctly on `is_front_page()` (homepage `mdj_homepage_faq` option) vs. any other singular
   page (`get_post_meta($post_id, 'b2bk_qa_items', true)`).
2. The `header.php` call site that emits the FAQPage JSON-LD wrapped that already-general
   function in a REDUNDANT `is_front_page() ? mdj_get_homepage_faq_items() : array()` ternary —
   short-circuiting to empty on every non-front page before the resolver's own per-page branch
   could ever run.
3. Effect: any inner page with a real, visible FAQ accordion (`/impact/`, `/posts/`, and any
   future page with `b2bk_qa_items` post meta) rendered the FAQ HTML via
   `template-parts/faq-section.php` but never got matching FAQPage schema — an AI-answer-engine
   visibility gap identical in shape to task 1298's original homepage bug, just one layer up.

## Key Relations

- A resolver function being genuinely correct and general does NOT mean every caller uses it
  correctly — a caller-side gate can re-implement (and get wrong) a narrower version of logic
  the callee already handles.
- This is the same bug *class* as task 1298 (`wp_reset_postdata()` polluting `get_the_ID()`,
  making a `!get_the_ID()` gate unreachable) but a different bug *mechanism*: there the gate was
  unreachable due to external state pollution; here the gate was reachable but simply too narrow,
  duplicating logic instead of trusting the function it called.

## Fix

Removed the ternary; header.php now calls `mdj_get_homepage_faq_items()` unconditionally. The
function's own internal branching (front page vs. singular page vs. neither → `array()`) is the
single source of truth for "does this page have FAQ content," so schema and the visible
accordion can never drift apart again — for `/impact/`, `/posts/`, or any future page.

## Actionable Takeaways

- Before adding conditional logic around a call to a resolver/helper function, check whether the
  function ALREADY handles the case being gated for — a caller-side condition that mirrors (or
  narrows) the callee's own logic is a code smell, not a safety net.
- On this theme specifically: any future `header.php` JSON-LD block that calls into a
  `mdj_get_*_items()`-style resolver should call it unconditionally and trust the resolver's own
  `is_front_page()`/`is_singular()` branching, rather than re-gating at the call site.
- Verification pattern reused from task 1298: standalone PHP render simulation (stub
  `is_front_page()`/`get_the_ID()`/`get_post_meta()`/`get_option()`, `require` or copy the real
  resolver + the real header.php JSON-LD block, run 3 scenarios — front page / inner page with
  FAQ / inner page without FAQ) proves correctness without a live WordPress install, before
  deploying live via the theme's established FTP-surgical-patch pattern (git branches lag live
  significantly on this repo — same as tasks 764/901/957/1103/1298).

## Connections to Existing Knowledge

- [[owner-wp-theme-wp-reset-postdata-pollutes-get-the-id-on-latest-posts-homepage-1298]] —
  the sibling homepage bug (unreachable gate via state pollution, vs. this task's reachable-but-
  too-narrow gate).
