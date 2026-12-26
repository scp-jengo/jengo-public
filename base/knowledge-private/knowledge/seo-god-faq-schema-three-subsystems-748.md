---
title: SEO God has three separate, non-overlapping FAQ/schema subsystems
source: JengoWork task 748 (SEO God, "FAQ-to-Schema Auto-Generator"), PR #702
type: discovery
date_integrated: 2026-08-26
tags: [seo-god, faq, schema, audit-checker, dotnet]
relevance_to_jengo: prevents future SEO God FAQ/schema tasks from duplicating or conflating existing subsystems; documents the audit "Fix-It Actions" pattern as the canonical extension point
---

# SEO God has three separate, non-overlapping FAQ/schema subsystems

## Core Claims

1. As of PR #702 (task 748), the `seo-god` repo has THREE distinct FAQ/schema subsystems that a naive grep for "FAQ" or "schema" will all surface together, inviting scope confusion or accidental duplication.
2. Only one of the three reads a page's raw HTML/copy for FAQ-shaped content that already exists on the page but has no structured-data markup — the other two both assume FAQ content is either already structured in the DB or doesn't exist yet.
3. The repo's technical-audit "Fix-It Actions" architecture (`IAuditChecker` + `AuditIssueDraft` + `AuditFixService`) is a general-purpose, already-proven extension point for "detect a gap, optionally auto-generate a fix artifact for human review" features — not FAQ-specific.

## Key Concepts

- **`SchemaMarkupService`** (`backend/SEOGod.Services/AI/SchemaMarkupService.cs`) — AI-backed (OpenAI). Generates FAQPage JSON-LD only from FAQ rows *already stored in the `FAQs` DB table* for a given `Page`/`BlogPost` (i.e. content SEO God itself authored/imported into its structured FAQ system). Never reads raw page copy.
- **`FaqProposalService`** (`backend/SEOGod.Services/AI/FaqProposalService.cs`, task 869e3cfu8) — metadata-only scoring. Ranks a website's pages by "FAQ potential" using content-type + search-intent + SEO-score heuristics, for a priced client proposal to *add new* FAQ content. Never reads page body text, never generates schema at all — it's a sales/prioritization tool, not a schema generator.
- **`FaqSchemaOpportunityChecker`** (`backend/SEOGod.Services/Audit/Checkers/FaqSchemaOpportunityChecker.cs`, new in task 748) — the only one of the three that parses a page's *already-crawled raw HTML* for question-style headings with answer text, skips pages that already have FAQPage schema (via `StructuredDataAnalyzer.HasFaqSchema`), and mechanically (no AI/paraphrasing) builds a FAQPage JSON-LD block straight from the extracted Q&A pairs. Plugs into the existing `AuditFixService` "Fix-It Actions" dispatch (`FixAction: "GenerateFaqSchemaFromContent"`) rather than introducing a new subsystem.

## Key Relations

- `SchemaMarkupService` and `FaqSchemaOpportunityChecker` both produce FAQPage JSON-LD, but from different sources (structured DB rows vs. raw page copy) and different methods (AI-paraphrased vs. verbatim-extracted) — they are complementary, not competing.
- `FaqProposalService` sits upstream of both: it identifies *which pages should get new FAQ content authored*, while the other two are about generating *schema* for FAQ content that's either stored or already exists in copy.
- `AuditFixService.ApplyFixAsync`'s `Applied = true` does not mean "pushed live" — several existing fix handlers (e.g. `AddMissingAltTextAsync`) only persist to SEO God's own DB or, as with the new FAQ checker, just compute and return a review-ready artifact in `FixResultMessage`. There is no existing `IWebsiteConnector` call for injecting arbitrary JSON-LD into a live WordPress page.

## Implications for Jengo

- Before implementing any new SEO God "FAQ" or "schema" task, grep for all three class names above and read each one fully before deciding which (if any) actually needs to change — don't assume a single "the FAQ service" exists.
- When a task calls for "detect a gap and optionally auto-generate a fix for human review," check `backend/SEOGod.Services/Audit/Checkers/` and `AuditFixService` first — this is very likely the right extension point (new `IAuditChecker` + a new `FixAction` case), not a bespoke new service.
- `AuditIssueDraft`/`AuditIssue.FixMetadata` is a plain JSON string with no enforced casing convention; existing checkers use anonymous objects with explicit camelCase property names. A strongly-typed record serialized with default `JsonSerializerOptions` produces PascalCase instead, which silently fails to round-trip against hand-inspected/camelCase-expecting code — always pass an explicit `JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase }` (or match the anonymous-object convention) on both the serialize and deserialize side.

## Connections to Existing Knowledge

- [[seo-god-page-assembly-orchestrator-566-pr671-review]] — `SchemaMarkupService` is also called from `PageAssemblyOrchestrator`'s generation pipeline (task 566).
- [[github-multi-account-workflow]] — this task's PR creation hit the already-documented owner stale-keyring-token issue; recovered via the same vault credential fallback, this time used against its own home repo (seo-god) rather than a sibling repo.
- [[seo-god-marketing-site-had-zero-seo-infra-739]] — same day, same repo: none of these three FAQ/schema subsystems applied to SEO God's own marketing homepage (`frontend/index.html`), which had zero JSON-LD/meta of its own until that task shipped it directly in the static HTML shell.

## Actionable Takeaways

- Treat `backend/SEOGod.Services/Audit/Checkers/` as the first place to look for "should this be a new audit checker" on any future detect-and-suggest SEO God feature.
- Any future task that wants to *push* a generated FAQPage JSON-LD block live (rather than leaving it for manual review) will need a genuinely new `IWebsiteConnector` capability — none of the three existing subsystems, nor the WordPress connector, currently support injecting arbitrary JSON-LD into a live page.
