---
title: Cached permalink locale-leak — read-time re-localize can only ADD a missing prefix, never fix a WRONG one
source: task 869em7xex, a client Insights (a client-platform), PR #1154
type: discovery
date_integrated: 2026-08-20
tags: [wordpress, i18n, caching, root-cause-analysis, a client-platform]
relevance_to_jengo: recurring class of bug on any page that caches get_permalink()/get_term_link() output and localizes it on read
---

# Cached permalink locale-leak

## Core Claims

1. A page that caches `get_permalink()`/`get_term_link()` output in a transient, then applies a
   "add the current locale's prefix if missing" function on read (this codebase's `bi_locale_url()`),
   is only safe if the RAW cached value is genuinely locale-agnostic. If the permalink builder can
   ever hand back a value that already carries SOME locale's prefix (not necessarily the one the
   cache-rebuilding visitor was using), the read-time step cannot detect or correct it — it only
   knows how to add a prefix when none is present, or recognize its OWN visitor's prefix already
   there. A wrong prefix from a different locale passes through unchanged.
2. This produces a bug that is invisible during normal QA: the symptom only reproduces in the narrow
   window right after the cache rebuilds while some non-default-locale request happens to be the one
   that triggers it (an hourly transient in this case). A tester loading the page minutes later, after
   a same-locale or default-locale rebuild, sees nothing wrong.
3. The correct fix is at the WRITE site (the permalink builder itself), not the READ site (the
   existing localize-on-read pass). Stripping any accidental locale prefix before the value is ever
   cached guarantees the invariant the caching layer already assumes ("cached urls are locale-neutral")
   actually holds.

## Key Concepts

- **Read-time localize pattern**: cache raw, add locale prefix once per request on read. Common,
  correct pattern for locale-agnostic caching — IF the raw value really is raw.
- **Write-time normalize**: stripping/validating a value at the point it is produced, so every
  downstream consumer (cached or not) inherits a guaranteed-clean value instead of each consumer
  re-deriving cleanliness independently.

## Architecture / Mechanism

`CleanUrls::type_permalink()`/`category_permalink()` (WordPress `post_type_link`/`term_link` filters)
build permalinks from a stable term slug / post_name — inputs that never carry a locale themselves.
Added a `strip_locale_prefix()` step there (checks the URL's first path segment against the site's
active language codes from `bi_get_active_languages()`, strips it if it matches) so these filters can
never hand back a locale-tainted value to ANY caller, cached or not — closing the gap at the one place
both code paths share, instead of only patching the one page (`archive-bcc_type.php`) where the
symptom was reported.

## Implications for Jengo

When investigating a report like "translated content occasionally shows the wrong locale, but I can't
reproduce it right now" on any page backed by a locale-agnostic transient/cache + read-time localize
step: don't stop at "the read-time function looks correct" — check whether the WRITE path (whatever
produces the raw cached value) can itself ever be locale-contaminated. The read-time function being
provably correct in isolation (verified here via `test_bi_locale_url_harness.php`, all scenarios
passing) is not evidence the end-to-end pipeline is correct if the input contract it assumes doesn't
actually hold.

## Connections to Existing Knowledge

- Same file's own prior fix, task 869ecbtnk, established the "cache raw, localize on read" pattern
  for `archive-bcc_type.php`'s `$by_era`/`$by_family`/`$family_meta` — this task's bug is why that
  pattern alone wasn't sufficient.
- `jengo-knowledge-private/knowledge/headless-verify-wp-stm-seed-idempotency-via-fakewpdb-stub.md` —
  same general technique (extract real function bodies via regex+eval, stub just enough WP surface)
  used here to test `CleanUrls::strip_locale_prefix()` and the full cache-write/cache-read round trip
  without a live WordPress install.

## Actionable Takeaways

- When a page caches ANY `get_permalink()`/`get_term_link()` output and re-localizes on read, add a
  test that specifically simulates a raw cached value carrying the WRONG locale's prefix (not just
  "no prefix" and "current locale's prefix") — this is the scenario the existing regression suite for
  `bi_locale_url()` never covered before this task.
- When two sibling PRs both add new keys to the same version-gated translation-seed array
  (`bi_home_category_type_translation_seed()` here), expect a merge conflict on the version-bump line
  itself, not just the key list — both branches independently pick the "next" version number. Resolve
  by keeping both key additions and bumping past whichever version landed first on develop.
