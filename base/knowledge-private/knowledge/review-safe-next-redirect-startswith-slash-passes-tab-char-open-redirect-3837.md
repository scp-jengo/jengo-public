---
title: "Same-site 'next' validator (startswith('/'), not '//', no backslash) still passes '/<TAB>/evil.example'"
source: task 3837 (JengoWork board 73, debate-thermometer), PR #12 review, 2026-09-20
type: pattern
date_integrated: 2026-09-20
tags: [security-review, open-redirect, login-next, flask, werkzeug, whatwg-url]
relevance_to_jengo: Every repo with a "log in, then return to the page you wanted" flow (login?next=, returnUrl)
  usually hand-rolls the same three checks. This one passed a PR that had its own tests for exactly those checks.
---

# The classic three-check `next` validator is one check short

## What happened
PR #12 added `login?next=<path>` and `_safe_next()`: accept only a value that starts with `/`, does not
start with `//`, contains no `\`. Its tests covered `https://evil`, `//evil`, `/\evil`, `report/x`.

A probe with `next=/%09/evil.example` (query-decoded: `/<TAB>/evil.example`) passed the validator, and
Werkzeug's `redirect()` even returned `Location: //evil.example` in the Flask test client. Browsers
(WHATWG URL parser) delete ASCII tab / CR / LF from a URL before parsing, so `/<TAB>/evil.example`
becomes the protocol-relative `//evil.example` -> open redirect after a legitimate login. Other control
characters (`\r`, `\n`) instead crashed `redirect()` with a 500 (header injection guard), a cheap
error-on-demand link.

The value is stored in the session at `/login` and re-validated in `/callback`; the re-validation is the
same function, so the production (non-dev-fake) path is affected too.

## Fix
Refuse every control character (`ord(c) < 0x20 or c == '\x7f'`) on top of the three checks. Test with
`/\t/x`, `/\r/x`, `/\n/x`, `/\x0b/x` directly against the validator AND end to end via `/login?next=/%09/x`
(assert the evil host is absent from `Location`).

## How to spot it in review
- Any `startswith("/")`-style allow check on a redirect target: probe with tab/CR/LF/VT, not only `//` and `\`.
- Probe the real redirect call, not just the validator: Flask test client + `/login?next=/%09/evil`.
- A green suite proves nothing here: the author's tests mirror the author's three checks.

## Also from this review
- Merging master into a PR branch showed a semantic (not textual) conflict: sibling PR #11 asserted the old
  401 for anonymous `/print` in its own test; only running the merged tree's tests caught it (git saw only an
  AGENT_PROGRESS.md add/add conflict).

Related: [[review-oauth-returnurl-open-redirect-plus-identity-confirm-token-replay-967]],
[[debate-thermometer-print-report-3837-owner-pr-delivered-page-route-gaps-found-only-by-rendering-a-real-pdf]]
