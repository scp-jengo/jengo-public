---
title: A Stray, Unpaired @codeCoverageIgnoreEnd Survived a Sibling PR's Merge to Master (simple-translation-manager)
source: task 869efjuhy (simple-translation-manager), PR #32 round 2 — CHANGES REQUESTED review
type: pattern
date_integrated: 2026-08-08
tags: [ci, coverage-gate, phpunit, code-coverage-annotations, merge-conflict, wordpress-plugin-security, simple-translation-manager]
relevance_to_jengo: applies whenever resolving a merge conflict that touches PHPUnit @codeCoverageIgnoreStart/End annotations (or any other paired start/end marker) in a file a sibling PR also modified — a paired marker split across an abandoned draft can leave one half stranded in the merged trunk with no visible error.
---

# A Stray, Unpaired @codeCoverageIgnoreEnd Survived a Sibling PR's Merge to Master

## Core Claims

1. Sibling PR #29 (task 869efjuhj, `date()`→`gmdate()` in `class-dashboard.php`) went through
   three iterations per its own commit message: (a) a simple one-line swap, (b) extract a
   testable helper + wrap the untestable `exit`-terminated handler bodies in
   `@codeCoverageIgnoreStart`/`@codeCoverageIgnoreEnd`, (c) simplify away from the extraction —
   reuse a sibling test file's `nocache_headers()`-throw-to-interrupt technique instead, which
   covers the touched `gmdate()` line without needing an ignore block at all.
2. The final, merged diff for PR #29 kept a leftover `// @codeCoverageIgnoreEnd` on its own line
   right after `export_missing_csv()`'s closing `}` — a fragment of iteration (b) that iteration
   (c) never cleaned up. No matching `@codeCoverageIgnoreStart` exists anywhere in the file. This
   is invisible in normal review: PHPUnit does not error on an unpaired End marker, it is simply
   a no-op (nothing was "open" to close), so CI stayed green and nobody noticed.
3. This task's own PR (#32, in review concurrently) was also editing these exact two functions —
   replacing `fopen`/`fputcsv`/`fclose` with a string-builder + `echo`, for an unrelated
   `WordPress.WP.AlternativeFunctions.file_system_operations_fclose` fix. The reviewer's CHANGES
   REQUESTED explicitly asked for a genuine, paired `@codeCoverageIgnoreStart`/`@codeCoverageIgnoreEnd`
   around this PR's own 4 newly-uncovered `echo(...); exit;` lines — describing it as "the same
   technique sibling PR #29 already applied," even though PR #29's *actual* merged code no longer
   uses that technique at all (see claim 1c). The reviewer's mental model of what PR #29 did was
   one iteration behind what actually landed.
4. Blindly carrying the stray End marker forward during the master-merge (instead of noticing it
   was orphaned) would have left it sitting between this PR's own new, correctly-paired
   Start/End blocks with no relationship to either — confusing to the next reader, and a latent
   risk: if a future PR's own Start marker landed physically *before* this dangling End (rather
   than after, as in this case), the dangling End would silently close that Start too early,
   shrinking the intended ignore region without any tool flagging it.

## Implications for Jengo

- **When resolving a merge conflict in a file where either side touched `@codeCoverageIgnoreStart`/
  `End` (or any paired annotation — `phpcs:disable`/`enable`, `#region`/`endregion`, etc.), grep the
  whole file for the marker pair count, not just diff the conflicted hunk.** An odd count (an End
  with no matching Start, or vice versa) is real, actionable signal — track it down via `git log -p`
  / `git blame` on the surrounding lines to find which iteration of which PR left it behind, and
  either restore the missing half or delete the orphan. Don't assume a marker present in the base
  branch is automatically correct just because CI on that branch was green.
- **A reviewer's review comment describing "the technique PR #X already used" is a claim about a
  specific commit, not a permanent property of that PR.** If PR #X went through multiple pushes/
  iterations before merging, re-check what its *final*, merged diff actually contains
  (`git show <merge-commit> -- <path>`) rather than trusting the comment's paraphrase — the
  reviewer may be describing an earlier iteration they remember reviewing, not what's on trunk now.
  In this case the literal instruction ("wrap in Start/End") was still the right fix for this PR's
  own gap even though the cited precedent no longer matches; but had the two techniques been
  incompatible, blindly copying the paraphrase instead of reading the actual precedent commit would
  have produced a worse merge.
- **Coverage-ignore annotations are a good, standard fix for `exit`-terminated handler tails when
  diff-coverage only needs the touched lines *before* the tail to be exercised** — pairs well with
  keeping the line immediately before the ignored block (here, the `gmdate()`-built filename
  argument passed into `stream_csv_headers()`) covered by an existing throw-to-interrupt test, so
  only the genuinely unreachable-under-PHPUnit lines (`echo`, `exit`) get excluded, not the whole
  function.

## Connections to Existing Knowledge

- [[stm-concurrent-sibling-fix-of-same-coverage-gap-collides-post-merge]] — same repo/session
  family, same root cause shape (two sibling PRs independently working the same lines of
  `class-dashboard.php`'s CSV export handlers under diff-coverage gate pressure) but a different
  failure mode: that doc is a fatal PHP class-redeclaration/undefined-function break after merge;
  this doc is a silent, non-fatal orphaned annotation that never breaks CI but degrades code
  clarity and creates latent risk for the *next* merge.
- [[review-phpcs-ignore-line-adjacency-and-diff-coverage-trap]] — same general theme (an ignore-
  style annotation's exact placement relative to a code line determines whether the diff-coverage
  gate or the linter actually respects it) applied to `phpcs:ignore` comment adjacency instead of
  `@codeCoverageIgnoreStart`/`End` pairing.
- [[ci-coverage-gate-verification]] — general principle "verify the gate, not the description"
  extends here to "verify the precedent commit, not the reviewer's paraphrase of it."

## Actionable Takeaways

- Before trusting a review comment's description of a sibling PR's technique, run
  `git show <sibling-merge-commit> -- <path>` and read the actual final diff.
- After resolving any merge conflict touching coverage/lint suppression annotations, grep the
  whole file for the marker and confirm Start/End counts match before committing.
- `// @codeCoverageIgnoreStart` / `// @codeCoverageIgnoreEnd` immediately around (only) the
  unreachable `echo`/`exit` tail — not the whole handler — keeps the diff-coverage gate honest
  about what's actually being excluded, and keeps any line before the tail (e.g. a
  `gmdate()`/`date()` call used to build output) still counted and covered by a real test.
