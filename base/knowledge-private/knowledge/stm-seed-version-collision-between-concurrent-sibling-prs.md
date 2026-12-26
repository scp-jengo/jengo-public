# STM seed-version guard: concurrent sibling PRs independently bump to the identical next value

## Pattern

The existing STM-SEED-VERSION-GUARD-NOT-BUMPED check (see
`review-stm-seed-version-not-bumped-869eezg6d.md`) covers the case of a single PR
forgetting to bump a `$seed_version`/`$version` guard constant when it adds new
seed-array rows. This is the sibling failure mode: **two independent, same-day PRs
each correctly bump the guard, but both pick the identical next value**
(`'react-frontend-v2'` → both bump to `'react-frontend-v3'`), because neither PR's
author can see the other PR's in-flight branch at write time.

Git's own conflict detection catches this cleanly (the `$version = '...'` line is a
single line both sides touch) — that part is not the danger. The danger is in HOW a
reviewer resolves the resulting merge conflict. Two wrong resolutions are tempting:
- Pick whichever side "looks more complete" and discard the other's version bump —
  this makes the discarded PR's new rows never re-seed on any install that already
  ran the winning version, since `get_option(...) === $version` will already be true.
- Keep BOTH PRs' new array rows (correct — they don't conflict textually, just the
  version line does) but leave the version string at the SAME value either side
  proposed — this looks like a clean resolution (no marker collision, build passes,
  a test harness re-run against the merged array even passes) but is wrong for the
  exact same reason: on an install that already ran that version from whichever PR
  merged FIRST, the SECOND PR's rows will never insert, because the guard already
  matches.

## Correct resolution

Bump PAST both proposed values (`v2` → `v3` (already-merged sibling) → `v4` (this
PR)), not to either one. Confirm the array body itself merged with zero real key
overlap (grep both PRs' new key names in the merged file) before doing so — the
version-bump conflict and a genuine duplicate-key conflict need different fixes, and
it's easy to assume "the array conflict-free, so the version can just be re-used."

## Confirmed instance

2026-08-20, task 869em80fw / PR #1150 (a client-platform, screen-reader aria-label
i18n): PR #1150 (this session) and sibling PR #1149 (task 869em83bu, Chat page
translations, merged ~15 minutes earlier) both bumped
`bi-react-i18n.php`'s `bi_register_react_i18n_strings()` `$version` from
`'react-frontend-v2'` to the identical `'react-frontend-v3'` — #1149 for new zh chat
rows, #1150 for new fr/ar/zh About/Contact aria-label rows. Merging develop into
#1150's branch produced a real, narrow conflict on the version line only (the array
bodies merged clean, confirmed via grep — zero key overlap). Resolved by bumping to
`'react-frontend-v4'`, combining both PRs' changelog comments. Re-ran the PR's own
77-check standalone harness against the merged head to confirm both PRs' rows
actually resolve to a real seeded translation post-merge, not just that the file
parses.

## Detection

Whenever resolving a merge conflict on a `$seed_version`/`$version` guard line in
this codebase's `bi-*-i18n.php` family: check whether the OTHER side (the one now on
develop) already used the exact value your own side proposes. If so, your bump
doesn't actually advance anything — pick the next value past both.

## Related

- `review-stm-seed-version-not-bumped-869eezg6d.md` (single-PR forgot-to-bump variant)
- `wordpress-locale-url-cached-transient-choke-point-normalization.md` (same family of
  "the fix requires a live-instance-aware check, not just static array correctness")
