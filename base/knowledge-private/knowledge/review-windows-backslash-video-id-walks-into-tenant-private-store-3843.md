---
title: A private store makes a loose pre-existing file route exploitable - a Windows backslash in a URL id walked from the public reports into a tenant's private ones (task 3843)
source: JengoWork task 3843 (board 73, REVIEW), PR #15 <github-org>/debate-thermometer, squash 267e016
type: discovery
date_integrated: 2026-09-24
tags: [review, multi-tenant, path-traversal, windows, debate-thermometer, state-enabling, false-negative-probe]
relevance_to_jengo: second confirmed instance of the STATE-ENABLING CHECK, with a concrete recipe for the file-store variant and a trap that makes a real leak look like a clean 404
---

# What happened

PR #15 added tenants: private measurements in `data/tenants/<slug>/reports`, next to the public
`data/reports`. Its isolation design was careful (membership gate returns 404, slug regex, hashed
keys, stripped advice, 50 new tests, 14 mutation checks). The leak was in code the PR barely touched:

- `GET /report/<video_id>/snapshot.html` and `/report/<video_id>/print` pass the Flask `<video_id>`
  string straight into `storage._html_path/_json_path` (`os.path.join(dir, f"{vid}.{lang}.html")`).
- Flask's default converter forbids `/` but not `\`. On Windows (the deploy host) `\` is a separator:
  `/report/..%5Ctenants%5Cacme%5Creports%5C<id>/snapshot.html?lang=nl` returned 200 with the tenant's
  private report to an ANONYMOUS visitor; `/print` gave any logged-in non-member the print report.
- The routes were equally loose on master, but before tenants the only `*.nl.html` files reachable
  that way were public. The PR made a private directory exist next to them: STATE-ENABLING CHECK
  (see [[review-new-state-exposes-latent-untouched-code-path]]).

# The trap that hid it

My first probe run returned 404 for every variant. That was a FALSE NEGATIVE: the tenant files existed
only as `.nl`, the test client's locale defaulted to `en`, `snapshot` then fell back to
`canonical_lang(vid)`, which lists the directory by regex and finds nothing for a traversal id. Adding
`?lang=nl` turned every 404 into a 200 with the private title in the body. Lesson: a traversal probe
needs the request to match what the file layout actually contains (locale, extension), and must assert
on a marker string in the body, not just on the status code. A 404 proves nothing until a positive
control on the same route succeeds.

# Fix that worked (and why at the choke point)

`storage.valid_video_id()` (`re.fullmatch` of `[A-Za-z0-9_-]{11}`; `fullmatch` because `$` also matches
before a trailing newline). `load_report/load_html/history_points` return nothing for anything else;
`_json_path/_html_path/archive_to_history` raise. Validating in the two leaking routes would have fixed
the symptom; the choke point fixes every current and future caller. The API (`api.py`) already validated
with `VIDEO_ID_RE`, which is why only the HTML routes leaked.

Regression tests fail on the old `storage.py` (checked by putting `git show HEAD:storage.py` back
temporarily - no `git stash`, see [[git-stash-shared-across-worktrees-cross-session-collision]]) and
cover both the storage functions and the routes for anon/outsider/other-tenant member, raw and `%5C`.

# How to apply in a review

1. Whenever a PR adds a per-tenant / private directory or table next to a public one, list every route
   whose URL segment reaches a file path and check the segment is validated to the exact id shape.
2. On a Windows host, test the backslash variant (raw and `%5C`/`%5c`), through the real server too
   (`curl --path-as-is`), not only the framework test client.
3. Probe with the locale/extension the files really have, and require a marker string in the response.

# Verification notes (same session)

- Real server recipe: copy `C:\deployed\debate-thermometer\data` to a scratch dir, seed a tenant with the
  app's own `tenants`/`storage` modules under `DEBAT_DATA_DIR`, run `python app.py` with `PORT`, `HOST`,
  `PUBLIC_BASE`, `USAGE_FLUSH_SECONDS=0`. Stop it by the WINDOWS pid from `netstat -ano | grep :PORT`
  (Git Bash `$!` is an MSYS pid, not what `taskkill` needs).
- Git Bash: `python -c "open('/c/...')"` fails (Windows Python cannot read `/c/` paths) - use `C:/...`;
  `curl -w` strings starting with `/t/` get path-mangled - set `MSYS_NO_PATHCONV=1`; `curl -o /dev/null
  -w %{size_download}` reports 0 (write error 23), fetch to a real file when you need the size.
- Widget from a second origin: a stdlib `http.server` on another port serving a page with the
  `<script data-video=...>` tags, Playwright, read `div.shadowRoot a` text/href.

Related: [[debate-thermometer-multitenant-3843-adopt-finished-pr-verify-isolation-shadow-widget-cross-origin-deploy-list-gap]]
(the implementer's session on the same PR; it verified isolation through the tenant routes and the API,
not through the public routes' id segment).
