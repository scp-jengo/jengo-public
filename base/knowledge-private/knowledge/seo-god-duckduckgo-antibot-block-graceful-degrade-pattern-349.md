---
title: SEO God's DuckDuckGo SERP provider is anti-bot-blocked from server IPs — endpoints must degrade gracefully, not 500
source: task 349 (JengoWork board 5, SEO God), 2026-08-26
type: discovery
date_integrated: 2026-08-26
tags: [seo-god, duckduckgo, websearch, anti-bot, graceful-degradation, dotnet]
relevance_to_jengo: any SEO God (or Hazina.Tools.Services.WebSearch consumer) feature that calls SearchService/DuckDuckGoProvider directly from a server/datacenter IP will hit this identical failure
---

# DuckDuckGo HTML-scrape SERP provider is blocked from this host's/prod's IP range

## Core Claims

1. `Hazina.Tools.Services.WebSearch`'s default (no-API-key) provider,
   `WebSearch.Providers.DuckDuckGoProvider`, scrapes `https://html.duckduckgo.com/html/`. From
   this orchestration host (and, per QA, from SEO God's production server too), DuckDuckGo
   returns HTTP 202 with an anti-bot "anomaly" challenge page (an image-tile CAPTCHA) instead of
   real search results — confirmed live via `curl -A "Mozilla/5.0 ..." "https://html.duckduckgo.com/html/?q=..."`,
   0 `div.result`/`div.web-result` matches in the response body.
2. This is a **persistent environmental condition** (server/datacenter IPs get anti-bot-flagged),
   not a transient rate-limit or a code bug — QA reproduced it 100% of the time across 2 different
   keywords on ClickUp tasks 349/320, and this session's own fresh, unrelated curl test reproduced
   the identical anomaly-challenge page on the first attempt.
3. The codebase already has an established fix pattern for exactly this failure mode:
   `SearchDirectoryAdapter` (task 554, `backend/SEOGod.Services/DirectoryCitation/
   SearchDirectoryAdapter.cs`) catches any exception from the search call and returns a
   `DirectoryCheckStatus.CheckFailed` result with an error message — "never a fake NotFound" is
   the doc comment's own framing. This is the graceful-degrade template every other DuckDuckGo
   consumer should follow.
4. `ContentScorerController.Competitors` (`/api/content-scorer/competitors`) did NOT follow that
   pattern before this fix — its catch block returned a bare `StatusCode(500, ...)`, which the
   WordPress plugin's JS surfaced as a hard, repeatedly-clickable-but-always-failing error, even
   though the rest of the sidebar (score, checklist, AI suggestions) never touches the SERP
   provider and works fine.
5. At least two OTHER call sites in this codebase use the same unguarded DuckDuckGo provider and
   were NOT touched by this fix (out of scope — no bug report named them, flagged as a candidate
   follow-up only): `KeywordRankingService.CheckSingleKeywordAsync` and
   `CompetitorMonitoringService`. Both currently let an unhandled exception propagate (in
   `KeywordRankingService`'s case, caught one level up per-keyword and logged as a warning — not
   user-visible, lower urgency; `CompetitorMonitoringService` not audited in this session).

## Implications for Jengo

- Any NEW SEO God feature that calls `SearchService`/`DuckDuckGoProvider` directly for
  synchronous, user-facing results (not a background job where a logged warning is enough) MUST
  wrap the call and degrade gracefully — return a normal 200 response with an
  `Unavailable`/`Message`-shaped flag, not a 500 — mirroring `SearchDirectoryAdapter`'s
  `CheckFailed` pattern. Don't assume DuckDuckGo scraping will ever reliably succeed from this
  production host; design the UI for the "provider unavailable" state as a first-class outcome,
  not an edge case.
- If a future task reports the *identical* symptom (a 500/error toast) on `KeywordRankingService`
  or `CompetitorMonitoringService`, this is the known root cause and known fix shape — don't
  re-diagnose from scratch.
- This is NOT fixable by "trying harder" (retries, different headers) — the block is IP-reputation
  based. A real fix for the underlying SERP-fetch unreliability (a paid provider, a residential
  proxy) is out of scope for any single bug-fix task and would need an explicit product decision.

## Connections to Existing Knowledge

- Task 554 (`SearchDirectoryAdapter`) is the precedent this fix explicitly mirrors — same
  provider, same failure mode, same "never crash, always return a real status" design choice.
- `jengo-knowledge-private/knowledge/seo-god-github-cli-all-accounts-revoked-746.md` — the OTHER
  finding from this same session (unrelated bug, same task), a GitHub-auth workaround; no
  functional connection, noted only because both landed in task 349.

## Actionable Takeaways

- Fixed in this session: `ContentScorerController.Competitors` now returns
  `200 { unavailable: true, message }` on SERP failure; `content-scorer.js` renders a friendly
  "temporarily unavailable" state instead of an error. PR #708 (owner/seo-god).
- Follow-up candidate (not filed as a separate ClickUp task — no bug report named these; flag if
  one comes in): apply the same graceful-degrade wrapper to
  `KeywordRankingService.CheckSingleKeywordAsync` and `CompetitorMonitoringService` if/when a
  report surfaces a user-visible failure from either.
- **Do NOT "fix" this class of bug by adding a Bing/Google fallback provider without first
  checking [[hazina-websearch-bing-google-providers-brotli-gzip-decompression-bug]].** Tried
  exactly that in this session (multi-provider try-next-on-failure, mirroring
  `BrokenLinkCrawlerService`'s established pattern) and it looked correct — compiled, tests
  passed, matched precedent — but a live repro proved Bing/Google both silently return 0 real
  results regardless of blocking, due to an unrelated decompression bug in the shared package.
  Reverted before shipping. The graceful-degrade-to-Unavailable fix (single provider) is the
  correct scope for a symptom fix; a real multi-provider fallback isn't actually available until
  that separate bug is fixed upstream in `hazina`.
