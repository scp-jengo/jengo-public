---
title: "SEO God 216: 'nothing left to implement' skipped the one sub-item gated on the owner; his one-line reply was the go-ahead. Security-header auto-fix boundary (nosniff + SAMEORIGIN yes, HSTS/CSP/Permissions-Policy no)"
source: "JengoWork task 216 (board 5, SEO God), TODO session 2026-09-24, PR owner/seo-god#889"
type: "pattern"
date_integrated: "2026-09-24"
tags: [seo-god, technical-audit, security-headers, wordpress-plugin, human-goahead-gate, stalled-task, php-sapi-verification]
relevance_to_jengo: "Two reusable rules: (1) how to read a stalled task whose only unfinished item was gated on a named human, and (2) where the line sits for pushing security headers blind from a CMS plugin."
---

# Task 216: a gated sub-item is not "done", and a human reply is its go-ahead

## What happened

Task 216 had three scope items: viewport tag, canonical URL, security headers. Item 3 said
"likely out of scope for auto-fix; confirm with the owner before attempting". Viewport and canonical
shipped in PR #631 (via #623). Then several consecutive sessions over ~7 weeks (2026-08-03 to 2026-09-10) each concluded
"fully verified shipped, nothing left to implement", each noting security headers were "correctly
untouched pending your go-ahead", and bounced the task review -> feedback -> a triage note asking
the owner to click testing. Nobody treated the un-done, explicitly gated item 3 as remaining work.
the owner's reply was one line: "resolve what still needs to be done here", and the task went back to
`todo`.

## Rules

1. **"Untouched pending go-ahead" is an open item, not a finished one.** If a session's own
   verification comment says a scoped item was left alone waiting for a human, the task is not
   "nothing left" - it is "blocked on a decision". Say that (`needs input` with a concrete
   proposal) instead of "fully shipped", or the task loops between lanes.
2. **A short human reply on such a task is the go-ahead, not a request to re-verify.** Read what
   was gated, implement the smallest reversible slice, and put the decision in a table in the PR
   (what is auto-applied, what is not, why) so overriding it costs one comment. This is the
   go-ahead-gate counterpart to `decision-needed-triage-task-resolve-not-bounce-2945`.
3. Check the LAST human comment against the "nothing left" verdicts before trusting the verdicts.

## Security-header boundary for a CMS-plugin auto-fix

Auto-apply (Fixable=true, plugin sends them via the `wp_headers` filter):
`X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN` - near-zero downside; WordPress core
already sends SAMEORIGIN for admin/login. Keep a filter (`seo_god_security_headers`) for the rare
site that must be embedded elsewhere.

Keep manual (copy-paste snippets only):
- **HSTS** - browsers cache it for the whole max-age; a bad rollout (not fully HTTPS, HTTP-only
  subdomain) locks visitors out for up to a year. Matches the earlier finding that the product
  treats HSTS as human-gated: [[ownernl-http-https-redirect-hsts-human-gated-1177]].
- **CSP** - too strict silently blocks the site's own scripts/fonts/embeds.
- **Permissions-Policy** - `camera=()`/`microphone=()` also disables those features inside embedded
  third-party widgets (video calls, store locators).

Implementation detail worth reusing: a `wp_headers` callback must not clobber a header another
plugin already sent - check both the `wp_headers` array (case-insensitive) AND `headers_list()`,
because `WP::send_headers()` uses `header()` with replace semantics.

## Verification technique (no WordPress on the box)

`headers_list()` returns an empty array under PHP CLI, so a CLI unit test cannot exercise the
"already sent" branch. Run the class inside `php -S <ip-address>:<port> router.php` with a tiny harness
that mimics `WP::send_headers()` (apply `wp_headers`, then `header()` each entry) and `curl -i` it.
Kill the server by its WINDOWS pid (`netstat -ano | grep :<port>`), not Git Bash's `$!`, which is an
MSYS pid that `taskkill //PID` reports as not found.

## Related
- [[seo-god-audit-checker-architecture-embedding-infra-3374]] (IAuditChecker / Fixable + FixAction wiring)
- [[seo-god-audit-checker-header-capture-allowlist-gotcha]] (response headers are only visible to a checker if captured during the crawl)
- SEO God PR #853 (security-headers checker, task 1670) shipped the detect-only half; #889 adds the fix.
