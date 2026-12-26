---
title: a client-platform bi-chrome-i18n.php seed-version constant can already be claimed by a same-day sibling task
source: task 3060 (a client Insights, "early release" footer notice), 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [a client-platform, i18n, stm, seed-version, concurrency]
relevance_to_jengo: prevents a silent version-string collision when two independent i18n-adding tasks land on the same repo close together
---

# bi-chrome-i18n.php seed-version collision trap

## Core Claims
1. `wordpress/theme/inc/bi-chrome-i18n.php`'s `bi_seed_chrome_translations()` gates re-seeding on a single string constant (`$seed_version = 'chrome-vN'`) compared against a stored WP option — this is the established, repeated pattern across every `*_seed()` function in this theme (mirrors `bi-about-search-i18n.php`, `bi-home-category-type-i18n.php`, etc.).
2. Before this session started, the file was already at `chrome-v6` because a same-day sibling task (3001, "nav.help_label") had already claimed it — with no cross-reference to 3060 anywhere (different ClickUp task, unrelated feature).
3. A session that assumes "the next version is N+1 based on the last changelog comment it remembers" or greps a STALE checkout (rather than the just-fetched `origin/develop` HEAD in the actual worktree) can pick an already-used version string. That would make the new key's seed rows either never insert (if the same string was already marked seeded — the whole seed function no-ops) or silently double-fire on unrelated grounds — either way a class of bug that produces no error and no test failure, only a live missing/duplicate translation.

## Key Concepts
- **Check-then-insert/never-overwrite:** the seed function's row-level idempotency (skip if `(key, lang)` already exists) is separate from the FILE-level idempotency (skip the whole function if `get_option(...) === $seed_version`). The version bump is what makes the row-level logic run again to backfill new keys — collide the version string and the row-level logic for the NEW task's key may never fire on a site that already ran the sibling's seed.

## Key Relations
- Sibling tasks touching the same seed file in the same rough timeframe (concurrent orchestration, multiple sessions dispatched to the same repo) are the specific trigger — not a hypothetical, this repo runs many concurrent task sessions per day (see `worktrees.pool.md`).

## Implications for Jengo
- Before writing `$seed_version = 'chrome-vN'`, grep the actual CURRENT value in the file you are editing (post-`git fetch origin develop`, in the real worktree) — don't trust a remembered/prior-session number, and don't trust the last visible "v5 (...)" comment alone (a newer commit can have already bumped past it without updating every changelog line you happen to read first).

## Connections to Existing Knowledge
- Same general class as `[[worktree-pending-diff-prior-session]]` and the various "trust a live re-check, not a remembered/stale state" patterns already documented for this repo (`a client-insights-*` cluster) — the seed-version constant is just one more piece of mutable shared state that can drift between when you last looked and when you commit.

## Actionable Takeaways
- Any task adding a new bi_stm() key to an existing seeded catalog file in this theme: `grep "\$seed_version = '" <file>` in the freshly-fetched worktree, use the NEXT integer after whatever that grep returns, and add one changelog comment line — do not assume the number based on memory or a task's own PR history alone.
