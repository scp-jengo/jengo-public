---
title: SEO God — typed-HttpClient BaseAddress-pin bug recurs across every per-account/per-site publisher, not just WordPressService
source: task 324 (SEO God, multilingual support QA follow-up), PR #838
type: pattern
date_integrated: 2026-09-03
tags: [seo-god, dotnet, httpclient, dependency-injection, background-jobs, review-checklist]
relevance_to_jengo: whenever reviewing a fix to a shared typed HttpClient's BaseAddress in seo-god, grep sibling per-account publishers for the same unguarded pattern before approving as "fixed"
---

# SEO God — typed-HttpClient BaseAddress-pin bug recurs across every per-account/per-site publisher

## Core Claims

1. `AddHttpClient<TInterface, TImpl>()` gives each DI resolution of `TImpl` a fresh `HttpClient`,
   but within ONE resolution's lifetime `HttpClient.BaseAddress` can only be set once — a second
   `set` after the client has sent its first request throws
   `InvalidOperationException: "This instance has already started one or more requests..."`.
   Any service that (a) is registered as a typed client, (b) is resolved once per scope, and
   (c) is called in a loop across multiple different "accounts"/"sites" within that one scope,
   is exposed to this the moment two different targets appear in the same scope's lifetime.
2. `WordPressService.ConfigureHttpClient` had exactly this bug until PR #838 (task 324): it only
   set `BaseAddress` `if (_httpClient.BaseAddress == null)`, so a second website silently reused
   the first website's host — no exception, just requests going to the wrong site (confirmed via
   QA: `GET /api/websites/{id}/languages` returned `[]` because the languages-proxy request never
   reached the intended WordPress URL). Fixed by injecting `IHttpClientFactory`, registering a
   named `wordpress-per-site` client mirroring the typed client's own config, and swapping to a
   fresh client instance whenever the target base address changes instead of mutating the one
   already in use.
3. The SAME pattern, in a DIFFERENT but structurally identical form, existed in a sibling publisher's
   `ConfigureClient` (a newsletter publisher; a follow-up task covered the fix): it already
   DETECTS the mismatch (`_httpClient.BaseAddress == null || ...ToString() != baseAddress`) but
   then unconditionally does `_httpClient.BaseAddress = new Uri(baseAddress)` with no swap/guard —
   this THROWS rather than silently misrouting, but the practical effect is just as broken: the
   exception is caught by `MultiChannelPublisher.PublishOneWithRetryAsync`'s generic
   `catch (Exception ex)`, retried 3x (always failing identically, since nothing about the
   client's state changes between retries), and recorded as a failed `ChannelPublishAttempt` —
   silent from the job's perspective, but distribution would fail for any account whose
   server prefix differs from the first one processed in that job run.
4. `AutoPublishScheduledPostsJob.ProcessAsync` is the real-world trigger for BOTH bugs at once:
   it creates ONE scope, resolves `IWordPressService` and `IMultiChannelPublisher` ONCE, then
   loops `PublishPostAsync` over `postsToPublish` which explicitly spans MULTIPLE websites
   (`.GroupBy(p => p.WebsiteId)`). Any background job with this shape — one scope, one shared
   per-target-configurable client, a loop over multiple distinct targets — is the shape to check.
5. Sibling typed clients that do NOT have this bug: `LinkedInPublisher` and `XPublisher` both use
   a `if (_httpClient.BaseAddress == null)` guard too, but their base address is a HARDCODED
   CONSTANT (`LinkedInApiBase`, `XApiBase`) — the same host for every account, so the guard is
   correct there. The distinguishing question when auditing a new/changed `ConfigureClient`-shaped
   method: does the base address vary per record (website, account, tenant), or is it a fixed
   vendor API host? Only the former is at risk.

## Key Concepts

- **Typed HttpClient BaseAddress pin**: `HttpClient.BaseAddress`/`Timeout`/
  `MaxResponseContentBufferSize` are guarded by `CheckDisposedOrStarted()` internally — settable
  only before the client's first request. This is a .NET framework behavior, not a bug in any one
  service; it becomes a bug only when application code assumes it can freely repoint a shared
  client's target.
- **Detect-but-don't-fix variant**: some code already has the mismatch CHECK (comparing current
  vs. desired base address as strings) but stops short of actually handling the mismatch —
  looking "more careful" than the null-only guard while still being just as broken at runtime,
  the failure mode is just an exception instead of silent misrouting.
- **Per-site client swap fix**: inject `IHttpClientFactory` alongside the typed client, register
  a second NAMED client with identical `ConfigureHttpClient`/`ConfigurePrimaryHttpMessageHandler`
  config in `Program.cs`, and swap `_httpClient = factory.CreateClient(name)` (then set its
  BaseAddress fresh) whenever the target changes — this is now the established pattern in this
  codebase (`WordPressService.PerSiteClientName = "wordpress-per-site"`) to copy for any sibling.

## Key Relations

- Background job with one scope + loop over multiple distinct targets → shared typed client with
  variable base address → BaseAddress-pin bug, either silent (null-only guard) or throwing
  (detect-but-don't-fix guard).
- Fixing ONE instance of this bug class (WordPressService) does not fix sibling instances
  (a newsletter publisher) reachable from the SAME background job — this is the
  SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG check applied to a bug CLASS across unrelated feature
  areas, not just the same endpoint from two frontend components.

## Implications for Jengo

- Whenever reviewing a PR that fixes a typed-HttpClient BaseAddress bug in seo-god (or any repo
  using this `AddHttpClient<T>()` pattern), grep the whole backend for
  `\.BaseAddress ==` / `\.BaseAddress !=` and check EVERY hit's `ConfigureClient`-shaped method:
  is the base address a per-record variable, and if so, does it actually handle a mismatch (swap
  client) or just detect-and-still-mutate (still broken, just throws instead of misrouting)?
- This is out of scope for task 324 itself (multilingual support has nothing to do with
  newsletter distribution) — filed as a separate follow-up task rather than
  blocking PR #838's merge, per the ORTHOGONAL-DEFERRED-DECISION / MODULAR-CHECKER-SHARED-FIELD
  proportionality precedent: a real, valuable, but genuinely unrelated finding should not block
  an already-correct, fully-tested, in-scope PR.
- Any FUTURE per-account publisher added to `SEOGod.Services/Distribution/` (a "Step N — new
  channel" style PR) should be checked against this same question during review: is its base
  address vendor-fixed (safe) or per-account (needs the per-site-client-swap pattern from day one)?

## Connections to Existing Knowledge

- `seo-god-audit-checker-category-collision-and-httpclientfactory-pattern.md` — a different
  seo-god `IHttpClientFactory` convention (audit checkers use `.CreateClient()` per call, no
  BaseAddress pinning at all since they don't hold a typed client) — worth contrasting: that
  pattern structurally avoids this bug class entirely by never caching a client across calls,
  which is arguably the more robust default for any future per-target HTTP consumer here.

## Actionable Takeaways

- `grep -rn "BaseAddress ==" --include=*.cs backend/` before approving any BaseAddress-pin fix,
  to check for un-fixed siblings of the same bug class.
- A follow-up task covers the sibling publisher fix (same per-site client swap pattern).
