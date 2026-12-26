---
title: SEO God has two parallel finding-producing patterns (scorer-component vs audit-checker) and no shared HTML section parser
source: JengoWork task 1137 refinement, SEO God, 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [seo-god, architecture, information-gain-scorer, audit-checker, html-parsing, citability-score]
relevance_to_jengo: reusable orientation for any future SEO God scoring/checker task - avoids re-discovering these two architectures and the parsing gap from scratch via a fresh Explore pass every time.
---

# SEO God has two parallel finding-producing patterns, and no shared HTML section parser

## Core Claims
1. SEO God has two structurally different, coexisting patterns for "detect something in a page
   and report it," not one:
   - **Scorer-component pattern** (`InformationGainScorer.cs`,
     `backend/SEOGod.Services/SEO/`): a single class with private static `ScoreXxx(string html)`
     methods, each returning an `InformationGainComponent` (`Key`/`Label`/`Count`/`Earned`/
     `MaxPoints`/`Detail`). The parent `Score()` method calls each, sums `Earned`, clamps 0-100.
     Guidance text lives in `Detail`. Input is a raw HTML string, no page model.
   - **Audit-checker pattern** (`IAuditChecker`, e.g. `FaqSchemaOpportunityChecker.cs`,
     `backend/SEOGod.Services/Audit/Checkers/`): implements `CheckAsync(AuditContext, ct)` ->
     `List<AuditIssueDraft>`. Each `AuditIssueDraft` carries `Title`/`Description` (guidance
     folded into the sentence)/`Severity`/optional `Fixable`+`FixAction`+`FixMetadata` (a
     JSON payload letting a fix run without re-crawling). Input is `AuditContext.Pages`
     (already-crawled `AuditPageSnapshot.Html` strings).
   Task 1136 (CitabilityScore foundation) explicitly follows the scorer-component pattern
   ("mirror InformationGainScorer's per-component ScoreXxx() pattern"), but its own parent
   ticket's Done-when language ("findings surface with actionable guidance, consistent with
   existing checkers like FaqSchemaOpportunityChecker") points at the *other* pattern's
   *habit* (guidance-in-plain-language), not its interface. When a ticket cites both, resolve
   it as: copy the composition/DI shape from the pattern the code review calls for structurally,
   copy only the *writing habit* of guidance text from the other.
2. **No shared HTML parsing utility exists anywhere in the repo** - verified by grepping every
   `.csproj` and all source for HtmlAgilityPack/AngleSharp (zero hits). Every checker/scorer
   hand-rolls its own regex: `InformationGainScorer.StripTags()` and
   `FaqSchemaOpportunityChecker.StripHtml()` are near-duplicate tag-stripping helpers, and
   `FaqSchemaOpportunityChecker.HeadingBlockRegex` (groups an `<h1-4>` heading with the HTML up
   to the next heading) is the only existing "section splitter," not factored out for reuse.
   Any future checker needing paragraph- or section-level splitting (self-contained-passage
   checks, answer-first-format checks, or anything else keyed on "the content under this
   heading") should adapt `HeadingBlockRegex` rather than writing a parser from scratch or
   pulling in a new HTML-parsing dependency the rest of the codebase doesn't use.
3. `SeoScoreComposition.Compose(int existingSeoScore, int informationGainScore)` is a genuine
   **2-way** composition today (legacy score + InformationGain, via a single `Weight` from
   `InformationGainOptions`), not an already-3-way formula with a spare slot. Any ticket
   proposing a third dimension (citability, or any future score) needs to change this method's
   signature/overload, not just add a config weight - the composition math itself has to be
   rewritten to handle 3 weighted terms.
4. Two independent test-project conventions coexist for these two patterns: `SEOGod.Tests`
   (older, FluentAssertions, inline HTML string fixtures - houses
   `InformationGainScorerTests.cs`) vs `backend/tests/SEOGod.Tests.Unit` (newer, plain xUnit
   `Assert`, C# 11 raw-string HTML fixtures wrapped in `AuditPageSnapshot`/`AuditContext` -
   houses `FaqSchemaOpportunityCheckerTests.cs`). Which one a new test belongs in follows
   directly from which of the two patterns above the class under test implements.
5. Task 1136's own refinement (2026-09-01) confirmed the concrete data sources for its 3
   citability sub-signals, none of which need new content-generation runs to read:
   `ExternalAuthorityLinkService`'s durable output is `SEOGodDbContext.PostExternalLinks`
   (`BlogPostId`, `IsInserted`, `HttpStatusCode`, `ValidatedAt`) - count `IsInserted == true`
   rows per post; audience data is `ProfileDocuments` filtered `Type == "audience"` per
   `WebsiteId` (same table `ContentContextService.BuildProfileBlockAsync` already reads at
   `ContentContextService.cs:60-62,103` - a scorer can query it directly without going through
   that service). Both existing scorers (`InformationGainScorer.Score`,
   `SeoScoreComposition.Compose`) are pure/sync with **no DB access and no websiteId/postId in
   scope today** - wiring either of these two signals requires threading an ID into the new
   scorer's own signature, it's not already available for free.
6. Confirmed there is no numeric InformationGain gauge anywhere in the frontend to copy for "IG
   score shown in UI" - the only live UI surface is the Velocity dashboard's pass/warn/fail gate
   list (`VelocityController.cs:31-39` gate id -> label map, rendered by
   `frontend/src/components/Velocity/GateList.tsx`, showing `gate.name` + `gate.message`, not a
   0-100 number). Any "surface the score in the UI" Done-when for a sibling of IG (citability or
   otherwise) should target that gate-list pattern, not invent a new numeric widget.

## Implications for Jengo
- Before scoping any new SEO God "detect X in a page" ticket, name up front which of the two
  patterns it should follow (scorer-component vs audit-checker) - the parent/predecessor ticket
  usually settles this, but if a ticket's own wording cites both patterns' authors as reference,
  don't take that as license to invent a third hybrid shape.
- Don't assume a shared HTML parser exists just because two checkers do near-identical tag
  stripping - re-verify with a grep for HtmlAgilityPack/AngleSharp before assuming a DOM-based
  approach is available; as of 2026-09-01 it's regex-only end to end.

## Connections to Existing Knowledge
- [[seo-god-citewp-competitive-analysis-cite-score-790]] - the competitive analysis that
  identified the citability-score gap this pattern split was discovered while scoping.
- [[seo-god-faq-schema-three-subsystems-748]] - prior FAQ-schema architecture note; this doc
  adds the checker-vs-scorer framing that note doesn't cover.
