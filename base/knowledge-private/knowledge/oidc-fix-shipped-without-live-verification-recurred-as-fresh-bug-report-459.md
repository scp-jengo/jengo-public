---
title: A redirect fix whose own progress notes admit "never verified live" is not closed — it recurred as a fresh bug report three weeks later
source: JengoWork task 459 (iam-system / jengo-agi), refinement session
type: pattern
date_integrated: 2026-08-17
tags: [oidc, iis, reverse-proxy, verification-gap, iam-system, jengo-agi, refinement]
relevance_to_jengo: any bug-fix PR whose own AGENT_PROGRESS.md/notes explicitly say the fix was not confirmed with a real end-to-end round trip — the caveat is a prediction, not a formality
---

# A redirect fix that admits "never verified live" recurred as a fresh bug report

## Core Claims

1. Both prior fixes for the IAM→jengo-agi post-login redirect bug ([[oidc-post-login-redirect-prefix-normalization-via-onticketreceived]], [[login-page-shared-post-login-helper-silently-bypassed-call-site]], PRs #55/#79/#82, merged late July) shipped with an explicit written caveat that neither had been confirmed with a real browser login — PR #55's own `AGENT_PROGRESS.md` says "this session had no IAM test credentials to drive a real login round-trip." That caveat was not defensive boilerplate: task 459, filed roughly 2.5 weeks later, is a plain-language report of exactly the symptom those PRs were supposed to have eliminated.
2. A merged, code-reviewed, "fixed" bug with a documented verification gap should be treated as **provisionally** fixed, not closed. When a fresh bug report arrives describing the same symptom, the first move is not to re-diagnose from scratch — it's to check whether the earlier fix's own stated verification gap is the explanation.
3. This session's codebase read found a further, previously-undocumented gap in the same surface: a second domain is registered as a valid OIDC redirect URI, but its reverse-proxy configuration had never been examined. The two prior fixes were diagnosed and verified (as much as they were verified at all) entirely against the first domain's proxy rules — if the second domain is a live login path in practice, the `OnTicketReceived` normalizer's assumptions about `X-Forwarded-Host` and prefix-stripping may not hold there at all, because nobody has looked at how (or whether) that domain's reverse proxy is even configured.

## Key Concepts

- **Provisional-fix flag**: a PR/commit whose own progress notes name a verification method that was *not* actually performed (real login vs. code-level test only) should propagate that flag forward — into the knowledge doc, and into how any *later* bug report with the same symptom is triaged. A generic "already fixed, must be a duplicate" reflex is wrong here; the flag itself predicts recurrence is possible.
- **Domain-scoped reverse-proxy verification**: a fix diagnosed and proxy-config-verified against one publicly-registered redirect domain does not transfer to a second registered domain on a different host/server without independent verification of that host's own rewrite rules.

## Implications for Jengo

- When refining or reviewing a bug report that maps to a previously "fixed" ticket, check the fix's own PR/progress notes for an explicit unverified-live caveat before assuming duplicate/stale. If the caveat exists, name it plainly in the new ticket's Problem section rather than treating the report as unexplained.
- A Done-when for this class of ticket should require a **live** login round trip as the closing verification step, not a code diff read — this is the second time in this exact bug's history that a code-level "looks right" review missed a live-only failure mode.
- Before assuming a fix that's proxy-config-dependent (IIS ARR prefix-stripping, `X-Forwarded-Host` handling) applies identically across every registered redirect domain for the same OAuth client, check that each domain's own reverse-proxy config was actually read — a redirect URI being *registered* in the OAuth client's config does not mean its hosting environment has been verified at all.

## Connections to Existing Knowledge

- [[oidc-post-login-redirect-prefix-normalization-via-onticketreceived]] — the jengo-agi-side fix (`OnTicketReceived` normalizer) whose progress notes contain the unverified-live caveat this doc is about.
- [[login-page-shared-post-login-helper-silently-bypassed-call-site]] — the IAM-side fix (admin-ui `returnUrl` handling) from the same end-to-end flow, same caveat risk.

## Actionable Takeaways

- Grep a "this is a duplicate, already fixed" candidate's own PR/progress notes for phrases like "not verified", "no test credentials", "unable to confirm live" before closing a fresh report as stale — treat the phrase as a recurrence prediction.
- When a fix depends on reverse-proxy behavior and the underlying OAuth/OIDC client is registered against multiple public domains, verify (or explicitly flag as unverified) each domain's proxy config independently — don't generalize from the one domain that was actually tested.
