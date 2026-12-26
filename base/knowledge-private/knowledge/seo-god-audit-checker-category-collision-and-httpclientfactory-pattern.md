---
title: SEO God Technical Audit — IAuditChecker category collision + IHttpClientFactory convention
source: task 747 (SEO God, Sitemap Health Checker), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [seo-god, dotnet, audit, dependency-injection, httpclient]
relevance_to_jengo: any future SEO God "Technical Audit" checker task must respect these two conventions or it silently breaks or duplicates existing checks
---

# SEO God Technical Audit — IAuditChecker category collision + IHttpClientFactory convention

## Core Claims

1. `TechnicalAuditService.RunAsync` stores checker results in a `Dictionary<AuditCategory, List<AuditIssueDraft>>` keyed by `checker.Category` (`backend/SEOGod.Services/Audit/TechnicalAuditService.cs:118-122`) — `issuesByCategory[checker.Category] = await checker.CheckAsync(...)`. If two registered `IAuditChecker`s share the same `AuditCategory`, the dictionary assignment means the LAST one registered silently overwrites the first's results for that category. There is no error, no warning — the first checker's issues simply vanish from the audit run.
2. Consequence: a new check that belongs conceptually with an existing category (e.g. "sitemap health" belonging with "indexing/crawlability") must be added as a NEW METHOD on the EXISTING checker class for that category — not as a new `IAuditChecker` implementation reusing the same `AuditCategory` value.
3. `IAuditChecker`s that need their own follow-up HTTP calls (beyond the pages `TechnicalAuditService` already fetched) take a required `IHttpClientFactory` constructor parameter and call `.CreateClient()` per use — this is the established convention (`AiCrawlerChecker.cs:28,31,111,150`), not the shared typed `HttpClient` `TechnicalAuditService` itself uses. `IHttpClientFactory` is already registered app-wide (`Program.cs:282`), so no new DI wiring is needed — just add the constructor parameter.
4. `RobotsTxtAnalyzer` (`backend/SEOGod.Services/Audit/RobotsTxtAnalyzer.cs`) is the single shared parser for robots.txt content, explicitly documented as shared between the full technical audit and the free-scan lead magnet "so both report identical verdicts for the same file." Any new robots.txt-derived fact (e.g. `Sitemap:` line extraction) belongs as a new static method on this class, not a second parser.

## Key Concepts

- **AuditCategory**: enum (`Performance, Security, Mobile, Indexing, StructuredData, Links, Images, Authority, AiCrawlers`) — effectively a 1:1 slot per checker, not a free-form tag multiple checkers can share.
- **IAuditChecker**: `Category { get; }` + `Task<List<AuditIssueDraft>> CheckAsync(AuditContext, CancellationToken)`. Registered via `AddScoped<IAuditChecker, TConcrete>()` in `Program.cs` (one line per checker, ~line 455-479).
- **AuditContext**: pre-fetched crawl state (pages, robots.txt content/found/unreachable, sitemap-found flag) handed to every checker — checkers should read from this before making their own HTTP calls, only fetching what `TechnicalAuditService` didn't already fetch for a different purpose (e.g. `/sitemap.xml` is fetched for page-discovery, NOT for sitemap-health-checking — those are different concerns even though they touch the same URL).

## Key Relations

- Checker Category → Dictionary key → last-registered-wins collision (a silent-failure relation, not an error path).
- IAuditChecker needing extra HTTP calls → constructor takes IHttpClientFactory (not HttpClient) → `.CreateClient()` per call site.
- New robots.txt-derived fact → add to RobotsTxtAnalyzer (shared) → both AiCrawlerChecker and free-scan automatically see it, avoiding drift between the two robots.txt-consuming features.

## Architecture / Mechanism

Existing test convention for a checker with its own HTTP calls (`AiCrawlerCheckerTests.cs`): a `StubHttpMessageHandler` wrapping a `Func<HttpRequestMessage, HttpResponseMessage>` responder, plus a small `StubHttpClientFactory : IHttpClientFactory` returning `new HttpClient(_handler)`. Constructing the checker under test passes this stub factory instead of a real one. This is the pattern to copy for any new checker-level test needing HTTP mocking — do not reach for `Moq` on `IHttpClientFactory` when this simpler hand-rolled stub already exists in-repo (`IndexingCheckerTests.cs` now mirrors this exact shape too, added in PR #704).

## Implications for Jengo

- Before implementing ANY new SEO God Technical Audit check, first check `AuditCategory.cs` for whether the natural category already has a registered checker (`Program.cs` DI list). If yes, extend that checker's `CheckAsync` with a new private method — do not register a second `IAuditChecker` for the same category.
- Before adding a new robots.txt-derived signal to any SEO God feature, check `RobotsTxtAnalyzer` first — it's the intended single source of truth for robots.txt parsing across the audit and the free-scan lead magnet.

## Connections to Existing Knowledge

- Related project memory: `seo-god-page-assembly-orchestrator-566-pr671-review.md` (a different SEO God "audit every call site" pattern — same lesson class: check every consumer of a shared thing before assuming a local change is isolated).

## Actionable Takeaways

- Grep `Program.cs` for `AddScoped<SEOGod.Services.Audit.IAuditChecker` and check `AuditCategory.cs` before adding any new checker.
- Reuse the `StubHttpMessageHandler`/`StubHttpClientFactory` test pattern already established in `AiCrawlerCheckerTests.cs` for any new checker needing HTTP mocking.
