---
id: seo-god-websearch-package-no-paa-field-llm-grounded-fallback
tags: [seo-god, dotnet, websearch, ai-design-decision]
domain: seo-god
---
# seo-god's WebSearch package has no "People Also Ask" field — ground PAA generation in real SERP/Reddit context instead

## The gap

`SEOGod.Services` depends on the `Hazina.Tools.Services.WebSearch` NuGet package (v1.0.5,
namespaces `WebSearch` / `WebSearch.Core` / `WebSearch.Providers`) for all SERP access —
`CompetitorMonitoringService` already uses it (`SearchService.SearchAsync(query, options, ct)`).
Its `SearchResult` model only exposes `Title`, `Url`, `Snippet`, `Source`, `Rank`, `Metadata`,
`FetchedAt` — **no PAA ("People Also Ask") field at all**. `ProviderType` even lists `SerpApi`
as an enum value, but no provider implementation for it exists in `WebSearch.Providers` (only
Google/Bing/DuckDuckGo scraping providers ship). There is no built-in way to pull Google's PAA
panel through this abstraction, and scraping it directly (bypassing the package) is fragile and
captcha-prone.

`Program.cs` already registers `AddWebSearch` with `ProviderType.DuckDuckGo` (no API key needed)
— that's the only provider actually wired in this codebase as of 2026-08.

## The design decision (task 570, Supporting Content Planner)

When a task needs PAA-style demand data and the description explicitly says "decide in
implementation, key via vault/config" for the search provider dependency, and no paid
SerpApi/DataForSEO key exists in vault, the reasonable in-scope choice is:

1. **SERP** → the existing `WebSearch`/DuckDuckGo registration (free, already wired).
2. **Reddit** → hit `https://www.reddit.com/search.json?q=...` directly (Reddit's own public
   JSON search API — free, no key, needs a descriptive `User-Agent` header or it 429s).
3. **PAA** → cannot be scraped through this package. Instead, run ONE LLM pass (reusing the
   `gpt-4o-mini` + `OpenAIRetryPipeline` pattern already established in `FAQGeneratorService`)
   that is given the *real* SERP titles + Reddit thread titles just gathered for this run as
   context, and asked to generate PAA-style questions **grounded in that context** — not
   free-floating fabricated questions. The same LLM call also dedupes/rewrites/scores every
   candidate (SERP + Reddit + PAA) together in one pass.

This keeps every candidate traceable to either a real external source (SERP/Reddit, with a
`SourceUrl`) or an LLM pass that was fed real external context (PAA, no fabricated ungrounded
content) — never a bare "make up some PAA questions" prompt with no grounding.

## Graceful degradation follows from this naturally

Because PAA generation depends on SERP/Reddit context, if BOTH of those fail (search blocked,
no results), there's nothing to ground PAA in — it's skipped too, and the whole run reports
failed rather than fabricating unrelated content. Each of the three sources is gathered in its
own try/catch so one failing (blocked SERP, Reddit down, missing `OpenAI:ApiKey`) doesn't take
down the others — the run just reports `SourcesSucceeded`/`SourcesFailed` for a partial result.
This satisfies acceptance criteria phrased like "candidates from at least 2 of 3 source types"
even when the paid/complex source (PAA) is the one most likely to degrade.

## Reuse for future tasks

Any future seo-god task that wants Google-native features (PAA panel, related searches,
featured snippets, knowledge panel) will hit the exact same gap — `WebSearch`'s abstraction is
organic-results-only. Either add a real SerpApi/DataForSEO provider (needs a paid key + new
`ISearchProvider` implementation, out of scope for a single-task PR) or use this
grounded-LLM-generation pattern again.

## Related

- Task description referenced "jengo task 869d7xtkg (FreeWebSearchProvider)" as a dependency
  pointer — that ID does not resolve on the current JengoWork taskmanager API (`GET
  /api/v2/task/869d7xtkg` returns the frontend's SPA fallback HTML, not a 404 JSON, because it
  looks like an old pre-migration ClickUp-style ID). Don't assume every task-ID cross-reference
  in an older task description is resolvable on the current tracker — verify before citing it.
- [[github-actions-billing-failure-signature]] — also hit on this same PR (seo-god repo, 4th
  occurrence, unrelated to this pattern but discovered in the same session).
