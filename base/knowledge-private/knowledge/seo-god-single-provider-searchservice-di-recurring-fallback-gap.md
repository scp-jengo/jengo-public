---
title: SEO God's shared WebSearch DI registration keeps producing single-provider (DuckDuckGo-only) call sites
source: task 1095, owner/seo-god, PR #792
type: pattern
date_integrated: 2026-08-31
tags: [seo-god, websearch, duckduckgo, fallback, dependency-injection, recurring-bug-class]
relevance_to_jengo: fourth confirmed instance of the same root cause in one repo; the fix keeps landing per-consumer instead of at the shared registration, so the class of bug keeps reappearing
---

# SEO God's shared WebSearch DI registration keeps producing single-provider (DuckDuckGo-only) call sites

## Core Claims

1. `backend/SEOGod.API/Program.cs` registers `Hazina.Tools.Services.WebSearch`'s `SearchService`
   via `builder.Services.AddWebSearch(opts => opts.DefaultProvider = ProviderType.DuckDuckGo)` —
   a single, DI-injectable `SearchService` hardcoded to DuckDuckGo only, with a comment noting
   "Google/Bing require API keys" (false — the library ships `BingSearchProvider` and
   `GoogleSearchProvider` as scraping-based, no API key required, confirmed in PR #748's body).
2. DuckDuckGo HTML scraping is CAPTCHA/anti-bot-blocked from the production host (confirmed via
   direct curl, not intermittent) — so ANY code path that resolves the DI-injected `SearchService`
   directly has zero fallback and fails/degrades every time.
3. Three separate tasks have now each independently rediscovered and fixed this in one specific
   consumer class, without ever touching the shared `AddWebSearch` registration itself:
   - task 554 / PR #789 → `SearchDirectoryAdapter`, `DirectoryCitationService`
   - task 811 / PR #748 → `KeywordRankingService` (also gave `CompetitorAnalysisService` the
     fallback for free, since it calls through `KeywordRankingService.CheckSingleKeywordAsync`)
   - task 1095 / PR #792 → `ContentScorerController.Competitors`
4. As of this writing, **two more consumers still take the single DI-injected `SearchService`**
   and have NOT been fixed: `SEOGod.Services.SEO.CompetitorMonitoringService` and
   `SEOGod.Services.SEO.TopicResearchService` (both take `SearchService searchService` in their
   constructor). Filed as follow-up task 1096.

## Key Concepts

- **The established fallback pattern** (identical shape in all 3 fixed consumers): an injectable
  `IReadOnlyList<ISearchProvider>` constructor parameter, defaulting to
  `new ISearchProvider[] { new BingSearchProvider(), new GoogleSearchProvider(), new DuckDuckGoProvider() }`
  when not supplied (tests inject mocks). ASP.NET Core's controller/service activation resolves
  this fine even though nothing registers `IReadOnlyList<ISearchProvider>` in DI — an unresolvable
  optional-with-default parameter just falls through to the default value, exactly like existing
  `ISearchProvider?` optional params elsewhere in this repo.
- **Two behavioral flavors of "try all providers":**
  - *First-success-wins* (`KeywordRankingService.CheckSingleKeywordAsync`, and now
    `ContentScorerController.SearchCompetitorsAsync`): try providers in declared order, return the
    first that doesn't throw (even an empty/not-found result is a valid success, not a reason to
    try the next provider). Right shape when the caller wants ONE ranked list from ONE provider.
  - *Query-all-and-combine* (`SearchDirectoryAdapter.CheckAsync`): call every provider, union the
    results, only treat it as failed when every provider throws. Right shape when the caller is
    checking for the EXISTENCE of a match (a directory listing) rather than a single ranked list.
- **`AllSearchProvidersFailedException`** already exists in `SEOGod.Services` (defined alongside
  `KeywordRankingService`) and is directly reusable by any other consumer via `using SEOGod.Services;`
  — no need to invent a second exception type for the same condition.

## Architecture / Mechanism

`Program.cs`'s `AddWebSearch` call registers a working DI singleton, but every fix so far has
bypassed it entirely rather than changing it — each consumer just constructs its own
`new SearchService(provider)` per provider inside a loop, ignoring the DI-injected one. The
DI-registered single-provider `SearchService` is now effectively dead code for every FIXED
consumer, but still the ONLY thing the two unfixed consumers get.

## Implications for Jengo

When a future SEO God task touches ANY class that constructs a `WebSearch.SearchService` or takes
one via DI, grep `backend/SEOGod.Services` and `backend/SEOGod.API/Controllers` for
`SearchService` / `ISearchProvider` — chances are it's either (a) already fixed and can be used as
a copy-paste template, or (b) task 1096's remaining gap, worth mentioning even if out of scope for
the task at hand.

A genuine architectural cleanup would centralize this ONE fallback list as a DI singleton
(`builder.Services.AddSingleton<IReadOnlyList<ISearchProvider>>(new ISearchProvider[] {...})`) so
every future consumer gets the fallback automatically instead of each one needing its own optional
constructor parameter + default array — but that refactor wasn't in scope for task 1095 and no
task has proposed it yet. Worth surfacing if a 4th or 5th instance of this exact gap turns up.

## Connections to Existing Knowledge

- [[seo-god-buildagent-chromium-deploy-stuck-971-pr772-review]] — unrelated infra issue, same repo
- Directly supersedes the informal pattern in tasks 554/811; this doc is the first time the
  cross-task recurrence itself (not just one instance) is written down.

## Actionable Takeaways

- Don't treat a "DuckDuckGo blocked" symptom in SEO God as a one-off — check whether the specific
  consumer class already has the 3-provider fallback before assuming a code fix is even needed.
- When fixing a new instance, mirror `KeywordRankingService.CheckSingleKeywordAsync`'s
  first-success-wins shape unless the use case is existence-checking (then mirror
  `SearchDirectoryAdapter`'s query-all-and-combine shape instead).
- File a follow-up ClickUp task for any sibling consumer left unfixed — don't just leave it as a
  comment/promise (see task 1096).
