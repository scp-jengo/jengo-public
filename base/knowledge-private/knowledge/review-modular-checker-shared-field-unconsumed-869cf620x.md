---
title: Modular checker architecture — shared context field computed but never consumed
source: task 869cf620x / PR #623 (seo-god, Automated Technical SEO Audit with Fix-It Actions)
type: pattern
date_integrated: 2026-08-03
tags: [code-review, review-protocol, seo-god, dead-code, architecture]
relevance_to_jengo: adds a 20th named check to the ClickUp REVIEW-task prompt (AgentCoordinator.cs BuildReviewTaskPrompt) — a recurring, cheap-to-detect class of half-built feature specific to plugin/checker-style architectures
---

# Modular checker architecture — shared context field computed but never consumed

## Core Claims

1. When a feature is built as N independent, category-scoped checker/analyzer modules that each iterate the same shared per-item context object, a field computed once (in the shared context builder) and needed by exactly one category can end up read by zero modules — not because anyone forgot to remove it, but because no single module "owns" cross-cutting fields that don't map cleanly onto one category.
2. This is invisible to a per-file review: every individual checker looks complete against its own category's task bullets, because the reviewer's mental model is "does this checker do what its category asks," not "is every field the shared builder computes actually consumed somewhere."
3. Detection is cheap and mechanical: grep the shared context/snapshot builder for every field it assigns, then grep the whole checker/analyzer directory for reads of that field name. A field with exactly one write site and zero read sites is the tell — independent of whether the task's own bullet list explicitly names the missing behavior.

## Key Concepts

- **Shared context object**: a single struct/record built once per audit run (here, `AuditContext` / `AuditPageSnapshot`) that every checker module receives and reads from — the crawl/fetch layer's data contract with the analysis layer.
- **Category-scoped module**: an `IAuditChecker`-style implementation (`PerformanceChecker`, `SecurityChecker`, `LinkChecker`, etc.) that owns exactly one category's issues and is reviewed/tested against that category's bullets in isolation.
- **Orphaned diagnostic field**: a property on the shared context that the crawl layer computes specifically to support a named requirement, but that ends up read by nobody — the code equivalent of a sensor wired up and never connected to a display.

## Key Relations

- Modular/plugin architecture (N independent modules over 1 shared context) → increases risk of orphaned cross-cutting fields, because ownership is diffuse.
- Per-file review of each module against its own spec → structurally blind to this gap, because it never asks "what does the shared context still have loose."
- A field is fixable-cheap precisely because the hard part (capturing the data) is already done — only the consuming check is missing.

## Architecture / Mechanism

In `TechnicalAuditService.FetchPageAsync` (seo-god), every crawled page's `AuditPageSnapshot.RedirectCount` is incremented on each 3xx hop (bounded by `MaxRedirects = 3`) — this is exactly the raw signal a "redirect chains" check needs. But across all 7 checkers (`PerformanceChecker`, `SecurityChecker`, `MobileChecker`, `IndexingChecker`, `StructuredDataChecker`, `LinkChecker`, `ImageChecker`), none reads `RedirectCount`. `LinkChecker` — the obvious owner, since the task's own bullet reads "Links: broken internal/external links, orphan pages, redirect chains" — implements broken-internal-link detection and an orphan-page heuristic, but has an explicit code comment skipping external hosts ("only live-check internal links; external links are out of scope here") and never touches redirects at all.

Grep confirmed: `RedirectCount` has exactly one write site (`TechnicalAuditService.cs:326`) and zero read sites anywhere in `backend/SEOGod.Services/Audit/Checkers/`.

## Implications for Jengo

- When reviewing any PR that introduces a modular/plugin checker architecture (analyzers, linters, validators, scanners — anything with an `I*Checker`/`I*Analyzer` interface and N implementations over 1 shared context), add this as a standing check: enumerate every field the context builder populates, and confirm at least one consumer reads each.
- This complements, but is distinct from, the existing BACKEND-FLAG-UNCONSUMED-BY-FRONTEND check — that one is about a backend→frontend contract gap; this one is entirely backend-internal, between two backend layers (crawl/fetch vs. analysis).
- Proportionality: this class of gap is real but cheap-to-fix and non-blocking when the rest of the PR is solid — approve-and-flag (file a small follow-up task) rather than a full CHANGES REQUESTED bounce, matching the ORTHOGONAL-DEFERRED-DECISION / DOD-ASSERTS-PRE-EXISTING-PROTECTION proportionality pattern already established in the review prompt.

## Connections to Existing Knowledge

- Complements `knowledge/review-backend-flag-unconsumed-by-frontend-ui-fix-incomplete.md` (same "computed but never consumed" shape, different layer boundary).
- Sibling proportionality precedent: `knowledge/review-orthogonal-deferred-decision-not-a-merge-gate.md`, `knowledge/review-dod-claims-existing-route-guard-but-none-exists-869eckp84.md`.
- Added as the 20th named check in `AgentCoordinator.cs`'s `BuildReviewTaskPrompt` (jengo-agi), right before the VERDICT — APPROVED line.

## Actionable Takeaways

- Added `MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED CHECK` to the live REVIEW-task prompt (jengo-agi `Services/AgentCoordinator.cs`, PR/commit 7504fac on develop).
- Filed ClickUp follow-up task 869ed4z2m (seo-god) for the concrete gap found: LinkChecker external-link + redirect-chain detection.
