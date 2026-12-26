# a client-platform react-i18n keys are seeded NL/DE-only in code; AR/ZH lags separately

**Task:** 869em82u0 (a client Insights, refinement session, 2026-08-19)
**Repo:** a client-platform

## What happened

Backlog ticket reported two untranslated spots on the Search page, confirmed in Arabic: the
Completeness-dropdown's 6 grade descriptions, and the 5 "Search by era" links.

A background Explore agent investigated both and reported the grade-dropdown claim as **already
fixed** — correctly citing `git log` evidence that `SearchPanel.tsx:58-63` wraps each grade in
`stm('rf.search.grade.a'..'f', <english>)`, with keys registered in `bi_react_i18n_strings()`
(`theme/inc/bi-react-i18n.php:117-122`) and shipped via PR #1060 (commit `46aaca9e`,
2026-08-15), unchanged since.

That conclusion was code-wiring-correct but locale-coverage-incomplete. Reading
`bi_react_i18n_translation_seed()` directly (same file, ~line 562-567) showed only `nl`/`de`
entries seeded for these 6 keys — no `ar`, no `zh`. The wiring exists; the AR/ZH data doesn't.
Meanwhile adjacent `bi_stm()` keys on the *same page* (`search.panel.completeness_label`,
`search.panel.all_grades`, `page-search.php:178-179`) already render correctly in Arabic,
proving the AR translation pipeline works in general — it's specifically these 6 newer
React-only keys that never got AR/ZH rows.

## Root cause / structural pattern

This repo has (at least) two parallel i18n data paths:
1. **General `bi_stm()` keys** — broad legacy/ongoing coverage, apparently backfilled for AR/ZH
   through some out-of-band process not visible in this file.
2. **React-specific keys added via `bi_react_i18n_*` seed functions** (e.g.
   `bi_react_i18n_translation_seed()`, and its siblings `bi_chrome_translation_seed()`,
   `bi_about_search_translation_seed()`) — these seed functions are written to cover only
   `nl`/`de` at code-author time, per this repo's established convention (see also PR #1077,
   "386 keys nl/de-translated").

Any *new* React-i18n key added this way inherits an AR/ZH gap by construction, even when the
code itself is fully i18n-ready. A ticket reporting "translated in NL/DE but not in AR/ZH" for a
recently-added React string is very likely this exact seed-coverage gap, not a wiring bug.

## Why it matters to Jengo

`git log` / commit-presence evidence proves a PR shipped and code changed — it does NOT prove a
given locale renders correctly. For i18n bugs specifically, always read the seed function's
actual language keys (`nl`/`de`/`ar`/`zh` — whichever are present), not just whether the
`stm()`/`bi_stm()` call site exists. A "this looks fixed, git log shows the PR shipped and file
is unchanged since" verdict is necessary but not sufficient for a specific-locale i18n claim.

## Implications for Jengo

Before closing out (or reporting "already fixed") any a client-platform i18n ticket that names a
specific locale, grep the relevant seed function for that locale's key directly — don't stop at
confirming the `stm()`/`bi_stm()` wiring exists via git history. When a gap is confirmed, check
whether an adjacent/older key on the same page already has that locale seeded (as here) — if so,
the fix is "add missing rows to the existing idempotent seed function," not a new translation
pipeline.

**Connections:** [[a client-react-i18n-translation-seed-869eja6rp]], [[a client-aria-label-i18n-scoped-out-deliberately-869em80fw]], [[a client-concurrent-sibling-aria-i18n-tasks-diverge-on-key-names-869em80fw]]

## Update 2026-08-20 (task 869em80fw implementation)

Confirmed recurrence: `rf.about_page.history_aria`/`century_aria` and `rf.contact_page.hero_aria`/
`breadcrumb_aria` (all four registered by the original PR #1060 `bi-react-i18n.php` catalog) were
nl/de-only, exactly this pattern — added via `bi_react_i18n_translation_seed()` at PR-#1060-authoring
time, never topped up for ar/zh even though the page's *other* rf.* keys (via the round-4
`bi-react-i18n-seed.php` companion file) did get full 5-language coverage. Since task 869em80fw
needed these 4 keys to actually resolve in AR/ZH once wired from PHP (`page-about.php`/
`page-contact.php`, previously raw hardcoded strings with no `bi_stm()` call at all), fixed by
adding fr/ar/zh to the same 4 array entries and bumping `bi_react_i18n_seed_version` from
`react-frontend-v2` to `-v3` (same file, same seed function — not a new companion file this time,
since the gap was in `bi-react-i18n.php` itself, not a `bi-react-i18n-seed.php`-style follow-up).
Verified via a standalone harness (see `test_869em80fw_aria_label_i18n_harness.php` in the repo)
that replays the real check-then-insert/never-overwrite hook-priority order rather than assuming it.
