# SEO God's DuckDuckGo search provider is CAPTCHA-blocked in production (task 320)

## Context
Task 320 (JengoWork board 5, SEO God) asked for manual QA of the content-scorer Gutenberg
sidebar (PR #455). The `/api/content-scorer/analyze` endpoint verified fine live (200, 0-100
score, 16-factor breakdown), but `/api/content-scorer/competitors` returned HTTP 500
("Failed to fetch competitor data") consistently in production.

## Root cause
`ContentScorerController.Competitors()` calls `SearchService.SearchAsync()` from the
`Hazina.Tools.Services.WebSearch` NuGet package (source: `hazina` repo,
`src/Tools/Services/WebSearch/WebSearch.Providers/DuckDuckGoProvider.cs`). Its default
provider (`ProviderType.DuckDuckGo`, chosen because it needs no API key) scrapes
`https://html.duckduckgo.com/html/`. A direct curl of that endpoint today returned HTTP 202
with an anti-bot anomaly-detection page ("Unfortunately, bots use DuckDuckGo too. Select all
squares containing a duck.") instead of search results — not an HTTP error, so
`response.IsSuccessStatusCode` is true and the provider's `SearchAsync` proceeds to parse the
challenge HTML, finds zero `div.result` elements, and returns an empty/garbage result set (or
throws downstream) — this surfaces as the controller's generic `catch (Exception)` → 500.

This is not specific to content-scorer: every SEO God feature that calls `SearchService`
through this same factory (`CompetitorMonitoringService`, `TopicResearchService`,
`DirectoryCitationService`/`SearchDirectoryAdapter`, `KeywordRankingService`) is exposed to
the same silent failure whenever DuckDuckGo's anti-bot heuristics trigger.

## Already tracked
JengoWork task 209 ("Add FreeWebSearchProvider to Hazina web search fallback stack",
board 5, status `refined`) already exists for exactly this class of problem — the search
factory has no automatic fallback when the chosen provider gets CAPTCHA-blocked. Added a
corroborating comment there with today's concrete evidence and the specific affected
endpoint, rather than filing a duplicate task.

## Implications for Jengo
- A SEO God bug report that smells like "search/competitor/SERP data missing or a 500 from
  a search-backed endpoint" should raise the DuckDuckGo-CAPTCHA hypothesis first — it's cheap
  to confirm (`curl -A "<UA>" https://html.duckduckgo.com/html/?q=test`, grep for
  "anomaly-modal" or "bots use DuckDuckGo") and already confirmed once as root cause.
- Do not attempt to work around the CAPTCHA (image-selection challenge solving, header/UA
  spoofing beyond what's already there) — that's anti-bot-evasion territory, not a real fix.
  The real fix is task 209's fallback provider, or a paid provider (Google/Bing) which needs
  an API key nobody has provisioned in vault yet (checked: not present).
- Separately confirmed the seo-god repo ships no local WordPress dev environment —
  `docker-compose.yml` only stands up the .NET backend + postgres + redis + frontend + nginx,
  never WordPress itself. Any "verify the Gutenberg sidebar renders/behaves" checklist item
  is therefore genuinely unverifiable by an agent session without either a live customer WP
  install or building a WP+Gutenberg stack from scratch — which is out of scope for a
  QA-only task. This corroborates (does not newly discover) what two prior sessions on this
  same task already concluded on 2026-04-19 and earlier today.

## Connections
- [[seo-god-websearch-package-no-paa-field-llm-grounded-fallback]]
- [[wp-theme-only-change-verify-without-live-wp-stack]] (why the stub-and-require technique
  there doesn't close this gap: Gutenberg's `PluginSidebarMoreMenuItem`/block-editor data
  stores are not a small, stubbable surface the way a plain contact-form fetch() is)

## Correction 2026-08-26 (task 554, board 5) — the "real fix needs task 209 or a paid API key"
framing above is wrong; a free, no-API-key multi-provider fallback already exists in-repo

`BrokenLinkCrawlerService.DiscoverViaSearchEnginesAsync` already queries all three scraping
providers (`BingSearchProvider`, `GoogleSearchProvider`, `DuckDuckGoProvider` — all from the
same `Hazina.Tools.Services.WebSearch` package, none need an API key) and only treats it as a
failure when every provider throws, logging and continuing on a per-provider failure. This
pattern already existed in the codebase when `DirectoryCitationService`/`SearchDirectoryAdapter`
were built (task 554's original PR #683) but wasn't reused — both defaulted to a single
`new DuckDuckGoProvider()`, so DDG's production CAPTCHA block took down 100% of directory
checks and the brand-mention feed with no fallback and no error surfaced to the user (confirmed
live in QA: every one of 5 directories returned CheckFailed, mentions feed silently empty).

Fix shipped this session (PR branch `fix/554-directory-citation-search-egress`, gh CLI blocked
so pushed via SSH, human needs to open the PR — see [[seo-god-github-cli-all-accounts-revoked-746]]):
copied `BrokenLinkCrawlerService`'s exact 3-provider fallback list/order into both
`SearchDirectoryAdapter` and `DirectoryCitationService`'s mention search, and added
`BusinessIdentity.LastMentionCheckAt/LastMentionCheckError` so a genuine total-provider-failure
is now recorded and shown in the UI instead of rendering identically to an honest empty result.

**Updated takeaway:** before treating task 209 (or provisioning a paid Google/Bing API key) as
the only real fix for a DuckDuckGo-CAPTCHA symptom, check whether the affected service already
has `BrokenLinkCrawlerService`'s free 3-provider fallback available to copy — it's a same-file,
no-new-dependency change and was sufficient here. `KeywordRankingService.cs:134` still
constructs a bare `new DuckDuckGoProvider()` directly (confirmed via
`grep -n "new DuckDuckGoProvider()" backend/SEOGod.Services -r`) and is the next concrete
candidate for the identical fix, if a future task or QA report surfaces keyword-ranking data
silently failing in production.
