---
title: Review — sibling image-decode function shares an unguarded crash class the PR only fixed once
task: 869ehwpnu
pr: a client-Insights/a client-platform#1027
date: 2026-08-14
---

## Pattern

A PR adds a decode-size guard (pixel-count check before `imagecreatefromjpeg`/
`imagecreatefrompng`, to avoid PHP memory-exhaustion fatals) to ONE image-cache
function, `bi_cached_image_preview_rel()` in `wordpress/theme/functions.php`.
The fix is correct, well-tested (isolated logic test covering the 127MP/12MP/
exact-40MP-boundary cases), and matches the task's technical notes exactly.

But the codebase has a **second**, independently-written decode function —
`bi_write_webp_variant()` — that does the exact same
`getimagesize()` → `imagecreatefromjpeg`/`imagecreatefrompng`/`imagecreatefromwebp`
sequence with **zero** pixel-count guard, and it sits directly downstream of
the first function in the homepage's own synchronous rendering pipeline:

```
front-page.php:261 (type slider, foreach over ALL types)
  bi_type_image()                        → routes through the NOW-GUARDED
  → bi_maybe_preview_local_upload_url()    bi_cached_image_preview_rel(),
                                            correctly falls back to the
                                            oversized original file
  → bi_grid_image()
    → bi_write_webp_variant()             ← UNGUARDED, decodes the same
                                             oversized original file again
```

Same shape a second time via the hero images
(`bi_hero_image_pair()` → `bi_remote_image_sync()` → `bi_build_remote_webp()`
→ `bi_write_webp_variant()`), deliberately synchronous because the hero is
the homepage's LCP element.

So the PR's own stated acceptance criterion — "Verified against the reported
127MP Wikimedia photo … page loads instead of fataling" — does not actually
hold for the homepage, the exact page the bug report named, because the
fallback file the first guard correctly produces gets handed straight into a
second, unguarded decode two function calls later.

## Why this is easy to miss

- The task's technical notes named exactly one function
  (`bi_cached_image_preview_rel()`) with literal code to add. A diff-scoped
  review that only checks "does the guard match the technical notes" never
  looks past that one function.
- `bi_write_webp_variant()`'s callers are named `bi_grid_image()` /
  `bi_grid_image_async()` — nothing in the names suggests they call a decode
  function at all, let alone the vulnerable kind.
- Most of the site's other templates (archive/category/type-detail/search/
  collection pages) correctly use the **async** variant
  (`bi_grid_image_async()`), which defers decode to a cron worker and so
  never crashes a live page request — only `front-page.php` uses the
  synchronous `bi_grid_image()`, deliberately, for exactly 3 call sites (hero
  ×2, type slider ×1; a 4th is inside `<?php if (false) : ?>` dead code).
  That asymmetry (homepage sync, everywhere else async) is easy to miss
  without grepping every template for both names.

## Detection method used

1. Read the full `bi_cached_image_preview_rel()` function to confirm the new
   guard's placement/logic was correct (it was).
2. Per the task's own description ("homepage and every Type/category/search
   page share this image-caching code"), grepped every theme template for
   every caller of the touched function's OWN callers
   (`bi_local_cached_remote_image`, `bi_maybe_preview_local_upload_url`) to
   map which pages actually exercise the guarded path.
3. Separately grepped for the sibling decode-sounding functions
   (`bi_write_webp_variant`, `bi_write_webp_crop`) and their sync vs. async
   wrapper pairs, then grepped every template for which wrapper (sync or
   async) each page actually calls.
4. Cross-referencing #2 and #3 surfaced the exact chain: the homepage's own
   type-slider loop feeds the guarded function's fallback output directly
   into the unguarded one.

## Generalized check

When a PR adds a size/resource-exhaustion guard to one decode/processing
function, grep the **entire file** for every other function with a
structurally identical operation (same `getimagesize()`-then-`imagecreatefrom*`
shape, same `download-then-process` shape, etc.) — not just the one the task's
technical notes named — and check whether any of THOSE functions sit
downstream of the guarded one in the actual page-render call chain the bug
report described. A guard that only stops one function's own crash doesn't
help if its own fallback value is immediately fed to an unguarded sibling.

## Outcome

CHANGES REQUESTED posted on both ClickUp (869ehwpnu → todo) and as a PR
comment (a client-Insights/a client-platform#1027) — `gh pr review
--request-changes` failed because the reviewing session's own GitHub identity
had opened the PR ("Can not request changes on your own pull request"); a
plain PR comment was used instead. Suggested fix: mirror the same guard at
the top of `bi_write_webp_variant()` right after its own `getimagesize()`
call — its callers already fall back to the original URL on a `false`
return, so no caller changes are needed.
