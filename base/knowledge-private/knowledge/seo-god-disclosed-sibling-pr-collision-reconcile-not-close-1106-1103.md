---
title: Disclosed sibling-PR collision on the same file — reconcile both sides, don't treat as a superset case
source: task 1106 (JengoWork board 5, SEO God), PR #804 review session, 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [review, merge-conflict, seo-god, wordpress-plugin, sibling-pr, code-review-checklist]
relevance_to_jengo: extends the existing CROSS-TASK-CONVERGENT-PR-SUPERSET / stacked-sibling-merge review checks with a variant where the sibling PR's own body pre-discloses the exact collision and asks for reconciliation rather than one side winning
---

# Disclosed sibling-PR collision, reconcile-in-place variant

## Core Claims

1. Two same-day sibling ClickUp tasks (1103 "example.com homepage dateModified" and 1106
   "cross-site Content Freshness checker") independently added near-identical freshness-date
   logic to the exact same WordPress plugin file (`class-schema-injector.php`) for two
   *different* schema blocks (Person vs WebSite) that happen to live in the same class.
2. The SECOND PR to open (#805, task 1103) explicitly disclosed the collision in its own PR body:
   *"sibling task 1106 / PR #804 is concurrently adding the same freshness signal to the WebSite
   schema in this same file via its own get_homepage_dates() helper... Whichever merges second
   should reconcile the two near-identical private helpers into one."* PR #805 merged first
   (during THIS session's own verification window on PR #804 — a live instance of the
   concurrent-merge race the review protocol already warns about elsewhere).
3. This is NOT a CROSS-TASK-CONVERGENT-PR-SUPERSET case: neither PR's diff is a strict superset
   of the other. Both private methods (`get_homepage_dates()` for WebSite,
   `get_homepage_modified_date()` for Person) are independently necessary and were kept as
   separate methods rather than merged into one, because they have genuinely different
   semantics: local post_date via `get_the_date()`/`get_the_modified_date()` (matching the
   established `get_webpage_schema()` convention) vs. GMT `post_modified_gmt` via
   `get_post_field()`+`mysql2date()` (matching WP core's own RSS `<lastBuildDate>` idiom); and
   different empty-value handling (WebSite omits the field entirely when unknown; Person always
   emits a value, falling back to `gmdate('c')` i.e. "now"). Folding them into one shared method
   would have required resolving that semantic difference — out of scope for a review session on
   an unrelated task, and risky to do unreviewed.
4. **Resolving the conflict is where a real, pre-existing latent bug in the PR-under-review's OWN
   code surfaced.** Comparing the two near-identical implementations side by side showed 1106's
   `get_homepage_dates()` trusted `(int) get_option('page_on_front') > 0` alone, while 1103's
   `get_homepage_modified_date()` correctly gated on `'page' === get_option('show_on_front')`
   first. WordPress does NOT clear `page_on_front` when a site switches "Settings > Reading"
   back to "Your latest posts" — the option value persists as a harmless leftover. Without the
   `show_on_front` gate, a site that once had a static front page and later switched back to a
   posts-index homepage would silently resurrect the old front page's stale dates in WebSite
   schema forever. Fixed in the same merge-resolution commit, with a new regression test ("a
   stale page_on_front id is ignored when show_on_front is not 'page'").
5. Test-file conflicts required more care than the production-code conflict: both PHP test files'
   WP-function-stub blocks conflicted (each side stubbed `get_lastpostmodified`/`mysql2date`
   slightly differently), and one already-merged, unconflicted test block (task 1103's own
   "Test 6") used a DIFFERENT global variable name (`$GLOBALS['_last_post_modified']`) than the
   PR-under-review's conflicting block (`$GLOBALS['_lastpostmodified']`) for the same underlying
   WP function's return value. Naively keeping only the PR-under-review's naming would have
   silently broken the already-merged, unconflicted Test 6 the moment both landed — git's
   conflict markers only flagged the OVERLAPPING lines, not this cross-block naming mismatch
   sitting in an untouched region of the same file.

## Key Relations

- This is a same-file, complementary-purpose sibling collision → the correct move is a real
  3-way merge with manual reconciliation, not closing either PR as superseded (contrast with
  `review-cross-task-convergent-pr-superset-869egbckn.md`, where one PR genuinely subsumes the
  other's user-visible behavior).
- Disclosure quality matters: PR #805's own body named the exact conflicting function, the exact
  sibling task/PR, and an explicit ask ("whichever merges second should reconcile") — this made
  the reconciliation fast and low-risk. A reviewer encountering an undisclosed version of the
  same collision would need to independently derive all of this from a bare `CONFLICT (content)`
  marker.
- Comparing two independently-written, near-identical implementations of "the same idea, applied
  to a sibling entity" is a cheap, high-yield way to find a latent bug in either one — this is
  the same value proposition as `a client-platform-scalar-snapshot-third-recurrence-datastatus.md`
  and the TWIN-ENTITY-EDITOR-ASYMMETRIC-FIX check family, but the trigger here is a live merge
  conflict forcing the comparison, not a deliberate audit.
- Global-variable-naming drift between two independently-authored PHP test files' stub blocks is
  invisible to git's line-based conflict detection whenever the drift sits in an unconflicted
  region — the same shape of gap as the "stowaway semantic duplicate" and "stale comment survives
  clean auto-merge" entries already in the review checklist, applied to test fixtures rather than
  production code or prose.

## Implications for Jengo

- When resolving a merge conflict where BOTH sides add near-identical logic for different-but-
  related entities in the same class, don't reflexively fold them into one shared helper just
  because they look almost the same — check for a real semantic difference (timezone handling,
  empty-value policy, established per-caller conventions) before merging implementations. Keeping
  them separate with a clear doc-comment cross-reference is often the correct, lower-risk choice.
- When a merge conflict's two sides are similar-but-not-identical, treat it as a natural
  opportunity for the ADJACENT-FIX-REGRESSION-style comparison — read both fully, not just enough
  to combine them mechanically. The bug found here (missing `show_on_front` gate) was invisible
  to the PR's own build/test verification (16 backend .NET tests + PHP sweep, all green) because
  none of its own tests constructed the "stale page_on_front, show_on_front no longer 'page'"
  scenario — only the sibling implementation's more careful check made the gap visible by
  contrast.
- When resolving PHP test-stub conflicts across files that share a WP-function stub surface,
  grep for OTHER, already-merged test blocks in the same file that consume the same stubbed
  global under a DIFFERENT name before picking one naming convention — an unconflicted block can
  silently break the moment the merge lands, with no conflict marker to flag it.

## Connections to Existing Knowledge

- `review-cross-task-convergent-pr-superset-869egbckn.md` — the superset variant of same-day
  sibling collisions; this doc's case is the complementary "genuine reconciliation needed"
  variant.
- `a client-platform-scalar-snapshot-third-recurrence-datastatus.md` and the
  TWIN-ENTITY-EDITOR-ASYMMETRIC-FIX / ADJACENT-FIX-REGRESSION checks — same value proposition
  (comparing near-identical implementations surfaces a latent bug in one), different trigger
  (forced by a live merge, not a deliberate audit pass).
- `ownernl-datemodified-schema-1103-pr805-pr1-review.md` — the sibling task's own memory
  entry; PR #805 is the concurrent partner in this collision.

## Actionable Takeaways

- Confirmed live: PR #804 (task 1106) merged clean after reconciliation — build clean, 725/725 +
  1014/1014 .NET tests pass, full PHP sweep passes (40/40 in test-person-schema.php including the
  new regression test, 14/14 in test-764-person-schema.php, 2 pre-existing unrelated failures
  confirmed identical on develop).
- No protocol file update made this session — the existing review checklist's merge-conflict
  guidance (STOWAWAY SEMANTIC DUPLICATE, REFACTOR-VS-CONCURRENT-FEATURE-ADDITION, etc.) already
  covers the mechanics; this doc adds a named example of the "disclosed reconciliation" sub-case
  for future pattern-matching, not a new checklist rule.
