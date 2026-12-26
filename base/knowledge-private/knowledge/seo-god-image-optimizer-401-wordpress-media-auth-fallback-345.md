---
title: SEO God image optimizer 401'd on WordPress-hosted media — route internal fetches through the established WP-auth pattern, not a bare HttpClient
source: task 345 (JengoWork board 5), 2026-08-26
type: discovery
date_integrated: 2026-08-26
tags: [seo-god, http-client, wordpress-auth, code-reuse, debugging-methodology]
relevance_to_jengo: reusable architectural rule for SEO God's WordPress-integration code, plus a debugging-methodology lesson about not over-trusting a QA report's causal attribution
---

# SEO God image optimizer 401'd on WordPress-hosted media

## Core Claims

1. `ImageOptimizationService.LoadOriginalBytesAsync` (PR #639, merged 2026-08-05) fetched a
   `MediaAsset.WordPressUrl` with a bare, unauthenticated `HttpClient` from
   `IHttpClientFactory`. Live QA (2026-08-26) found both real test images failed optimization
   with a 401.
2. QA's own diagnosis text (that the service downloads the original from the app's own
   authenticated media URL without sending auth) turned out to be an imprecise causal
   attribution, not a literal trace. That endpoint was already public by design, and no code path in this
   service ever constructs or fetches that self-referential URL. QA was almost certainly
   correlating the app's own displayed thumbnail URL (`OriginalUrl` in the status DTO) with the
   401 error text, not reading the actual `HttpRequestException` source.
3. The real, architecturally-grounded fix: `WordPressService` already has an established,
   working pattern (`ConfigureHttpClient(website)`) that attaches Basic Auth (from
   `ApplicationPasswordEncrypted`) or a plugin API key (`X-SEO-God-API-Key`) to every other
   WordPress-bound request this codebase makes. `ImageOptimizationService`'s media-download path
   was the one place that didn't use it — plausible root cause: some customer WordPress sites
   (staging/password-protected, private-media plugins) gate their `wp-content/uploads` the same
   way they gate the REST API, and the unauthenticated fetch simply never had credentials to
   present.
4. Fix shipped: added `IWordPressService.DownloadMediaAsync(websiteId, url)` (reuses
   `ConfigureHttpClient`), and `LoadOriginalBytesAsync` now retries through it specifically when
   the first unauthenticated fetch returns 401 or 403 — the existing unauthenticated-success path
   (public WP sites, the common case) is untouched, so no existing test needed to change.

## Implications for Jengo

- **When a live prod bug report names an internal URL/endpoint as the culprit, verify the
  causal chain in code before designing the fix around it.** Grep for `[AllowAnonymous]`/auth
  attributes on the named endpoint, and check whether the reported code path can even reach that
  URL string. Here, trusting the report literally would have led to hardening an endpoint that
  was never actually the problem.
- **In a codebase with an established authenticated-HTTP-client pattern for a specific external
  system (here: `WordPressService.ConfigureHttpClient` for anything WordPress-bound), any NEW
  network call to that same external system should route through it, or at minimum fall back to
  it on auth failure — not roll a second, unauthenticated HttpClient path.** This is the general
  lesson: PR #639 added a raw `_httpClientFactory.CreateClient(...)` fetch for WordPress media
  when a working authenticated client for exactly that purpose already existed one class over.
- **`git blame`/`git log --oneline -- <file>` on the exact endpoint a bug report names is a
  cheap, high-value first move** — it told us in one command that `[AllowAnonymous]` was added
  in the SAME commit as the reported bug (ruling out "it used to be gated and got un-gated
  later") and that no follow-up commit had touched the file since (ruling out deploy drift —
  confirmed separately via the build-agent's `build-status.json` showing the deployed commit is
  a strict ancestor including PR #639).

## Connections to Existing Knowledge

- [[seo-god-github-cli-all-accounts-revoked-746]] — same-day recurrence of the host-wide GitHub
  CLI credential outage; this task hit it again and routed the same way (SSH push + `needs
  input` + `HUMAN_ONLY:`).

## Actionable Takeaways

- If another SEO God task needs to add a new network call to a customer's WordPress site
  (media, files, anything not already covered by an existing `IWordPressService` method), extend
  `IWordPressService` rather than instantiating a fresh unauthenticated `HttpClient` — mirrors
  what this fix did for media downloads specifically.
- Confirmed (again) 2026-08-26: the host's `gh` CLI credentials were still invalid; SSH push still worked.
