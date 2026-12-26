---
title: get_terms()/get_posts() meta-key ordering silently drops rows missing that meta (WP_Query INNER JOIN)
source: a client-platform, task 869egbegp, 2026-08-10 (4th confirmed occurrence in this codebase)
type: discovery
date_integrated: 2026-08-10
tags: [wordpress, wp-query, wp-term-query, a client-platform, recurring-bug-class]
relevance_to_jengo: a client-platform is a recurring Jengo task source; this exact bug class has
  now been independently found and fixed FOUR times in this one codebase by different sessions
  that didn't know about each other's fix — a proactive grep would have caught 2 of the 4 before
  a human ever reported symptoms.
---

# get_terms()/get_posts() meta-key ordering silently drops rows missing that meta

## Core Claims

1. Passing `'orderby' => 'meta_value'` or `'meta_value_num'` together with `'meta_key' => 'x'`
   directly into `get_terms()` (WP_Term_Query) or `get_posts()`/`WP_Query` makes WordPress
   **INNER JOIN** the term-meta/post-meta table on that key to sort.
2. Any term/post that has **never had that meta key saved at all** (not even as `0` or `''`) is
   **silently excluded from the result set entirely** — not sorted last, not sorted first, just
   gone. No error, no warning, no empty placeholder.
3. This reproduces as "fewer items than expected" / "an empty section that should have content" /
   "the total count on this page doesn't match the total count on that page" — symptoms that look
   like a data problem (missing categorization, missing sync) long before anyone suspects the
   query itself.
4. The fix is always the same shape: fetch the terms/posts with NO meta key in the query at all
   (so no join is added), then `usort()` in PHP — reading the meta value with `get_term_meta()` /
   `get_post_meta()` per row (which returns `''`/`0` for a genuinely missing key, never excludes),
   defaulting missing values to `0` and tie-breaking alphabetically/by-name.

## Confirmed occurrences in a client-platform (chronological)

| # | File | Meta key | Symptom | Fix commit/PR |
|---|------|----------|---------|----------------|
| 1 | `front-page.php` | `display_order` (top-level categories) | Homepage nav missing a real top-level category | 869e6a4n2 round 11 |
| 2 | `archive-bcc_type.php` | `production_years` (all types) | `/types/` archive undercounted types (112 vs true 132) | pre-existing fix, already in repo when found |
| 3 | `taxonomy-bcc_category.php` | `display_order` (subcategories + top categories) | "Classic Era doesn't show subcategories in a bar" | 869egbegp / PR #901 |
| 4 | `single-bcc_type.php` | `production_years` (sibling types in same category) | Undated sibling types silently missing from "Other Types" bar | 869egbegp / PR #901 |

Occurrences 1 and 2 were each fixed once, independently, with an in-repo comment explaining the
bug — but the comment lived only in that one file. Occurrences 3 and 4 existed in the SAME
codebase, using the IDENTICAL query shape, unfixed, until this session found and fixed them too.
Grepping `orderby.*meta_value` across the theme directory at the start of any a client-platform
task touching category/type listing or ordering would have surfaced all four in one pass.

## Implications for Jengo

- **Before writing or reviewing ANY new `get_terms()`/`get_posts()`/`WP_Query` call in
  a client-platform that sorts by a custom meta field**, grep the target file (and ideally the
  whole `wordpress/theme/` + `wordpress/plugins/` tree) for the existing pattern:
  `grep -rn "orderby.*=>.*'meta_value" wordpress/theme wordpress/plugins`
  — a hit not already using the fetch-then-usort pattern is a live instance of this bug.
- **When a a client-platform task's symptom is "fewer X than expected" / "an item that should be
  there isn't"**, checking for this bug class is a cheap, high-signal first move — cheaper than a
  live-data/content investigation, and it has now paid off on 4 separate tasks.
- This is specific to WordPress's `WP_Term_Query`/`WP_Query` meta-ordering implementation, not a
  general PHP or SQL pattern — the INNER JOIN happens inside WordPress core when `meta_key` is
  present in the query args, regardless of whether `meta_query` is also set.

## Actionable Takeaways

- Treat `orderby=meta_value(_num)` + `meta_key` in a `get_terms()`/`get_posts()` call as a code
  smell worth a proactive grep sweep whenever touched, not just a reactive fix when a symptom is
  reported.
- The fetch-then-usort-in-PHP fix pattern is safe to copy verbatim (see `front-page.php`'s
  `$_top_terms`/`usort` block, or this task's PR #901 diff) — it's now proven correct across 4
  independent applications in this exact codebase.

## Connections to Existing Knowledge

- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — a different a client-platform
  recurring-pattern class (a comment claiming reuse that was never actually wired), same lesson
  that this codebase's own prior fixes are a reliable early-warning signal worth grepping for.
