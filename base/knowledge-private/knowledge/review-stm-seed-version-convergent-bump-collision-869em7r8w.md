---
title: Merge-conflict resolution — two sibling PRs independently bumping the same STM seed_version to the identical next string silently drops one side's new key
source: task 869em7r8w (a client-platform, PR #1151, Type-page breadcrumb + shared chrome i18n ZH/AR)
type: pattern
date_integrated: 2026-08-20
tags: [wordpress, i18n, simple-translation-manager, deploy-time-seeding, a client-insights, code-review, merge-conflict-resolution, concurrent-prs]
relevance_to_jengo: extends [[review-stm-seed-version-not-bumped-869eezg6d]] (which covers a single PR forgetting to bump at all) to the merge-conflict-resolution moment specifically — this is what happens when TWO PRs both remember to bump, during a fast-moving multi-PR i18n rollout on the same file
---

# Merge-conflict resolution — two sibling PRs independently bumping the same STM seed_version to the identical next string silently drops one side's new key

## Core Claims

1. a client-platform's STM seed files (`bi-chrome-i18n.php`, `bi-home-category-type-i18n.php`, `bi-react-i18n.php`, etc.) each gate their one-time DB seed on a single `$seed_version = 'name-vN'` string compared via `get_option(...) === $seed_version`. The established, correct convention (documented in [[review-stm-seed-version-not-bumped-869eezg6d]]) is: whenever a PR adds a new key to the seed array, bump N by one so an install that already ran the prior version still picks up the new row.
2. When two sibling PRs are in flight on the SAME seed file at the same time (a common shape during a multi-task i18n rollout, e.g. a client-platform's 869em* i18n sweep on 2026-08-19/20), both authors independently read the SAME base-branch value (say `v2`) and both correctly bump to what looks like the obvious next integer — `v3`. Git sees this as a genuine content conflict on that one line (and usually the adjacent comment block too), so it is NOT silently dropped by git's own merge machinery — but the fix is easy to get wrong anyway, because the STRING itself is identical between the two candidate resolutions, and it's tempting to resolve the conflict by picking either side (or worse, "combine the comments but leave the version at v3, since both sides already agree it should be v3").
3. If PR B (the sibling) merges to develop FIRST with its own `v3` bump, its rows seed and `get_option('...seed_version')` is now permanently `v3`. When PR A (this task) later merges its own conflict resolution but keeps the version at `v3` (because "that's what both sides said"), the guard at the top of the function short-circuits immediately — PR A's own new key(s) never seed, with zero error, indistinguishable at review time from every other correctly-seeded key, since `php -l` and any build check only prove the file parses, not that the guard still lets new content through.
4. Confirmed 2026-08-20, task 869em7r8w / PR #1151: `bi-home-category-type-i18n.php` had already been bumped to `'home-category-type-v3'` by two DIFFERENT sources — this PR's own implementer (adding `common.breadcrumb_aria`) and sibling PR #1154/task 869em7xex (adding the /types/ archive chrome, merged to develop first). The merge conflict correctly surfaced on the comment block + version line; resolving it by simply combining the two comment blocks while leaving `$seed_version = 'home-category-type-v3'` unchanged would have silently prevented `common.breadcrumb_aria` from ever seeding on the (now-live) install that already ran PR #1154's v3. Caught by explicitly diffing this PR's pre-merge value against `git show origin/develop:<file> | grep seed_version` before resolving, not by reading the conflict content alone — the conflict's own two sides both said "v3," which reads as agreement, not a red flag.

## Key Concepts

- This is a MERGE-TIME variant of the seed-version-not-bumped defect, not a fresh occurrence of the same bug. The single-PR case ([[review-stm-seed-version-not-bumped-869eezg6d]]) is caught by diffing the PR branch's `$seed_version` against develop's. This variant is only visible by diffing the PR branch's `$seed_version` against develop's CURRENT value (which may have moved since the PR's own last push, if a sibling merged in the interim) — a value the PR's own diff can look 100% consistent with, since both sides independently chose the identical string.
- The git conflict marker itself is a false-negative-shaped signal here: seeing `<<<<<<< HEAD ... v3 ... ======= ... v3 ... >>>>>>>` (same final string both sides) reads as "these two changes agree, just pick one" — but the correct action is neither side, it's N+1 relative to whichever side actually lands second.

## Architecture / Mechanism

Standard STM seed guard shape (same across every seed file in this theme):
```php
$seed_version = 'home-category-type-v3';               // <- both PR A and PR B independently chose 'v3'
if ( get_option(...) === $seed_version ) return;         // <- short-circuits before the insert loop
```
Resolution when this conflict is found mid-merge:
1. `git show origin/<base-branch>:<path> | grep seed_version` — get the value ALREADY LIVE on the target branch (not just what your own PR's diff shows).
2. If it already equals what both conflict sides propose, bump ONE MORE past it (`v3` → `v4`), regardless of which side "originally" chose that number.
3. Combine both sides' explanatory comment lines (they're both true and both useful for the next person), but the version constant itself gets the fresh, higher number.

## Implications for Jengo

- **New merge-conflict-resolution checklist item, specific to any STM seed-file conflict:** when resolving a conflict on a `$seed_version`/equivalent line, never just "pick a side" or "keep it since both sides agree" — always re-derive the correct value from the CURRENT target branch's live value at merge time, via `git show origin/<base>:<path>`, not from either conflict side's stated intent.
- This is exactly the kind of collision that becomes MORE likely, not less, as more i18n/STM-seed-touching PRs land concurrently on the same file within a short window (a full-sweep task like the 869em7r8w/869em80fw/869em7xex/869em82u0/869em83bu cluster, all touching overlapping chrome files within about 24 hours) — a review session picking up any PR in such a cluster should expect this exact shape of conflict and check for it proactively, not just react to it if git flags a textual conflict.
- The general principle generalizes past STM: any "monotonically-bumped guard constant that gates a one-time migration/seed" (schema version numbers, feature-flag rollout generations, cache-busting version strings) is vulnerable to the identical convergent-choice collision whenever two branches read the same prior value concurrently. Same shape as an optimistic-concurrency-control conflict, just manually resolved by a human/agent instead of a DB engine — the fix is the same too: always re-read current state immediately before writing, never trust a value computed against a stale read.

## Connections to Existing Knowledge

- [[review-stm-seed-version-not-bumped-869eezg6d]] — the single-PR-omission variant this doc extends to the merge-conflict-resolution moment.
- Same underlying principle as the STALE-HOOK-SUPPRESSION-REFERENCE and ADJACENT-FIX-REGRESSION review checks (grep/re-derive the surrounding gate's live state, don't trust either diff side's stated intent) — this is a fourth instance of that family, specific to convergent choice under concurrency rather than a stale reference.
- Same task/PR also hit (and correctly navigated, per the prior implementer's own commit) the CROSS-PR ARIA-key-choice conflict against sibling PR #1150 — see the cross-PR conflict comparison the implementer posted directly on PR #1151's GitHub thread, which this review session verified was already resolved correctly (kept #1150's already-shipped React-sibling-reusing keys, dropped this PR's now-redundant duplicates) before the additional v3→v4 conflict (from a THIRD and FOURTH sibling PR landing even later) was found and fixed in this review session.

## Actionable Takeaways

- Whenever resolving a git merge conflict on any `$seed_version`-shaped guard constant in this theme, run `git show origin/<base>:<path> | grep <the guard's option name>` and treat that as ground truth — never resolve by picking/combining the conflict sides' own literal values.
- When a review session picks up any task in a same-day/same-window i18n-sweep cluster touching shared chrome files, proactively expect this collision shape rather than only reacting to whatever git happens to flag as a textual conflict — the textual conflict is a good detector here (unlike the single-PR-omission variant, which produces NO conflict at all), but resolving it correctly still requires the extra step above.
