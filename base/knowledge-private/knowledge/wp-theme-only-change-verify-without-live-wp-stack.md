# Verifying a WordPress theme-only PHP/CSS change with no live WP stack

## Context
a client Insights' public site is a WordPress theme (`wordpress/theme/`), not the React
frontend. Orchestration sessions on this host have no XAMPP/local WP install and no MCP
browser tool by default (see [[headless-orchestration-no-browser-mcp-transient-playwright-install]]
for the general "check for Python's playwright before giving up" pattern). A pure
markup+CSS change to a theme file (e.g. `footer.php`) still needs real visual verification —
"the PHP has no syntax errors" does not prove a hover/interactive effect or a responsive
layout actually looks right.

## Technique
1. `php -l <file>.php` — catches fatal syntax errors for free (this host has PHP on PATH:
   `/c/tools/php85/php`).
2. Write a throwaway PHP file that stubs only the WP helper functions the snippet under
   test actually calls (`esc_html`, `esc_url`, `get_template_directory_uri`, `bi_icon`, …
   — as plain PHP functions returning harmless values) and `include`s/echoes just the
   changed markup fragment (not the whole template, which usually needs a real DB/CPT
   query context). Run it with the CLI `php` binary to get the exact rendered HTML the
   real WP call would produce for that fragment, since the escaping/URL-building
   functions being stubbed are typically trivial passthroughs in WP core.
3. Copy the *real* compiled CSS file (e.g. `assets/css/main.css` — check `functions.php`
   for whether it's `wp_enqueue_style`'d directly or goes through a Vite/webpack build;
   if enqueued directly with no `dist/` step, the source file IS the shipped file) and the
   real new image asset into a scratch folder alongside a minimal `index.html` wrapping the
   rendered fragment with `<link rel="stylesheet">` to that CSS.
4. Screenshot with Python's `playwright.sync_api` (already available on this host with a
   cached chromium even with no Claude-Code browser MCP configured) at both the default
   state and after `.hover()` on the interactive element, plus at a mobile viewport width,
   to confirm the CSS transition and responsive stacking rules actually apply.

## Principle
A "no live environment" verification gap does not have to mean "implemented but
unverified" (`feedback` status) for a theme-only markup+CSS change — the actual shipped
CSS and PHP-escaping behavior can be reproduced faithfully outside WP by stubbing only the
handful of helper functions a small fragment touches, because those helpers are typically
pure/deterministic (escape a string, build a URL) rather than stateful.

## Implications for Jengo
On any a client-platform (or similar WP-theme) task that touches only `.php` markup +
`.css` with no PHP business logic (no DB query, no CPT lookup, no conditional depending on
live post data), prefer this stub-and-screenshot technique over declaring verification
impossible. Reserve `feedback`-status "unverified" for changes that genuinely depend on
live data or a full request/response cycle (auth, DB writes, REST endpoints) that can't be
faithfully stubbed in a few lines.

## Connections
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]]

## Addendum (task 869egbvqp, 2026-08-15 — a REST-backed interactive form is NOT off-limits)

The "reserve `feedback` for … REST endpoints" line above overstates the limitation. Built a
brand-new page (a Contact form posting to a new WP REST route) and got full, real
verification without a live WP install by splitting the stack in two, each verified with an
existing pattern:

1. **Server side** — stub-and-require test
   ([[a client-platform-wordpress-plugin-php-has-no-test-framework-stub-and-require]]) against
   the real `RegisterRoutes::submit_contact()` method: stub `wp_mail`/`get_option`/
   `sanitize_*`/`is_email`, assert on the real `$GLOBALS['__mail_calls']` recording (right
   recipient, Reply-To, subject, body), validation errors, and the server-side honeypot.
   19/19 assertions; meta-verified by deliberately deleting the email-validation check in a
   scratch copy and confirming the harness fails in exactly the 3 expected places (same
   discipline as the addendum in the stub-and-require doc).
2. **Client side** — the stub-and-screenshot fragment from this doc, but driven live with
   Playwright's `page.route()` to intercept the `fetch()` call the form makes and return a
   scripted response (200 success / 400 error / — for the honeypot case — asserting *no*
   request was made at all). This exercises the real, unmodified JS the PHP template emits
   (fill fields → submit → success state shown; error path renders the server's message;
   honeypot silently drops the submission before any network call).

Neither half is a live WordPress instance, and neither is a mock of the code under test —
each is the real code with only its external environment (WP core functions, the network
call) faked. Together they cover the full request path a live install would exercise, just
split across two harnesses instead of one end-to-end run.

**Revised rule:** a REST endpoint is verifiable this way whenever the endpoint's logic is
in a single, `require`-able file with a small, stubbable WP-core surface (no real DB writes
beyond `wp_insert_post`-style calls that can be call-recorded rather than persisted) — that
covers the overwhelming majority of this plugin's routes. Reserve the honest
"implemented but unverified" `feedback` framing for routes that need something a stub can't
faithfully fake: real `$wpdb` SQL semantics, multisite, or a genuine third-party network
call whose response shape matters (Stripe, the registry sync) beyond "was it called with
these args".
