# Debate Thermometer 3837: printable report - owner PR delivered the route, the gaps only showed up in a real PDF

**Date:** 2026-09-20 - task 3837 (board 73, <github-org>/debate-thermometer) - PR #12

## What happened
Owner PR #10 (commit message cites `#3836/#3837`, no task-ID in title/branch) had already shipped
`/report/<vid>/print`, the "Rapport (PDF)" button, admin-only maker advice with the confidential
marker and NL/EN. The task was still `todo` with zero comments, and the base clone was stale.
Reading master + `git log sshfetch/master --grep 3837` found it; reading the code alone made it
look complete. Three real gaps only surfaced by driving the app with fake login and rendering
`page.pdf()` in Chromium, then rasterizing with PyMuPDF (`fitz`) and *looking* at the pages:

1. **Anonymous `/print` returned JSON 401** (`auth.login_required` is for fetch() endpoints), the
   AC asks for a login redirect. Fix: a page variant `login_required_page` -> 302 to
   `/login?next=<script_root+path>`; `login()` stores a validated same-site `next` (`_safe_next`).
2. **Empty trailing page.** `.page:last-child { break-after: auto }` never matched because the
   `position: fixed` footer div was the last child of `<body>`. Fixed elements still count as
   siblings for `:last-child`. Move the footer before the pages.
3. **Fragmented sections lost their padding.** With `@page { margin: 0 }` and padding on `.page`,
   padding only applies at the start of the first / end of the last fragment, so a section that
   runs onto a second page starts at the paper edge and overlaps the fixed footer.
   `box-decoration-break: clone` (+ `-webkit-` prefix) repeats it on every fragment.

Also: the first probe's "confidential marker present for non-admin" was a false positive because
the word sits in a CSS class name (`.confidential`); assert on the rendered *text* of the PDF, not
on raw HTML substrings.

## Reuse
- For print/PDF ACs: render with Playwright `pdf(prefer_css_page_size=True, print_background=True)`,
  count pages, check the minimum chars per page (a blank-footer page shows ~110 chars), look at a
  montage of the pages. Test files in `tests/test_print_report.py` pin the CSS hooks; mutation
  check by `git stash push -- <src files>` then run tests (6/10 failed unfixed).
- `keep-with-next` for headings: `break-after: avoid` on h2/h3 (costs an extra page sometimes).
- Not verified: Firefox/Safari print engines; `min-height: 100vh` on the cover worked in Chromium
  only. Not deployed (deploy = copy to `C:\deployed\debate-thermometer` + restart service).

Related: [[debate-thermometer-insights-3836-owner-pr-delivered-code-but-live-backfill-crashed-llm-json-flake]],
[[debate-thermometer-admin-advice-3800-idless-batch-delivered-iam-role-claim-name-mismatch]]

UPDATE 2026-09-20 (REVIEW): approved + squash-merged PR #12 (84ebe2c) to master, task -> testing (review_confidence 82,
test_confidence 70). Fixed in review: `_safe_next` open redirect via a tab character
([[review-safe-next-redirect-startswith-slash-passes-tab-char-open-redirect-3837]]) and PR #11's stale
"anonymous /print = 401" test (semantic conflict with #12, invisible to git). Re-rendered real Chromium PDFs
(admin/user x NL/EN, live-data copy via DEBAT_DATA_DIR + Flask test client HTML + Playwright `pdf()`): A4, no blank
page, footer on every page, confidential marker only in admin PDF. Still open: dark full-bleed cover vs the "licht
thema" wording (owner design call), `/print` lacks `Cache-Control: private, no-store`, not deployed.
