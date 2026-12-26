---
name: seo-god-audit-checker-architecture-embedding-infra-3374
description: SEO God's Technical Audit checker framework, embedding/cosine infra, and what does NOT exist yet (language detector, content-change webhook) - reference for refining/implementing any new audit-rule task
metadata:
  type: project
---

Verified 2026-09-12 while refining JengoWork task 3374 (locale-consistency + description-drift
audit rules). Repo: `C:\projects\seo-god\backend`.

**Rule framework (solid, reuse this):**
- Interface `IAuditChecker` - `SEOGod.Services/Audit/IAuditChecker.cs` (`AuditCategory Category`,
  `Task<List<AuditIssueDraft>> CheckAsync(AuditContext, CancellationToken)`).
- Orchestrator `TechnicalAuditService.RunAsync` runs every registered checker against crawled
  pages and persists `AuditIssue`.
- 19 existing checkers in `Audit/Checkers/`. `LocalizationChecker.cs` already does per-page
  hreflang + `<html lang>` regex extraction - copy this for any locale/hreflang-comparison rule.
  `IndexingChecker.CheckDuplicateTitles` is the closest existing analog to a "duplicate/empty
  tag" rule (title/canonical only, not meta description or schema entities).
- Tests follow an inline-HTML-string pattern (`LocalizationCheckerTests.cs`,
  `MetaDescriptionCheckerTests.cs` in `tests/SEOGod.Tests.Unit/Services/Audit/`) - no fixtures
  folder, no HtmlAgilityPack, everything is regex-based parsing over a string constant.

**Embedding + cosine-similarity infra already exists - big win for any drift/consistency rule:**
`IEmbeddingProvider` / `OpenAIEmbeddingProvider` (`Services/AI/`) calls `text-embedding-3-small`,
is rate-limited and has a daily USD cost cap, and returns `null` on budget exhaustion - callers
must treat `null` as "unmeasurable," not as a failure. Cosine similarity is already implemented
at `TopicalDriftService.CosineSimilarity` (`Services/SEO/TopicalDriftService.cs`) but is
`internal static` - promote it to a shared utility rather than reimplementing it.

**Does NOT exist yet - don't assume it when a ticket references it:**
- No language-detection library or method anywhere (no NTextCat/Whatlang/CLD package, no
  `DetectLanguage` method). A ticket asking to compare against "detected content language" needs
  this built from scratch.
- No literal "content changed" webhook/controller. The closest real trigger is
  `ChangeDetectionService.DetectAllAsync` (`Services/Background/`), a Hangfire job polling every
  6h via `IWebsiteConnector.DetectChangesAsync`. Wire new "run on content change" requirements
  into that job, not a webhook that doesn't exist.
- No generic AI-visibility "dimensions" list. Scores are hardcoded named `double?` properties on
  `AiVisibilityRun` and `CompositeScan` (`Core/Models/`), not a `Dictionary<string,double>` a new
  dimension can be appended to. Adding a new named dimension means adding a new field - watch for
  naming collisions with existing similarly-named fields (e.g. `CompositeScan.EntityConsistencyScore`
  already exists but measures cross-page brand-fact contradictions from an LLM audit, a different
  signal than on-page metadata/schema consistency).

**AI meta-description generator:** `ContentDescriptionService.GeneratePageDescriptionAsync(title,
content, url)` (`Services/AI/ContentDescriptionService.cs`) calls OpenAI chat completions (not
embeddings) and always re-fetches+summarizes the whole page itself - there's no "seed text"
overload. A ticket wanting to reuse it with a custom seed (e.g. H1 + Organization.description)
needs a new overload, not just a new call site.

See [[seo-god-visibility-agent-run-tickets-3352-3353-reuse-websearch-stack]] for the sibling
finding that board-5 tickets referencing a specific external stack are often agent-authored and
need their own verification pass rather than trusting the ticket's framing of what already exists.

## Update 2026-09-17 — implemented, PR #881

Task 3374 shipped: `LocaleConsistencyChecker`/`DescriptionDriftChecker` (new
`AuditCategory.MetadataConsistency = 13` — see
[[seo-god-auditcategory-enum-collision-hotspot-3356]], a third sibling task claimed ordinal 11
the same day), `SimpleLanguageDetector` (the from-scratch stopword-based detector this doc
predicted would be needed), `EmbeddingSimilarity` (promoted `TopicalDriftService.CosineSimilarity`,
confirming the "promote before reuse" note above), and a new seeded overload of
`ContentDescriptionService.GeneratePageDescriptionAsync`. `ChangeDetectionService` now also
enqueues a fresh `TechnicalAuditService` run when it detects real content changes — the
"content changed" trigger this doc noted didn't exist as a literal webhook; wired into the
existing 6h Hangfire poll's own detection branch instead, per the original plan.
