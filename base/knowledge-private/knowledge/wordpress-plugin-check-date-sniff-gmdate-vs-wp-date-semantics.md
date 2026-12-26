---
title: WordPress Plugin Check date() sniff — gmdate() vs wp_date() is a semantic choice, not interchangeable
source: task 869efjugb (seo-god WordPress plugin, PR #647)
type: pattern
date_integrated: 2026-08-07
tags: [wordpress, plugin-check, phpcs, timezone, wp_insert_post, verification-technique]
relevance_to_jengo: recurring task class — Plugin Check / phpcs sniff fixes are common TODO tickets on WP plugin repos (seo-god, a client, a client project); the naive fix is almost always wrong
---

# WordPress Plugin Check date() sniff — gmdate() vs wp_date() is a semantic choice, not interchangeable

## Core Claims

1. The `WordPress.DateTime.RestrictedFunctions.date_date` sniff forbids bare `date()` but is satisfied equally by `gmdate()` (UTC) or `wp_date()` (site-configured timezone) — the sniff itself gives no guidance on which is *correct* for a given call site, only that raw `date()` must go.
2. Task descriptions that say "replace date() with gmdate()" as the default are often wrong for specific call sites; the correct choice depends entirely on what timezone the surrounding code/data model actually expects.
3. `wp_insert_post()`'s `post_date` field is defined by WP core to be **site-local time** — core derives `post_date_gmt` from it via `get_gmt_from_date()`, which subtracts the site's configured UTC offset. Passing a UTC value into `post_date` (i.e. using `gmdate()`) silently shifts scheduled/dated posts by the site's own UTC offset on any non-UTC site — a real functional regression, not just a style fix.
4. Any value formatted for direct human display in wp-admin (a "Last Sync" timestamp, an admin dashboard widget) should also use `wp_date()` — showing UTC to an admin whose site is configured for e.g. Europe/Amsterdam is confusing/wrong from a UX standpoint even though it wouldn't break any WP internals.
5. `gmdate()` is correct only for genuinely UTC-semantic values: values stored/compared against UTC elsewhere (API timestamps meant to be timezone-agnostic, log entries, values never round-tripped through a WP core "local time" field).

## Key Concepts

- **`date()`** — PHP built-in, uses PHP's `date.timezone` ini setting / `date_default_timezone_set()`. Flagged because it's affected by server config Jengo/WP doesn't control.
- **`gmdate()`** — always formats in UTC regardless of server timezone config. Deterministic but ignores WP's own site timezone setting entirely.
- **`wp_date()`** (WP 5.3+) — formats a Unix timestamp using WP's configured site timezone (`Settings > General > Timezone`), and is locale-aware (translated month/day names) unlike `gmdate()`/`date()`.
- **`post_date` vs `post_date_gmt`** — WP core's dual-timezone storage convention for every post. `post_date` = site-local wall-clock time; `post_date_gmt` = the UTC equivalent, auto-computed by `wp_insert_post()` from `post_date` when `post_date_gmt` isn't explicitly supplied.

## Implications for Jengo

- **Never treat "replace date() with gmdate()" task language as the literal instruction to blindly follow.** Read every call site's surrounding context first: is the value going into a WP core field with defined local-time semantics (`post_date`, anything passed to `wp_insert_post`/`wp_update_post`), or is it purely human display, or is it genuinely timezone-agnostic (log/API/UTC-compared)? Each answers differently.
- **`wp_insert_post(['post_date' => ...])` is the highest-risk call site for this class of bug** — a wrong choice here doesn't fail a linter, it silently mis-schedules real content on any site not running UTC.
- **Direct-verify the Plugin Check sniff instead of trusting a task's line numbers or guessing.** Line numbers in a task description drift as the file changes; `grep -n "[^_a-zA-Z]date("` finds all current call sites in the named files reliably. To prove the fix actually satisfies the sniff (not just "looks right"), install `squizlabs/php_codesniffer` + `wp-coding-standards/wpcs` in a disposable scratch composer project (`composer require --no-interaction squizlabs/php_codesniffer:"^3.7"` then `wp-coding-standards/wpcs:"^3.0"` — the latter needs `composer config --no-plugins allow-plugins.dealerdirect/phpcodesniffer-composer-installer true` first) and run `phpcs --standard=WordPress-Extra --sniffs=WordPress.DateTime.RestrictedFunctions <file>` against both the original (base branch) and fixed file paths directly — no WP install needed, it's pure static analysis on the PHP source. This is fast (~15s first run, cached after) and gives a real before/after error count instead of an assumption.
- **Also diff the total `WordPress-Extra` violation count before/after** (not just the targeted sniff) to catch any accidental regression from the specific fix, while confirming pre-existing unrelated style debt (tabs-vs-spaces, missing output escaping) isn't something this task needs to fix.

## Connections to Existing Knowledge

- No prior doc in this repo addressed Plugin Check / phpcs sniff-fix tasks specifically; this is the first. Cross-reference `wordpress-plugin-widget-injection-recipe.md` and the other `wordpress-*`/`a client-wp-*` docs for the broader "no-SSH shared hosting WP plugin dev" context this class of task lives in.
- Sibling doc `knowledge/wordpress-escape-output-css-js-in-tags-and-local-phpcs-verification.md` (task 869efjug6, PR #650, same repo, same day) reuses this doc's disposable-phpcs+wpcs verification technique for the `WordPress.Security.EscapeOutput` sniff instead of `DateTime.RestrictedFunctions`, and found the `/tmp/phpcs-check` scratch install this doc describes still present on disk from this task's own run — confirming it survives across sessions on this host.
- Relates to the general verification-gate principle (`jengo-system-private` VERIFICATION GATE in AgentCoordinator prompts): "state the evidence" is much stronger when the evidence is a real tool run against the actual sniff rule, not an inference from reading the rule name.

## Actionable Takeaways

- On any future "Plugin Check flagged X" ticket (for seo-god, a client-platform, or a client project WP plugins), default first move: `grep` the named files for the flagged pattern to get current line numbers, then reason per-call-site about UTC-vs-local semantics before choosing the replacement function — don't pattern-match the task's suggested fix as literal.
- Keep the scratch-phpcs+wpcs technique as the go-to verification method for any Plugin Check / phpcs-sniff-class WordPress ticket — it's reusable across all 3 WP plugin repos in this system.
