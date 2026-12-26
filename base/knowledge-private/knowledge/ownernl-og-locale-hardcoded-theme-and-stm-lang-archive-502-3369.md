# example.com: og:locale is theme-hardcoded (nl_NL) + any archive with ?lang= returns 502 (tasks 3369 / 3377)

**Date:** 2026-09-12 | **Task:** JengoWork 3369 (refined), side finding filed as 3377

## Finding 1: the theme is the only live Open Graph source, and it hardcodes og:locale

- `owner-wp-theme/header.php` line 46 (on `rebuild/2026`, `main`; line 79 on `develop`) prints
  `<meta property="og:locale" content="nl_NL">` unconditionally, directly in the template (before `wp_head`).
- The SEO God plugin's `SEO_God_Meta_Tags::get_og_locale()` (locale-aware, `seo_god_og_locale` filter, STM
  provider) never reaches this site: the live head shows exactly one OG block, the theme's. Either SEO God's
  opengraph output is off or it defers to a dedicated SEO plugin (task 727 logic). Don't design a fix around
  the plugin machinery for this site - fix the theme.
- The SEO God `<html lang>` fix from task 2982 IS live: `/populatie-of-ondersoort/` renders `lang="nl-NL"`
  + `hreflang="nl"` self-reference (task 3047 also live). So og:locale on Dutch-native posts is right by accident.
- STM-translated views (`/biography-the owner-de-jong/?lang=nl`, Dutch title) still render `<html lang="en-US">`:
  2982 only covers a post's native language via `_seo_god_content_language`, not STM's per-request language.
  Folded into 3369's scope (same helper, same contradiction).
- **Trap:** the theme's legacy `mdj_get_current_language()` (functions.php ~L405, JSON translation era) reads
  `?lang`/session/cookie and **defaults to `nl`**. Using it for any locale derivation reproduces the bug.
  `inc/stm-plugin-compat.php`'s comment claiming it "already calls stm_get_current_language()" is stale - it
  doesn't. Use `stm_get_current_language()` (STM default is `en`, `nl` active) or `get_language_attributes()`.
- Live branch re-verified: single merged `<meta name='robots' ...>` (task 3069's `wp_robots` filter) is
  `rebuild/2026`-only -> still the branch of record, consistent with
  [[owner-wp-theme-rebuild2026-branch-of-record-3175]].

## Finding 2: every multi-post archive with a `?lang=` parameter returns HTTP 502 live

Verified 2026-09-12, 3/3 probes each, User-Agent set:

| URL | HTTP |
|---|---|
| `/?lang=nl`, `/?lang=en` | 502 |
| `/?s=ai&lang=en` | 502 (`/?s=ai` alone: 200) |
| `/category/uncategorized/?lang=nl` | 502 |
| `/populatie-of-ondersoort/?lang=en` | 200 |
| `/biography-the owner-de-jong/?lang=nl` | 200 |

Pattern = loop of N posts + lang param. Matches STM's own documented bug: `Frontend::get_current_language()`
rewrites the `stm_lang` cookie per call, archive loops call it per post, the reverse proxy rejects the pile of
`Set-Cookie` headers with 502. Fixed in git master on 2026-07-31 (`9b2082e`, PR #20, `$cookie_written` guard)
but the live plugin file predates it (live = Feb 2026 initial commit + surgical FTP patches, see
[[stm-hreflang-unconditional-alternate-emission-fake-signal-958]]). Users mostly don't hit it because the
homepage switcher links `/nl/`, which 301s to `/` (no Dutch homepage). Filed as task 3377.

## How to apply

- For any example.com meta-tag question, grep the THEME first (`git grep -n 'og:' origin/rebuild/2026`);
  plugin-side logic that looks correct may simply be unreachable on this site.
- Before a lang-related fix on this site, probe the archive+`?lang=` combination separately from singular pages:
  a 502 there is the stale STM cookie bug, not your change.
- Never derive a locale from `mdj_get_current_language()`.
