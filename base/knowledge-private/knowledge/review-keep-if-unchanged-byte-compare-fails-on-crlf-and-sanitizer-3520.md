# "Keep the hash if the text is unchanged" must not compare raw bytes (STM 3520, PR #43)

## The pattern
A form that re-posts every prefilled value on each save (WordPress metabox inside the post edit form)
cannot tell "untouched" from "edited" by looking at the request alone. Round 1 of STM task 3520 fixed
the obvious hole (re-stamping `source_hash` on every re-post) with "keep the stored hash when the
posted text equals the stored text". That comparison was byte-for-byte, and the two sides are never
byte-identical for rows written by another path:

- Browsers submit `<textarea>` newlines as CRLF; REST/CLI/AI-written rows hold bare LF.
- The save loop sanitizes the POSTED value (`wp_kses_post` turns a bare `&` into `&amp;`,
  `sanitize_text_field` strips tags/newlines) but the STORED value was written raw.

Result: for the first Update after an API/AI translation, if the source was edited in that same Update,
the hash was re-stamped and the stale flag cleared. Only the first Update: after that the stored text is
in browser/sanitizer form and re-posts are a fixed point, which is why suite-level checks never see it.

## How to review it
Any "unchanged -> keep old state" guard on a form re-post: (1) ask which OTHER code paths write the same
column and in what byte form; (2) run the guard with LF-stored vs CRLF-posted multi-line text and with
a bare `&`; (3) sanitize the stored side with the same function as the posted side, and normalize line
endings, before comparing. PHPUnit stubs for `wp_kses_post` are usually identity, so add an alias stub
that mimics the normalization or the test proves nothing.

## Outcome
Reproduced with a throwaway test against the round-2 code, fixed in-review (PR #43 commit 5a253da, 208/208).
Related: [[review-hash-restamp-on-prefilled-form-resave-clears-stale-flag-3520]] (round 1 finding).

## Side finding: merge permission
`<github-org>` has pull-only access to `owner/simple-translation-manager` (`gh pr merge` ->
`MergePullRequest` denied; API `permissions.push=false`). Reviews of STM PRs can approve but not merge;
route to `feedback` with an explicit "maintainer merges" ask. Do not use the owner SSH alias key to push
master to get around it.
