---
title: Review a redirect-target fix against ALL downstream normalizers, not just the raw challenge value
source: task 869eh4k39 (Jengo AGI, PR #102, round 3 review), 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [code-review, oidc, redirect, jengo-agi, aspnet-core, reverse-proxy, defense-in-depth]
relevance_to_jengo: jengo-agi is Jengo's own orchestration host — its auth pipeline has already
  accumulated several independent, stacked fixes (task 459, 869ejxa11, 869eh4k39) around the same
  IIS reverse-proxy prefix problem. A reviewer tracing only the code touched by the current diff,
  without re-deriving what a downstream handler does to that same value, can approve a fix that
  never actually changes production behavior — or, worse, miss that a real fix is redundant with
  something already shipped, masking the true remaining root cause.
---

# Review a redirect-target fix against ALL downstream normalizers, not just the raw challenge value

## Core Claims

1. A CHANGES REQUESTED diagnosis that traces a URL-construction bug to one specific literal
   (e.g. `redirectUri = "/jengo-agi"`, missing a trailing slash) is a claim about what value
   ultimately reaches the browser — not just about what that one line currently contains. If
   any handler downstream of that line post-processes the value before it's sent, the diagnosis
   is unverified until that handler's logic is traced too.
2. `OpenIdConnectOptions.Events.OnTicketReceived` fires AFTER the initial challenge redirect,
   at the point the identity provider calls back — and can silently rewrite
   `ctx.Properties.RedirectUri` before ASP.NET Core issues the final post-login redirect. A
   fix that only touches the earlier `ChallengeAsync(..., new AuthenticationProperties {
   RedirectUri = ... })` call site can be entirely absorbed (made a no-op) by this later
   handler, without either being labeled a duplicate or interacting badly.
3. Static tracing is not always sufficient to be confident here — string-normalization logic
   (`Equals`/`StartsWith`/`Substring` chains) is exactly the kind of code that's easy to
   mis-read by eye. Mirror it in a throwaway script (Python is fine — the algorithm is
   provider-agnostic string logic) and run both the pre-fix and post-fix input through it side
   by side before concluding whether a fix changes anything.

## Key Concepts

- **Defense-in-depth redundancy vs. dead fix:** two independent code paths can both "fix" the
  same symptom. This is not itself a bug — leaving both in place is harmless — but a reviewer
  who doesn't notice the redundancy can mis-attribute WHY the symptom is (or isn't) actually
  resolved in production, which matters for diagnosing anything that's still genuinely broken.
- **Synthetic-URL-resolution test vs. live round-trip test:** a Playwright `new URL(a, b)` call
  proves what a browser DOES with two literal strings — it says nothing about whether `b` is
  actually the string the browser's address bar holds after a real OIDC round trip. A reviewer
  comment that says "verified live with a real browser engine" can mean either of these; read
  closely which one actually happened before trusting the underlying diagnosis, not just the
  practical, on-the-diff fix.

## Architecture / Mechanism (this repo, jengo-agi's own auth pipeline)

jengo-agi is reverse-proxied by IIS under a path prefix (`/jengo-agi/`).
Three independent, timeline-stacked fixes all touch the same underlying "what does the browser
land on after auth" problem:

1. **Task 459 / PR #90** — `OnTicketReceived` normalizes `ctx.Properties.RedirectUri` to always
   be prefix-rooted AND always end in `/jengo-agi/` (trailing slash), whenever the stashed
   `ViaProxyItemKey` proxy-detection flag is true — REGARDLESS of what the input RedirectUri
   was (`/jengo-agi`, `/jengo-agi/`, `/`, empty, or any sub-path). Verified by mirroring the
   exact `Equals`/`StartsWith`/`Substring` logic in Python and feeding it every input variant —
   `/jengo-agi` and `/jengo-agi/` both normalize to the identical `/jengo-agi/` output.
2. **Task 869ejxa11** — fixed `ViaProxyItemKey` itself being computed from an already-stripped
   header (`UseForwardedHeaders()` removes `X-Forwarded-*` before later middleware can read it
   directly), which had made task 459's own bypass-detection and `OnTicketReceived` guard
   silently `false` in production the whole time task 459 thought it was fixed.
3. **Task 869eh4k39 / PR #102 round 3** — a fresh CHANGES REQUESTED review diagnosed the SAME
   symptom class (post-login landing without a trailing slash breaks new relative nav links)
   by reading only the earlier challenge-redirect line (`Program.cs` ~line 449,
   `redirectUri = "/jengo-agi"` → `"/jengo-agi/"`) — the exact line task 459's `OnTicketReceived`
   handler downstream already normalizes unconditionally. Given `ViaProxyItemKey` is correctly
   computed today (869ejxa11 already shipped), round 3's fix is very likely a no-op given
   `OnTicketReceived`'s pre-existing behavior — not wrong, not harmful, just probably not the
   thing that actually explains why the original bug did or didn't reproduce.

## Implications for Jengo

- When reviewing (or writing) a fix to a redirect/URL-construction bug in an ASP.NET Core OIDC
  pipeline, grep the SAME options block for `OnTicketReceived`/`OnRedirectToIdentityProvider`/
  any other `Events.On*` handler that touches `Properties.RedirectUri` or the final redirect
  target, before accepting a diagnosis anchored to one earlier call site.
- Don't block a PR over finding this kind of redundancy — the fix under review here was
  harmless, matched the reviewer's own literal suggested one-liner, and the PR's actual
  Done-when (live Test Results page + API under the proxy prefix, real a client platform result
  end-to-end) was independently, freshly verified true regardless. Note the redundancy finding
  in the merge comment as context, don't gate merge on it.
- This is a genuinely new variant of the existing `STRIPPED-HEADER FIX SCOPED TO ONE CALL SITE
  CHECK` review pattern (jengowork-iam-login-redirect-459-pr90-round2-feedback.md) — that one
  is about a fix not being applied to EVERY call site with the SAME bug; this one is about two
  DIFFERENT call sites (one earlier, one later in the pipeline) both claiming to fix the SAME
  symptom, where the later one silently absorbs the earlier one's effect.

## Connections to Existing Knowledge

- [[jengoagi-iam-login-redirect-459-pr90-round2-feedback]] — the `OnTicketReceived` handler
  this doc traces was ITSELF the fix for a near-identical class of bug (stripped-header
  false-negative silently no-opping the same handler).
- [[jengoagi-forwardedheaders-loopback-869ejxa11]] — the fix that made
  `ViaProxyItemKey` (and therefore `OnTicketReceived`'s guard) actually fire correctly in
  production; without it, this whole normalizer would have been dead code too.

## Actionable Takeaways

- Before diagnosing (or re-diagnosing) a redirect/URL bug as "missing X at line Y," trace every
  handler between that line and the actual browser response, not just the literal the task/PR
  comment points at.
- Mirror string-normalization logic in a quick script rather than trusting an eyeball trace when
  the stakes of being wrong include either blocking a correct PR or approving a fix that changes
  nothing.
