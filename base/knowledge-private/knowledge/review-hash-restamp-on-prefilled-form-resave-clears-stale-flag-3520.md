# Review check: "hash stamped on every save" + prefilled form = stale flag can never fire (task 3520)

**Date:** 2026-09-21 - JengoWork task 3520 / PR #43 (owner/simple-translation-manager, STM plugin)
**Verdict:** CHANGES REQUESTED (task -> todo, review_confidence 30)

## The pattern

Stale detection by source-hash comparison works like this: when a translation is saved,
store `md5(current source)`; later compare against the live source; mismatch = stale.
The hash must only be (re)stamped when the *translation itself* was (re)produced for the
current source. If a save path re-stamps it on every write, the mechanism is defeated the
moment that path is triggered by something other than "a human/engine just translated this".

STM's post editor metabox (`templates/meta-box-translations.php`) renders every existing
translation as a PREFILLED input inside the normal post edit form. Editing the English
source and clicking Update therefore re-posts every untouched translation, and
`PostEditor::save_translations()` upserts each one with `source_hash = md5(NEW source)`.
Stored hash == live hash, always. The primary editing flow silently un-stales everything.

## Why it slipped through

- The PR's own "source edit flips translation to stale" test (200/200 green) changed the
  source only through the `get_post` stub and never re-ran `save_translations` afterwards.
  A test that mutates the source and asserts on the read side proves the comparison works,
  not that the WRITE paths leave the stored hash alone.
- Every other write path (REST, CLI import, auto-translate, dashboard quick-save, slug save)
  is an explicit "this text was just produced for the current source" write, where
  re-stamping is correct. Only the metabox is a bulk form re-post. Grep-checking "does every
  writer compute the hash" says yes and misses the semantics difference.

## How to detect (review checklist)

1. For every writer that stamps the hash/version/etag, ask: can this writer fire WITHOUT
   the translation text having changed? (form re-post of prefilled inputs, bulk save,
   import re-run, sync job.)
2. Reproduce with a throwaway test that runs: save -> mutate source -> run the SAME writer
   again with identical payload -> assert stale. ~40 lines with Brain\Monkey + FakeWpdb.
3. Fix direction: only stamp when the row is new or the submitted text differs from the
   stored text; otherwise keep the existing hash.

## Second finding, same PR: backfill stamps rows the write path never refreshes

`Database::backfill_post_translation_hashes()` hashed every NULL-hash row, including
Elementor's `_elementor_data` rows, but `ElementorIntegration::save_language_data()` was left
unwired ("out of scope"). Result: hash stamped once at upgrade, never refreshed -> after a
source edit + re-translation the row stays stale forever, and new Elementor rows stay NULL
(never flagged). Rule: a one-time backfill and the live write paths must cover the same set
of row kinds; a partially wired kind is worse than an unwired one because it can produce
un-clearable false positives.

## Related

- [[a client-stm-admin-metabox-field-name-mismatch-869em7v2z]] - the metabox's own field
  naming (post_title/post_content vs title/content aliases) is the other STM metabox trap.
- [[simple-translation-manager-cross-fork-pr-via-<github-org>-fork-3520]] - how PRs for this
  repo are pushed/commented (<ci-account> token from the `fork` remote; `gh pr comment`, since
  the PR author cannot request-changes on their own PR).
- Sibling review checks with the same shape ("guard defeated by an untouched caller"):
  review-idempotency-gate-tied-to-record-not-action-success-474.
