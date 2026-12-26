---
title: "Relative-link fix verified only via filename URL, still broken at the app's real (slash-less) landing URL"
source: "Task 869eh4k39, PR #102, jengo-agi Test Results dashboard prefix-redirect fix — review session, 2026-08-22"
type: discovery
date_integrated: 2026-08-22
tags: [code-review, relative-urls, rfc-3986, whatwg-url, oidc-redirect, jengo-agi, verification-gate]
relevance_to_jengo: "Adds a 56th checklist branch to the ClickUp REVIEW prompt (AgentCoordinator.cs) — a class of incomplete fix that passes every direct-URL verification a reviewing agent would normally trust, while still failing for the actual reported bug."
---

# Relative-link fix verified only via filename URL, still broken at the app's real (slash-less) landing URL

## Core Claims

1. A relative `href`/`fetch` fix (dropping a leading `/` to escape a reverse-proxy path prefix)
   resolves differently depending on whether the *referring page's own URL* ends in a filename,
   a trailing slash, or neither — per the WHATWG URL Standard / RFC 3986 relative-reference merge
   algorithm, a base URL with no filename and no trailing slash (`https://host/app`) drops the
   entire last path segment when resolving a relative reference, sending `href="page.html"` to
   `https://host/page.html`, not `https://host/app/page.html`.
2. An app can have its own pre-existing, entirely unrelated redirect/entry-point logic (an OIDC
   post-login `RedirectUri`, a base-route handler) that hardcodes the slash-less form as the
   URL real users land on — making this the COMMON case, not an edge case, for that specific app.
3. A PR fixing exactly this bug can verify its own fix by curling/navigating directly to the
   fixed page's filename URL (`.../app/page.html`) — which resolves correctly regardless of the
   slash issue, since a filename URL is immune to it — and conclude the fix is complete, without
   ever testing the actual click-through from the app's real landing URL.
4. This is invisible to every mechanical check (build, lint, direct-URL curl) because the bug is
   purely about which URL the *browser's address bar* holds at the moment the relative link is
   evaluated — a property no build/test tool inspects, and one only a live URL-resolution check
   (or full browser navigation) reveals.

## Key Concepts

- **Relative-reference merge algorithm (RFC 3986 §5.3 / WHATWG URL Standard):** given base URL
  `B` and relative reference `R` with no scheme/authority, the resolved URL takes `R`'s path
  appended to `B`'s path *up to and including the last `/`*. If `B`'s path has no `/` after its
  first character (e.g. `/app`), that "last `/`" is the leading one — so the merge yields `/` +
  `R`, discarding `app` entirely.
- **Filename-URL immunity:** any URL ending in a real filename (`.../app/page.html`) is immune to
  this ambiguity for relative references INSIDE that page, because the file itself supplies the
  trailing `/`-equivalent boundary. Only bare directory-style URLs (`.../app`, no trailing slash,
  no filename) are affected.
- **Landing-URL determinism:** an app's actual entry-point URL for a realistic user session is
  often fixed by code the current diff never touches (an auth redirect, a default-route
  handler) — reviewing only the diff's own files misses this dependency entirely.

## Architecture / Mechanism

In the confirmed case (jengo-agi, task 869eh4k39):

- `Program.cs`'s IIS-reverse-proxy prefix-stripping middleware, when an unauthenticated request
  hits a protected page, challenges via OIDC with `RedirectUri` computed from the stripped
  request path — and a special case (`if (redirectUri == "/" && ...) redirectUri = "/jengo-agi";`)
  hardcodes the POST-LOGIN landing URL to the slash-less form. This code is untouched by, and
  entirely unrelated to, the PR fixing the Test Results page links.
- The PR fixed two things: (a) `test-results.html`'s own internal `fetch('api/test-results')`
  (relative to its OWN filename URL, always safe) and (b) two `index.html` nav-link `href`s
  (relative to WHATEVER URL `index.html` itself was loaded from — unsafe, since that's the
  slash-less OIDC landing URL).
- The PR's own verification tested (b) only via a direct `curl https://host/jengo-agi/test-results.html`
  — a filename URL, immune to the bug — never via simulating a click from `index.html` loaded at
  the real `https://host/jengo-agi` (no slash) landing URL.

## Implications for Jengo

- A "verified live" claim in a PR/ClickUp comment for a relative-URL fix is not sufficient
  evidence on its own — the reviewing agent must independently identify what URL the fix's own
  referring page is ACTUALLY loaded from in production, not just trust that the direct-navigation
  test the PR describes covers the real entry point.
- This check is cheap: `new URL(relativeHref, realLandingUrl).href`, evaluated via a headless
  Playwright `page.evaluate()` call (no live login, no auth session needed) against the real
  Chromium URL parser, gives a definitive yes/no in seconds.
- Generalizes beyond this one app: any reverse-proxied app with a path-prefix + an OIDC/auth
  redirect that doesn't preserve the trailing slash is a candidate for this exact bug class on
  ANY relative link added to its authenticated landing page.

## Connections to Existing Knowledge

- Sibling pattern to `knowledge/review-spa-basename-email-link-double-prefix-869ec3dn6.md`
  (EMAILED-DEEP-LINK-DUPLICATES-SPA-BASENAME-PREFIX CHECK) — both are "a URL-prefix concatenation
  bug that a direct/isolated test doesn't reproduce, but the real end-to-end entry path does."
  The basename-prefix case is a DOUBLING bug (prefix appears twice); this one is a DROPPING bug
  (prefix disappears entirely) — opposite failure modes, same root cause class (verifying a URL
  construction/resolution step against a fixture URL instead of the real one).
- Also related to `knowledge/jengo-agi-absolute-paths-break-under-reverse-proxy-prefix.md` (the
  original bug this PR was fixing) — this is the round-2 finding that the "make it relative"
  fix pattern itself has its own failure mode when the referring page's own URL varies.

## Actionable Takeaways

- Added as the 56th numbered check in the ClickUp REVIEW prompt
  (`jengo-agi/Services/AgentCoordinator.cs`, "RELATIVE-LINK-HREF-BROKEN-AT-REALISTIC-LANDING-URL
  CHECK") so future review sessions on ANY repo check this before trusting a relative-URL fix's
  own stated verification.
- Suggested root-cause fix for THIS specific case (left on PR #102 as a review comment, not yet
  applied): add the trailing slash at `Program.cs:439` (`redirectUri = "/jengo-agi/";`) — a
  one-line change that fixes the root cause for every current and future relative link on the
  dashboard's authenticated pages, rather than patching each link's `href` individually.

## Update 2026-08-22 (task 869enmcz1, PR #104 review — REGRESSION variant, not just incomplete fix)

A same-day sibling task (869enmcz1, "fix the other 3 public dashboard pages") hit the identical
bug class again on the SAME file (`index.html`), but in a form the original 56th check didn't
explicitly cover: this time the "make it relative" pattern **broke code that was already working**,
rather than merely failing to fully fix broken code.

**What happened:** `index.html` has its own `window.fetch` monkey-patch (unrelated, predates both
tasks, since April) that rewrites any ABSOLUTE `fetch('/...')` call to `/jengo-agi/...` before the
real fetch fires — specifically so `fetch()` calls in this file are immune to the slash-less
landing-URL problem. PR #104, applying the same "drop the leading `/` for consistency" convention
used correctly elsewhere in the task, converted 3 of `index.html`'s own `fetch()` calls (a WhatsApp
contact toggle, a WhatsApp interval save, an autonomous-log fetch) from absolute to relative. This
looks like the same class of fix as the nav-link hrefs — but the monkey-patch's guard is
`if (url.startsWith('/') && ...)`; a relative URL never matches, so the patch no longer touches
these 3 calls, and they now resolve directly against the page's own slash-less landing URL —
reproducing the exact domain-root bug, except this time as a **regression**: these 3 calls were
correct and working (via the patch) immediately before this PR, and broken by it.

**Generalized lesson:** the 56th check's framing ("a fix that only works from the URL the fix's own
testing happened to use") implicitly centers on *incomplete* fixes. The same root cause has a second
failure shape: **"fixing" (making relative) something that was already correct via a DIFFERENT
mechanism (an absolute path + a monkey-patch/rewrite layer) that specifically exists to route around
this exact hazard.** Before approving any "convert absolute → relative for consistency" diff, check
whether the file has its own patch/rewrite layer whose *own trigger condition* depends on the URL
staying absolute (`startsWith('/')` is the common shape) — converting to relative silently opts a
call OUT of that protection, with no error, no test failure, and a grep-for-remaining-absolute-paths
verification sweep (exactly what this PR's own AGENT_PROGRESS entry ran) actively rewards the
regression, since "0 remaining absolute references" is what such a sweep is looking for.

**Verification method used (no live browser needed):** Node's built-in `URL` — same WHATWG
resolution engine class Chromium uses — settles this in one line, no Playwright required:
`new URL('api/whatsapp/...', 'https://host/jengo-agi').href` → `https://host/api/whatsapp/...`
(wrong). This is cheaper than the Playwright `page.evaluate()` approach the original 56th check
recommends and is sufficient whenever no live authenticated session is needed to establish the base
URL (the base URL here is just the documented, code-confirmed OIDC redirect target string).

**Outcome:** PR #104 was sent back CHANGES REQUESTED (not merged) — both the 5 nav-link hrefs (same
issue as PR #102) and the 3 regressed fetch() calls need to revert to absolute, or the root-cause
`Program.cs:439` trailing-slash fix (still unapplied, still the real fix) needs to land first. See
`jengo-agi/Services/AgentCoordinator.cs`'s 56th check, extended with this variant.
