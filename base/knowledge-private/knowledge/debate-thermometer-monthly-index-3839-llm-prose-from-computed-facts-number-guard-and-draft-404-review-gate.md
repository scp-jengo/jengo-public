---
title: Debate Thermometer monthly index (3839): LLM prose from computed facts needs a number guard AND a read of the real output; draft editions are 404 until an admin approves
source: task 3839 (JengoWork board 73), PR <github-org>/debate-thermometer#20, 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [debate-thermometer, llm, guardrails, human-review, print, playwright, board-73]
relevance_to_jengo: any feature where a model writes citeable prose about numbers (reports, PR artefacts, summaries) and a standing rule says a human reviews before anything goes out
---

## What was built
`monthly_index.py` + `monthly_views.py`: one edition per UTC calendar month, `data/index/<YYYY-MM>.json` = deterministic facts + Claude interpretation (NL, then translation to EN) + review status + CONCEPT mail. Pages `/index/<m>`, `/index/<m>/print` (A4), `/data.json`, admin-only `/mail`. Not deployed (owner redeploys, then `python monthly_index.py build 2026-09`).

## Pattern 1: compute the numbers, let the model only write around them
- All figures come from `aggregate()`; the prompt gets the facts JSON; the answer is rejected unless every number in it occurs in the facts (`unknown_numbers`: regex `\d+([.,]\d+)?`, comma and point both normalised, `video_id`/`slug` skipped). Rejection feeds the offending numbers back (3 attempts), then a fixed-text template fallback marked `source: template` so it is visible to the admin.
- Precompute every derived figure the prose might want (shares, "x of y", gaps): a model that cannot find "44%" in the facts will compute it and get rejected.
- Test-fixture trap: digits in fixture titles/ids (`Titel aaaaaaa0012`) silently widen the allowed set, so "invented 12" passed. Use digit-free fixture titles in guard tests. Same effect in production (a title with "#324" lets 324 through), acceptable.

## Pattern 2: the guard is not enough, read the real output
The first real run passed the guard and was still wrong in ways it cannot see: temperatures without a unit, Dutch prose with decimal points (52.6), ISO dates ("2026-09-24"), "0 metingen" for something absent, an invented quoted heading, and a cross-video generalisation ("hostile voices come from conspiracy camps") that no number supported. Fixes: prompt rules (unit "graden", decimal comma, spelled-out dates, never a count of zero, no invented quotes, no general conclusions about which camp wins/is hostile), `localize_decimals` post-processing (only for numbers that are numeric facts, so a "3.0" inside a title survives), `human_date`. Three real builds (about 3 min each with two `claude -p` calls) were needed; run them detached and poll (`until grep -q ... log; do sleep 3; done` works in the Bash tool, a bare `sleep 60` is blocked).
For politically sensitive data (camps/tribes) restrict the prose to what the facts carry; the model's own analysis already has known bias (see the ensemble/neutrality doc), do not let a summary layer amplify it.

## Pattern 3: "human review before sending" as an access rule, not a note
Draft = 404 for everyone but admins on every surface (page, print, data.json, listing, sitemap, llms.txt); approve = admin session + custom header `X-Requested-With: fetch` (forces a CORS preflight); an approved edition cannot be rebuilt without `--force`; the concept mail is stored with `sent: false`, no recipients, and a test greps the module sources for `smtplib|sendmail|requests.post|...` so a send path cannot appear unnoticed. Nothing was placed in a real mailbox.

## Pattern 4: verification traps found on the way
- Playwright `inner_text()` returns CSS `text-transform: uppercase` text: compare case-insensitively (a "series title not visible" failure was only the kicker being uppercased).
- Chromium's default Accept-Language is en-US: an NL flow needs `new_context(locale="nl-NL")` or every NL string check fails.
- A real A4 PDF (`page.pdf` + PyMuPDF text length per page) caught an orphaned table header at the page bottom and a split method list; fixes: one `.page` block per section group, `.keep {break-inside: avoid}` on the method block.
- Start each browser run from a reset state (the script resets `review` to draft): the previous run left the edition approved and the next run timed out on a button that was not there.
- Aggregation on a public-data whitelist: sentinel strings in the login-only fields (advice, draagvlak, effect, doelgroep, per-video ratio) asserted absent from facts, pages, print, JSON, llms.txt.

## Board-73 context
First edition is an interim September edition: all 34 measurements were made 2026-09-20/21, no history, so risers/fallers and month-on-month say "no comparison yet" (proved only on synthetic history in tests). Selection includes English videos, so the page and mail say "selection, not the Dutch debate". Overlaps additively with open PRs #15-#19 (README, app.py, i18n, AGENT_PROGRESS.md). Related: [[debate-thermometer-ensemble-3840-real-runs-found-dissent-bug-and-first-neutrality-alert-left-8-of-8]], [[debate-thermometer-print-report-3837-owner-pr-delivered-page-route-gaps-found-only-by-rendering-a-real-pdf]], [[jengo-outbound-email-send-gate]].

## Review (2026-09-24, reviewer session; PR #20 merged as 9340f7d, task -> testing)
- A "no horizontal overflow at 390px" claim is a per-locale claim: the same page measured 0px in NL but +33px in EN (the gap table header "CONVERSATION" is wider than "GESPREK" and `th.num` is `nowrap`). Measure `documentElement.scrollWidth - clientWidth` in EVERY locale and list the offenders with `getBoundingClientRect().right > clientWidth`. Fixed with `.card { overflow-x: auto }` + a regression test on the CSS rule.
- Independent recomputation beats reading the module under test: a 40-line script over the raw canonical report JSONs reproduced n, average, bands, both-measured gap, engagement totals and the top topics exactly (34 / 52.6 / 9-10-15 / 25 of 33 / 15,011,417 views; complottheorie 71.8 at n=6). Synthetic history in the REAL layout (`history/<vid>/<stamp>.<lang>.json`, earlier timestamp, changed debat score) then checked movers, unchanged count and the month-on-month delta.
- Design caveat to disclose: month-on-month and topic deltas compare the aggregate of DIFFERENT video sets (n differs), so "topic X got 12 degrees hotter" is a selection effect unless computed like-for-like; only the video risers/fallers compare one video twice. Added a method note (page + print, NL/EN). The LLM prompt still has no rule to say this in the prose: add one before the October edition.
- The EN translation prompt receives only the Dutch JSON, so topic labels stay Dutch in EN prose ("complottheorie") while the EN table shows `label.en`. Fix (not done): pass an nl->en label map into `TRANSLATE_DUIDING_PROMPT`.
- The number guard allows any number that occurs anywhere in the facts (day-of-month and month digits let most small integers pass), so a wrong-context number is caught only by the human read; the review gate is the real control.
