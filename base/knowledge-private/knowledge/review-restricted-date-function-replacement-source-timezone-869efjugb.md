---
title: Restricted-date-function replacement must trace the input value's source timezone
source: task 869efjugb, seo-god PR #647 (2026-08-07)
type: discovery
date_integrated: 2026-08-07
tags: [wordpress, php, timezone, code-review, plugin-check, wpcs]
relevance_to_jengo: adds a 26th named check to the ClickUp REVIEW-task prompt (AgentCoordinator.cs BuildReviewTaskPrompt) — same pattern class as the other 25 confirmed review-blind-spot checks already baked into that prompt
---

# Restricted-date-function replacement must trace the input value's source timezone

## Core Claims

1. WordPress's Plugin Check / WPCS sniff `WordPress.DateTime.RestrictedFunctions.date_date`
   flags every call to `date()`/`mktime()`/`strftime()` purely by function name — it never
   inspects what the underlying value actually represents.
2. `gmdate()` and `wp_date()` are **not interchangeable defaults** for satisfying that sniff.
   `gmdate()` formats a Unix timestamp as UTC; `wp_date()` formats it in the site's configured
   timezone (`wp_timezone()`). Choosing the wrong one on an already-correct value introduces a
   genuine regression that the sniff (and `php -l`) cannot detect, because both are equally
   "safe" from the sniff's point of view.
3. WordPress core forces PHP's default timezone to UTC unconditionally
   (`date_default_timezone_set('UTC')` in `wp-settings.php`), regardless of the site's own
   configured timezone (Settings → General → Timezone). This is the mechanism that makes the
   old, flagged `date()` call *sometimes a coincidental no-op*.
4. `current_time($type)` with no `$gmt` argument (or `$gmt = false`) returns **site-local**
   time already formatted as a string. A value produced this way and later routed through
   `strtotime()` (parsed under the forced-UTC default) + `wp_date()` (re-rendered in the site's
   real local timezone) gets the site's UTC offset applied an extra time — a value that used to
   round-trip unchanged now silently drifts by the site's offset.
5. Conversely, when the input is a genuine UTC/offset-bearing timestamp being written into a
   WordPress `post_date`-style field, `wp_date()` **is** the correct choice — WordPress derives
   `post_date_gmt` from `post_date` via `get_gmt_from_date()`, which assumes `post_date` is
   already site-local.

## Key Concepts

- **Forced-UTC PHP default timezone**: WP's own defensive measure against inconsistent
  server `php.ini` timezone configs. It means `strtotime()`/`date()` (no explicit timezone
  argument) always operate against UTC in a WP request context, never the site's own
  configured timezone.
- **`post_date` vs `post_date_gmt`**: WordPress's own local/UTC pairing convention.
  `post_date` is site-local; `post_date_gmt` is auto-derived UTC via `get_gmt_from_date()`,
  which itself assumes the input is local. Feeding it a UTC value directly (without
  `wp_date()`-style local conversion) shifts the true publish instant by the site's own
  offset.
- **Coincidental no-op round-trip**: `date('Y-m-d H:i:s', strtotime($str))` when both
  `strtotime()` and `date()` share the same PHP default timezone (UTC, forced by WP)
  degenerates to "parse the string under timezone X, then reformat under the same timezone
  X" — i.e. it returns the same string it was given, *regardless of what timezone that
  string actually represents*. This is why the pre-fix code could pass a manual smoke test
  even though it was flagged by the linter as fragile.

## Architecture / Mechanism

For any call site flagged by this sniff, the correct replacement depends entirely on tracing
the value backward to its write site:

- If the value was already produced as site-local time in the exact needed format (e.g. via
  `current_time('mysql')`), the correct fix is usually to **skip date-function formatting
  entirely** and use the value as-is — neither `gmdate()` nor `wp_date()` is needed, and this
  also fully satisfies the sniff since no restricted function is called at all.
- If the value is a genuine UTC/offset-bearing timestamp being written into WordPress core's
  own local-time fields (`post_date`, etc.), `wp_date()` is correct.
- If the value should be preserved as raw UTC for machine consumption (an API response field,
  a log timestamp), `gmdate()` is correct.

The task's own text anticipated this ("Review: Confirm whether UTC or site timezone is the
correct interpretation before choosing gmdate() vs wp_date()") — the failure mode is applying
the same reasoning/answer to multiple call sites in one PR without re-deriving it per site
from that site's actual data source.

## Implications for Jengo

Green `phpcs`/`WordPress-Extra` sniff output and clean `php -l` are **necessary but not
sufficient** verification for a `date()` → `gmdate()`/`wp_date()` migration. A reviewer (or
implementer) must additionally trace each flagged value to its write site and simulate the
actual runtime conversion — a two-line `php -r` script comparing the old and new behavior on
a representative non-UTC-offset input is cheap and definitive.

## Connections to Existing Knowledge

Same pattern class as the 25 other confirmed review-blind-spot checks already embedded in
`jengo-agi/Services/AgentCoordinator.cs`'s `BuildReviewTaskPrompt` (e.g.
`STALE-HOOK-SUPPRESSION-REFERENCE`, `ALT-AUTH-PATH-SKIPS-EXISTING-MFA-GATE`) — a PR that is
internally consistent, lints clean, and matches its own stated reasoning can still ship a
regression because the reasoning was applied uniformly across call sites that actually have
different underlying data semantics.

## Actionable Takeaways

- Added as the 26th named check ("RESTRICTED-DATE-FUNCTION REPLACEMENT SOURCE-VALUE-TIMEZONE
  CHECK") in `AgentCoordinator.cs`'s `BuildReviewTaskPrompt`, so future review sessions on
  WordPress Plugin Check date-function tasks trace the input's source before trusting a
  uniform `gmdate()`/`wp_date()` choice across multiple call sites.
- When reviewing any WordPress timezone-related fix, always ask "where did this value come
  from, and was it already local or already UTC before this line?" — never accept "the linter
  passes" as proof of runtime correctness for timezone-sensitive code.

## Follow-up (2026-08-08) — cross-stack producer-side check, before merging PR #647

Re-review of the fixed commit independently traced `$params['scheduled_publish_at']` (the
value the two `wp_date()` call sites in `class-seo-god-api.php` consume) back to its .NET
producer in `backend/SEOGod.Services/WordPress/`, since the task's own text asks to confirm
UTC-vs-local before trusting either function. Finding, not blocking for this PR (the PHP-side
fix is correct regardless — WordPress always needs `post_date` in site-local wall time; this is
about whether the *input instant* is trustworthy):

- `WordPressService.cs` builds the field correctly: `post.ScheduledPublishAt.Value.ToUniversalTime().ToString("o")`
  — an explicit UTC conversion before serializing, so `strtotime()` on the PHP side parses a
  genuine UTC instant (the `"o"` round-trip format carries a real offset/`Z`).
- `WordPressSyncService.cs` (2 call sites) instead does
  `post.ScheduledPublishAt?.ToString("yyyy-MM-ddTHH:mm:ssZ")`. In .NET custom date-format
  strings, `Z` is **not a recognized format specifier** — it is emitted as a literal character.
  This performs no timezone conversion at all; it just appends `"Z"` to whatever wall-clock
  value the `DateTime` holds, regardless of its actual `Kind`. PHP's `strtotime()` will then
  trust that literal `Z` and parse the string as UTC unconditionally — so if the `DateTime`
  underlying `post.ScheduledPublishAt` at that call site is not actually a UTC instant (e.g. it
  was deserialized from a request body with `DateTimeKind.Unspecified`, never normalized), the
  scheduled post will publish at the wrong wall-clock time, silently, with every PHP-side
  sniff, `php -l`, and this task's own fix green.
- Did not chase this further inside the .NET domain (out of scope for this PHP-only task —
  `post.ScheduledPublishAt`'s `Kind` at the point `BlogController.cs` sets it from
  `request.PublishDate`/`request.ScheduledPublishDate` was not traced) — flagging only that the
  two .NET producer call sites for the *same* WordPress field use genuinely different
  timezone-safety mechanisms, which is itself worth a dedicated look if a future task touches
  scheduled-publish timing on the SEO God ↔ WordPress sync path.

**Generalized addition to the check:** when the task's own review question is "which side of a
cross-language integration boundary defines the timezone contract," don't stop at "does the
consuming side's sniff/lint pass" — grep the *producer* side too. A custom .NET date-format
string with an uppercase `Z` outside quotes reads as an explicit UTC marker but is silently a
literal character; only `"o"`/`"u"`/`DateTimeOffset` formatting (or `"\Z"` escaped) is a real
UTC guarantee.
