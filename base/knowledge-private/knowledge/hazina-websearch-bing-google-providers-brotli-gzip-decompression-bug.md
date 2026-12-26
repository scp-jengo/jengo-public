---
title: Hazina.Tools.Services.WebSearch's Bing/Google providers never decompress the response body — always return 0 parsed results
source: task 349 (JengoWork board 5, SEO God), 2026-08-26, discovered while investigating a fix
type: discovery
date_integrated: 2026-08-26
tags: [hazina, websearch, bing, google, http, brotli, gzip, dotnet, bug]
relevance_to_jengo: every consumer of BingSearchProvider/GoogleSearchProvider in the shared Hazina.Tools.Services.WebSearch package silently gets zero results — not a blocking/anti-bot issue, a real decompression bug
---

# BingSearchProvider/GoogleSearchProvider request compression but never decompress the response

## Core Claims

1. `WebSearch.Providers.BingSearchProvider.FetchSearchPageAsync` and
   `GoogleSearchProvider.FetchSearchPageAsync` (`hazina` repo,
   `src/Tools/Services/WebSearch/WebSearch.Providers/{Bing,Google}SearchProvider.cs`) both
   explicitly set `request.Headers.Add("Accept-Encoding", "gzip, deflate, br")` on the outgoing
   `HttpRequestMessage`, then read the response with a bare
   `await response.Content.ReadAsStringAsync(cancellationToken)`.
2. Both providers use a plain `private static readonly HttpClient _httpClient = new();` — no
   `HttpClientHandler.AutomaticDecompression` is ever configured. .NET's `HttpClient` does **not**
   auto-decompress based on the response's `Content-Encoding` header unless
   `AutomaticDecompression` is explicitly set on the handler (it defaults to
   `DecompressionMethods.None`).
3. Real search engines honor the requested `Accept-Encoding` and compress the response — confirmed
   live: `curl` with the identical headers these providers send got back
   `Content-Encoding: br` (Brotli) from `www.bing.com/search`. `ReadAsStringAsync()` on that raw
   compressed byte stream produces garbage/mojibake, not HTML — AngleSharp then finds 0 matching
   `li.b_algo`/`div.g` elements, silently, no exception.
4. **Confirmed empirically, not just by code inspection:** a throwaway console app
   (`<ProjectReference>`-free, just the `Hazina.Tools.Services.WebSearch` NuGet package,
   `net10.0`) calling the real `BingSearchProvider`/`GoogleSearchProvider`/`DuckDuckGoProvider`
   classes live against `"best used cars amsterdam"` returned `Bing: 0 results`,
   `Google: 0 results`, `DuckDuckGo: 0 results` — even though a bare `curl` of the *same* Bing URL
   **without** an `Accept-Encoding` header (so the server sends plain-text HTML) returned 10 real
   `class="b_algo"` result elements from this exact host/IP. Bing is genuinely NOT anti-bot-blocking
   this host — the provider code itself is what's broken.
5. `DuckDuckGoProvider` does NOT set `Accept-Encoding` at all — so it's unaffected by this specific
   bug (its 0-results failure mode is the separate, real anti-bot-anomaly-page block documented in
   [[seo-god-duckduckgo-antibot-block-graceful-degrade-pattern-349]]).

## Implications for Jengo

- **This is a distinct, real bug from the DuckDuckGo anti-bot block** — don't conflate the two.
  DuckDuckGo is blocked (server returns a challenge page); Bing/Google are reachable and return
  real results, but the .NET client code discards them by failing to decompress.
- Every existing consumer of `BingSearchProvider`/`GoogleSearchProvider` in this codebase is
  affected and has been getting silent zero-result responses from these two providers this whole
  time, regardless of anti-bot status: `BrokenLinkCrawlerService.DiscoverViaSearchEnginesAsync`'s
  "3-provider fallback" (task 726/pre-existing) is effectively only ever running on DuckDuckGo in
  practice (which is itself blocked in production) — meaning that fallback has likely never
  actually discovered a URL via search in production. Same for anywhere else in `seo-god` or other
  Hazina-package consumers that construct `new BingSearchProvider()`/`new GoogleSearchProvider()`
  directly.
- **Do NOT treat "add Bing/Google as a fallback provider" as a real fix for a DuckDuckGo-blocked
  symptom until this is fixed** — it looks like a fix (compiles, doesn't throw, matches the
  established in-repo pattern) but silently delivers zero additional real results. Confirmed this
  the hard way in this session: built exactly this fallback into `ContentScorerController`,
  verified via a live repro that Bing/Google both come back empty, and reverted the change before
  shipping to avoid a fix that looks more capable than it actually is.
- The actual fix belongs in the `hazina` repo (a shared NuGet package,
  `Hazina.Tools.Services.WebSearch` v1.0.5+): either configure
  `new HttpClientHandler { AutomaticDecompression = DecompressionMethods.All }` and construct
  `HttpClient` from that handler, or stop requesting `Accept-Encoding: gzip, deflate, br` if
  decompression won't be handled. This needs a new package version published and every consumer
  (including `seo-god`) to bump its `PackageReference` before it takes effect — out of scope for a
  single-repo bug-fix task; flagged here as a real, well-evidenced, ready-to-fix defect rather than
  filed as a ClickUp task (board/list ID for a Hazina Framework backlog wasn't readily resolvable
  from this session — a human or a future session with board access should file it).

## Connections to Existing Knowledge

- [[seo-god-duckduckgo-antibot-block-graceful-degrade-pattern-349]] — the actual task 349 fix;
  this decompression bug is a sibling discovery from investigating whether to extend that fix with
  a Bing/Google fallback.
- `directory-citation-manager-554-search-egress-fix` (task 554) — `SearchDirectoryAdapter`'s own
  fallback-provider construction would hit this identical bug if it ever uses Bing/Google (worth a
  follow-up check whenever that code is next touched).

## Actionable Takeaways

- Reproduction recipe for any future session that needs to re-verify or fix this: a throwaway
  `net10.0` console project referencing only `Hazina.Tools.Services.WebSearch` 1.0.5+, calling
  `BingSearchProvider().SearchAsync("<any query>")` live — 0 results with the bug present, real
  results once `AutomaticDecompression` is configured.
- When the `hazina` repo's `WebSearch.Providers` package is next touched for any reason, fix this
  alongside — it's a one-line `HttpClientHandler` change per provider class, cheap once someone is
  already in that file for something else.
