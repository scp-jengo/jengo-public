---
name: cloudflare-email-obfuscation-diff-noise-live-verification-4466
description: Cloudflare's automatic email-address obfuscation rewrites mailto: links and injects a decode script, producing false-positive diff noise when comparing a live page's HTML against its repo source
metadata:
  type: project
---

When verifying that a deployed page's live HTML actually matches its source-of-truth repo content
(the standard "read-back proving the action landed" verification step), a raw `diff` between the
two can show spurious differences even when the deploy is 100% correct — if the domain sits behind
Cloudflare with **Email Address Obfuscation** enabled (a default-on Cloudflare feature for HTML
responses, unrelated to any app/theme code).

**What it looks like:** every `mailto:...` link and any plain-text email address in the live HTML
gets rewritten to `/cdn-cgi/l/email-protection#<hex>` with a `<span class="__cf_email__"
data-cfemail="...">[email&#160;protected]</span>` payload, and Cloudflare injects one extra
`<script data-cfasync="false" src="/cdn-cgi/scripts/.../email-decode.min.js">` tag right before
whatever script tag follows the address on the page. None of this exists in the repo's own source
— it's applied by Cloudflare's edge on the fly to every response.

**Why:** confirmed 2026-09-30, task 4466 (`owner/rijschool-deluxe`, hosted under
`example.com/rijschooldeluxe/`, Cloudflare-proxied per
[[rijschool-deluxe-repo-live-drift-plus-cf-cache-4466]]). Diffing all 11 live pages (6 NL + 5 AR)
against the exact reviewed PR branch to independently verify a deploy claim, the *only* differences
on every single page were this obfuscation rewrite plus the injected decode script — the actual
content (including the reviewed fix itself: hidden language switch, AR noindex+redirect) was
byte-identical.

**How to apply:** when diffing a live page against a repo/PR branch to verify a deploy, don't treat
a hit on `cdn-cgi/l/email-protection`, `__cf_email__`, `data-cfemail`, or an injected
`email-decode.min.js` script tag as a real discrepancy — grep it out of the diff (or exclude those
lines) before judging whether the deploy actually matches. Conversely, don't assume *every* diff
line matching this pattern is automatically Cloudflare noise without checking — a genuinely broken
deploy could coincidentally touch the same area. If the domain's own DNS/proxy status is unknown,
a quick `cf-cache-status`/`cf-ray` response header check confirms it's Cloudflare-fronted before
relying on this pattern.

**Connections:** this is a different Cloudflare gotcha than the cache-staleness one already
documented in [[rijschool-deluxe-repo-live-drift-plus-cf-cache-4466]] and
[[a client project-cloudflare-frontend-cache-staleness-masks-shipped-fixes-979]] (those are about
*stale* content from edge caching; this one is about *live, correct* content being automatically
*rewritten* by a Cloudflare feature unrelated to caching) — both apply to the same
`example.com` domain and are easy to conflate.
