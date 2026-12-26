---
title: SEO God's Technical Audit is a zero-frontend-change extension point for new detectors
source: task 770 (Bulk Missing Meta Description Detector), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [seo-god, dotnet, architecture, audit, extension-point]
relevance_to_jengo: seo-god's backlog has a recurring shape — "detect X on a crawled page, offer a one-click AI fix" — and the codebase already has a fully generic pipeline for exactly this, so future tasks in this shape should be near-zero-frontend implementations, not new features built from scratch.
---

# SEO God Technical Audit — extension point for new "detect + AI-fix" features

## Core Claims
1. `TechnicalAuditService` (`backend/SEOGod.Services/Audit/TechnicalAuditService.cs`) crawls a
   connected website (sitemap-first, homepage-links fallback, capped at `MaxAuditPages = 25`) and
   runs every DI-registered `IAuditChecker` against the crawled `AuditContext`.
2. Adding a brand-new detector needs exactly three things: a new `IAuditChecker` implementation
   under `backend/SEOGod.Services/Audit/Checkers/`, an `AddScoped<IAuditChecker, X>()` line in
   `Program.cs`, and — only if the issue should be one-click-fixable — a new `case` in
   `AuditFixService.ApplyFixAsync`'s switch.
3. The frontend (`frontend/src/pages/TechnicalAuditPage.tsx`) needs **zero changes** for a new
   checker as long as it reuses an existing `AuditCategory` — the category tabs, issue list, and
   generic "Fix It" button (`POST /api/audit/{websiteId}/fix/{issueId}`) already render any
   `Fixable` `AuditIssue` regardless of which checker produced it.
4. Adding a genuinely new `AuditCategory` DOES require frontend changes (a new tab entry in the
   `CATEGORIES` array) plus a DB migration (a new `XScore` column on `AuditRun`, wired into
   `TechnicalAuditService.RunAsync`'s `ScoreFor` calls and `OverallScore` average) — reuse an
   existing category unless the new checker is genuinely a distinct scoring dimension.
5. `AuditFixService` fix handlers follow a graceful-degradation convention: resolve everything
   that DOESN'T need a network call first (DB lookups, `FixMetadata` parsing) and fail fast with
   `Applied=false` + a human-readable message before spending a network/AI call on an issue that
   can't actually be pushed live. `AddMissingAltTextAsync`'s "no matching MediaAsset found" branch
   is the canonical example.

## Key Concepts
- `AuditIssueDraft` (checker output, no DB id yet) vs `AuditIssue` (persisted). `FixMetadata` is a
  JSON blob the fix handler alone interprets — most fixers don't need it at all if `issue.PageUrl`
  is sufficient context (see `AddViewportTagAsync`).
- `StructuredDataAnalyzer.Analyze(html)` (in `backend/SEOGod.Services/Scan/`) already extracts
  `Title`, `MetaDescription`, and JSON-LD schema types from raw HTML via regex — reuse this
  instead of writing new extraction regex for anything already covered.
- `ContentDescriptionService.GeneratePageDescriptionAsync(title, content, url)` (GPT-4o-mini,
  `backend/SEOGod.Services/AI/ContentDescriptionService.cs`) is the existing, already-DI-registered
  service for "write a short AI description of this page" — check for an existing AI service
  before writing a new OpenAI call from scratch.
- URL → WordPress-record matching has no shared helper: every fixer that needs to push a WordPress
  write re-derives it inline (alt-text fixer matches by image filename against `MediaAsset`; this
  task's meta-description fixer matches by URL's last path segment against `Page.Slug`/
  `BlogPost.Slug`). Worth extracting to a shared helper if a 3rd fixer needs the same pattern.

## Architecture / Mechanism
Checker pattern: `IAuditChecker.CheckAsync(AuditContext, ct) -> List<AuditIssueDraft>`, called
once per checker per audit run, all issues merged and persisted. Fix pattern:
`AuditFixService.ApplyFixAsync(AuditIssue, ct) -> AuditFixResult(bool Applied, string Message)`,
dispatched by `issue.FixAction` string. Both are pure DI-resolved, no reflection/registry magic.

## Implications for Jengo
When a SEO God task reads as "detect a per-page SEO problem across the whole site and offer an
AI-generated fix" (this backlog has several: #349's sibling bulk-audit tasks, likely more to come
for other Yoast-blank-field patterns — missing OG tags, duplicate H1s, thin content, etc.), default
to extending the Technical Audit pipeline rather than building a new page/endpoint/service from
scratch. Check `backend/SEOGod.Services/Audit/Checkers/` first for whether the exact check already
exists (it's grown organically: `IndexingChecker`, `FaqSchemaOpportunityChecker`, `ImageChecker`,
`LinkChecker`, `AiCrawlerChecker`, etc.) before assuming a gap.

## Connections to Existing Knowledge
- [[seo-god-page-assembly-orchestrator-566-pr671-review]] — a sibling "orchestrate several
  generation steps into one flow" feature in the same codebase area.
- [[seo-god-faq-schema-auto-generator-748-pr702-review]] — `FaqSchemaOpportunityChecker` is the
  most direct prior-art example of this exact "detect in checker, fix via AuditFixService" shape.

## Actionable Takeaways
- Before starting any new SEO God "bulk audit" task, `Glob`/`Grep`
  `backend/SEOGod.Services/Audit/Checkers/` and `AuditFixService.cs`'s switch first — the pipeline
  likely already does 80% of the work.
- Default to reusing an existing `AuditCategory` unless the task is clearly its own scoring
  dimension; a new category is a bigger, migration-touching change than most of these tasks need.
- The existing test pattern for this file family (`StubHttpMessageHandler` + `StubHttpClientFactory`
  in `IndexingCheckerTests.cs`/`AuditFixServiceTests.cs`) is directly reusable for testing new
  network-dependent fix handlers — including constructing a real `ContentDescriptionService`/
  `AIMetadataService` against a fake `HttpClient` to get full offline test coverage of an AI-call
  path, rather than leaving it untested like the pre-existing `AddMissingAltTextAsync` path is.
