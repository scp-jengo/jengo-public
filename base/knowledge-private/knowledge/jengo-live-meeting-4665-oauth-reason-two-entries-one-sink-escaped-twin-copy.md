# Jengo Live Meeting: OAuth "reason" DOM XSS has two entries to one sink, and an escaped twin of the same banner (task 4665)

**Date:** 2026-09-30 | **Task:** JengoWork 4665 (board 6, security-scan finding `7f6ae2a9cd`, high) | **Outcome:** refined (value 21, effort 2, risk 8, intent_confidence 92)

## What was found

`handleOAuthReturn()` in `public/js/ui.js` reads `reason=` from `location.hash`, runs `decodeURIComponent()` and passes it to `t('integrations.googleFailed', {reason})`. The result goes into `banner.innerHTML` with no escaping. The decode is what makes it exploitable: browsers percent-encode `<`, `>` and `"` in `location.hash`, and the decode restores them.

The same banner exists a second time in `public/js/pages.js` (`announce()`), where the whole text is wrapped in `esc()`. Two copies of one UI element, only one escaped. `t()` itself must not escape: the same helper feeds `textContent` callers and would double-escape.

## Two entries to one sink (the scan named only one)

The scan described the address-fragment entry. A second entry runs through the server: `googleCallbackPage(ok, reason)` in `server.js` takes `?error=` from `/api/integrations/google/callback` verbatim as `reason` and, when there is no popup opener, does `location.replace("#integrations?google=error&reason=<encoded>")`. A crafted callback URL therefore lands on the same client sink. Fixing the server-rendered callback page (task 4651) does not close it, so the refined spec says to fix the sink.

## Scope boundaries used

The same scan run (2026-09-30 13:32 UTC) filed siblings, each a different sink, kept separate and named "do not wait" in the spec: 4650 (reflected XSS in `/api/auth/callback`), 4651 (JSON inside the callback page's inline script), 4667 (drafts viewer `err.message` into innerHTML), 4670 (no CSP, defence in depth). Dedup scan of board 6 (191 tasks, grep on xss/innerhtml/hash/escape/finding id) found no true duplicate.

## Reusable pattern

1. A scan finding names one entry to a sink. Walk backwards from the sink through every producer, including server-side redirects that rebuild the fragment or query string.
2. Grep for the twin of a UI element (same i18n key, same CSS class). One escaped copy next to an unescaped copy is the divergence to look for.
3. Escape at the `innerHTML` site with the local `esc()`, not inside the i18n helper.
4. Scan line numbers are stale against develop (finding said `ui.js:1046`, develop has it near 1076). The local clone is on `master`; read `origin/develop` with `git show`.
5. This refinement verified statically only (code read on `origin/develop`), and said so. The spec's Done-when demands a Playwright test that fails on current develop, which is the machine proof.

Related: [[jengo-live-meeting-transcript-markdown-is-line-anchored-forgeable-writers-vs-parsers-4669]] (same scan run, different class: one shared helper vs. many writers and parsers).
