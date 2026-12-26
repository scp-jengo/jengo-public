---
title: JengoAGI wwwroot pages break under the /jengo-agi/ reverse-proxy prefix
source: task 869eh4k39 (Test Results dashboard, testing-failed round)
type: pattern
date_integrated: 2026-08-22
tags: [jengo-agi, reverse-proxy, pathbase, static-files, wwwroot]
relevance_to_jengo: recurring bug class in the jengo-agi codebase Jengo itself maintains
---

# JengoAGI wwwroot pages break under the /jengo-agi/ reverse-proxy prefix

## Core Claim
Live, jengo-agi is reverse-proxied under `https://<prod-host>/jengo-agi/`
(`web.config` → IIS/ARR → `Program.cs` middleware sets `ctx.Request.PathBase =
ctx.Request.PathBase.Add("/jengo-agi")`). Any hardcoded absolute root-relative path
(`fetch('/api/x')`, `<a href="/y.html">`) inside a static `wwwroot/*.html` page resolves,
from the BROWSER's perspective, to the DOMAIN ROOT — not `/jengo-agi/…` — because the
server-side `PathBase` middleware has no effect on literal paths baked into already-served
HTML. The domain root at that hostname is a *different*, OIDC-gated app, so the request
either 404s or gets redirected to that other app's `/auth` flow.

## Evidence
Reproduced live via curl (task 869eh4k39, PR #102):
```
curl https://<prod-host>/api/test-results
# -> HTTP 200, but Content-Type text/html and the OTHER app's SPA shell — not JengoAGI's JSON
curl https://<prod-host>/jengo-agi/api/test-results
# -> HTTP 200, correct JengoAGI JSON
```
Same reproduction on `/api/build-status`. the owner's bug report ("redirected to
<prod-host>/auth?redirect=%2Fapi%2Ftest-results") is that other app's own
auth guard reacting to the misrouted request.

## Scope confirmed
- Fixed (869eh4k39/PR #102): `wwwroot/test-results.html`'s own fetch + JSON link, and the
  2 "Test results" nav links in `index.html`.
- Still broken (filed as follow-up ClickUp task 869enmcz1, Jengo AGI board):
  `status.html`, `task-outcomes.html`, `daily-summary.html`'s own internal fetch calls, and
  ~8 more absolute links in `index.html`.

## Fix pattern
Convert the absolute path to relative (drop the leading `/`): `fetch('api/test-results')`,
`<a href="test-results.html">`. Because every affected page lives flat in `wwwroot/`, a
relative reference resolves correctly under BOTH the proxied prefix (relative to the page's
own served URL) and a bare-root deployment (no prefix) — no PathBase-detection JS needed.

### Correction (2026-08-22, task 869enmcz1, PR #104) — relative is NOT universally safe
The "no PathBase-detection JS needed" claim above only holds when the page is always
reached at a URL ending in its own filename (`.../jengo-agi/status.html`) or a
trailing-slash directory (`.../jengo-agi/`) — relative-path resolution then correctly
targets `.../jengo-agi/api/...`. `index.html` breaks this assumption: its real live
entry point is the post-login OIDC redirect target, which is the bare, trailing-slash-less
string `/jengo-agi` (a literal in `Program.cs`, not yet fixed — tracked on sibling PR #102 /
task 869eh4k39). Per WHATWG URL relative-resolution, a base URL with no trailing slash
treats its last segment as a file, not a directory — `status.html` resolves the SAME way a
literal absolute `/status.html` would (both land on the domain root's other app), until
that Program.cs redirect target gets a trailing slash. `index.html` also already has a
`window.fetch` monkey-patch (live since April) that rewrites any `fetch('/...')` call to
`/jengo-agi/...` before the real fetch fires — so for fetch() calls specifically, staying
ABSOLUTE and leaning on the existing patch is *more* robust than going relative, precisely
because the patch normalizes regardless of the page's own trailing-slash state. `<a href>`
nav links get no such patch (pure browser navigation) — for `index.html` specifically they
were reverted to absolute too, matching the owner's own live URL-resolution verification, as
an interim state until the Program.cs root-cause fix lands. Verdict: **relative-path is the
correct fix per-page ONLY when that page's own served URL reliably has a trailing slash or
filename** (true for status.html/task-outcomes.html/daily-summary.html, all always loaded
by their own explicit filename) — check each page's actual entry point before applying the
blanket "drop the leading slash" rule from a sibling task's diff.

## Why this wasn't caught earlier
PR #81 (the original feature PR) verified against an isolated local Kestrel harness with no
PathBase/reverse-proxy layer at all — a fully valid verification technique for the feature's
own logic (see `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`), but
structurally blind to a routing bug that only exists when the *deployed* proxy topology is in
the loop. General lesson: an isolated-harness verification proves the code's logic is right:
it does not prove the code is reachable at its real deployed URL. For any jengo-agi
`wwwroot/*.html` page, the reachability half needs a live curl against the actual
`<prod-host>/jengo-agi/...` URL, not just the harness.

### Resolution (2026-08-22, task 624, PR #105) — deferred sites now safely converted
PR #102's Program.cs trailing-slash fix (`redirectUri = "/jengo-agi/"`) merged the same day,
closing the precondition PR #104 was blocked on. Task 624 — filed independently on the
JengoWork tracker, word-for-word the same bug description as 869enmcz1 but a completely
unrelated ID with zero cross-reference — turned out to be exactly the right trigger to check
whether that precondition had landed. Converted `index.html`'s 5 nav links + 3 raw `fetch()`
calls (whatsapp toggle/interval, autonomous last-log) to relative, matching the other pages.
Left the ~27 `api()`-wrapped calls and the watchdog-start `fetch()` absolute permanently (no
precondition dependency — different reasons, see above). **Detection method:** a plain
`gh pr list --state open --search 624` found nothing (correct — no PR existed yet under that
ID); the `--state all --search 624` MERGED-PR sweep also found nothing (PR #104 never
mentioned "624" anywhere). What actually surfaced the duplicate was recognizing the task
DESCRIPTION text was itself near-verbatim identical to PR #104's own body/commit messages —
i.e. matching by content, not by ID/branch/PR search, once the ID-based searches came up
empty. This is a variant of the near-identical-ID duplicate-ticket pattern but with NO shared
ID substring at all between the two tickets.

## Connections
- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — the harness
  pattern this bug slipped past
- Prior related fixes in the same repo: `fix/869ejxa11-oidc-proxy-header-strip`,
  `fix/459-oidc-redirect-forwarded-host`, `fix/869ec262t-oidc-prefix-redirect` — all attack
  the same underlying "app is proxied under a subpath" reality from the auth-cookie/redirect
  side; this is the same reality hitting static-page navigation instead.
- `duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md` — the closest
  existing pattern doc for a cross-ID duplicate; this case is the harder variant since even
  the IDs share no substring, only the prose does.

## Actionable Takeaways
- When reviewing/testing any NEW jengo-agi `wwwroot/*.html` page, curl its real live URL
  under the `/jengo-agi/` prefix (not just localhost) before calling verification complete.
- When touching an EXISTING page in this family, grep it for `fetch('/`  and `href="/` —
  if found, it's very likely also broken this same way; fix all instances in the file, not
  just the one in scope, to avoid a half-fixed page.
