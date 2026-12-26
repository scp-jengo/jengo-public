---
title: GEO-score-engine (task 2934) — median/confidence pattern for discretized multi-sample scores, and the "no report surface yet" scope call
source: task 2934 (JengoWork board 5, TODO session, 2026-09-06/07)
type: discovery
date_integrated: 2026-09-06
tags: [seo-god, super-scan-batch, ai-visibility, statistics, scope-decision, jengowork]
relevance_to_jengo: task 2934 is a leaf input in the Super-Scan batch (2930-2938); the two patterns below are directly reusable by the still-open sibling tasks (2932's composite score, 2933's NL-entity subscore, 2935's report UI) rather than each reinventing them independently
---

# GEO-score-engine (task 2934)

## Core Claims

1. The existing "brand radar" AI-visibility system (task 562, `AiVisibilityService`) already ran
   `SampleSize` (1-5) samples per prompt per provider and stored every raw AI answer
   (`AiVisibilityResult.RawResponseText`), but the reported `VisibilityScore` was a plain mean
   with no robustness or confidence signal, and the stored raw answers were never surfaced
   through any read endpoint — a stored-but-dead evidence trail.
2. When the underlying per-sample score is discretized to a small fixed set of values (here:
   `{0, 50, 100}` for absent/mentioned/cited), the max-min **spread** within a same-prompt/
   provider group is *itself* discrete and bounded to that same small set of gaps (`0, 50, 100`
   for a 3-value scale) — which means a spread-to-confidence-label mapping (`0→high`,
   `50→medium`, `100→low`) needs no arbitrary threshold tuning. This only works because the
   underlying score is categorical-derived, not continuous; a continuous score (e.g. a raw 0-100
   LLM-judged relevance rating) would need real threshold calibration instead.
3. Task 2932 (composite public Super-Scan report + permanent URL) was still mid-implementation
   (PR #859 open) at the same time 2934 shipped — so "the report" the task's own acceptance
   criteria refers to ("rapport toont GEO-score met spreiding...") had no single canonical
   consuming surface yet. Rather than block on 2932 landing, 2934 extended the CLOSEST EXISTING
   analogous surface (the authenticated `AiVisibilityPage` dashboard + its `GetMatrixAsync`/
   `AiVisibilityRunSummary` read APIs) and stated the scope call explicitly in both the PR body
   and the ClickUp comment (`implementation_confidence: 80%`, flagging the open question).

## Key Relations

- `AiVisibilityRun.GeoScoreMedian`/`GeoScoreConfidence` and `AiVisibilityMatrixRow.MedianScore`/
  `Spread`/`Confidence`/`Receipts` are additive fields computed FROM the same `AiVisibilityResult`
  rows that already existed — no new ingestion, no new provider calls, purely a read/aggregation
  change. This is the general shape of "engine" leaf-tasks in a batch like this: the batch's
  earlier tasks (562, and now 2934) do the expensive part (running samples, storing evidence);
  later tasks (2932, 2935) are mostly aggregation/presentation over already-durable data.

## Implications for Jengo

- **Sibling task 2932** (composite score) can reuse the same median+spread-confidence pattern
  for combining ACROSS 2934/2933/2930's separate sub-scores, not just within one prompt/provider
  group — the same "confidence = 100 - avg spread" formula generalizes to "confidence of the
  composite = 100 - avg spread across the sub-scores being combined," as long as each sub-score
  is normalized to the same 0-100 scale first.
- **Sibling task 2935** (report UI) should treat `AiVisibilityMatrixRow.Receipts` as the
  ready-made source for "per vraag de echte opgeslagen antwoorden" — no new evidence-storage
  work is needed there, only rendering.
- **General pattern for this batch:** when a task's acceptance criteria says "the report shows
  X" but the actual report-building task is a still-open sibling, don't block — extend the
  closest existing consuming surface and name the scope call explicitly (PR body + ClickUp
  comment + a deliberately-not-maxed `implementation_confidence`), so a reviewer or the sibling
  task's own implementer can redirect cheaply instead of the leaf task stalling in `needs input`
  waiting for a sibling that may take days to land.

## Connections to Existing Knowledge

- `seo-god-super-scan-batch-2930-2938-implicit-build-order-no-formal-dependency.md` — the batch
  overview this task is one leaf of; confirms 2934 was independently buildable (no blocker).
- `stalled-design-decision-gate-resolve-with-documented-default-749.md` — same "implement the
  reversible default, document the reasoning, don't block" family of scope call, applied here to
  an inter-task (not inter-person) ambiguity.

## Actionable Takeaway

For statistics on a small-cardinality categorical score, don't guess confidence thresholds —
check whether the score's own discretization already bounds the spread to a small enumerable
set, and map directly off that set. For "leaf engine task, consuming report task still open"
situations in a batch, ship the engine against the best existing surface and document the scope
call rather than blocking on the sibling.

## Update 2026-09-07 — task 2933 confirms the pattern, adds a concrete IAuditChecker recipe

Task 2933 (NL-entity/trust-signal deelscore: KvK, GBP link, NAW consistency, WhatsApp
ContactPoint, privacy/cookie policy) hit the exact same situation as 2934: the composite scan
(2932, PR #859) was still open/unmerged at implementation time. Same resolution — ship against
the closest existing MERGED surface (here: `TechnicalAuditService`'s `IAuditChecker` pipeline,
not the AiVisibility dashboard 2934 used) rather than stacking a second PR on #859.

**Reusable recipe for adding a brand-new scored category to `TechnicalAuditService` with zero
risk to existing categories:**
1. Add one value to `AuditCategory` enum (`SEOGod.Core.Models.Enums`).
2. Add one nullable `double? XScore` to `AuditRun`, wire it into `TechnicalAuditService.RunAsync`
   via `ScoreFor(issuesByCategory, AuditCategory.X)` and fold it into the `OverallScore` array —
   both are simple appends, no existing category's scoring math changes.
3. Write the checker as a plain `IAuditChecker` (`Category` + `CheckAsync(AuditContext, ct)` →
   `List<AuditIssueDraft>`) — no DB access needed unless the check needs a canonical fact beyond
   `Website`/`BusinessProfile` already on `AuditContext` (2933 added `AuditContext.BusinessIdentity`,
   populated read-only in `RunAsync`, mirroring the existing `BusinessProfile` wiring — same
   one-line-per-touchpoint shape).
4. Register the checker in `Program.cs`'s flat `AddScoped<IAuditChecker, X>()` list (no
   auto-discovery in this codebase).
5. `dotnet ef migrations add` the new column — additive-only, same shape every prior
   `AddXScore` migration in this repo already uses.
6. Surface the new field in `TechnicalAuditController`'s two anonymous-object DTOs (results +
   history endpoints) — both are plain inline `new { ... }` projections, not a named DTO class.
7. `TechnicalAuditPage.tsx`'s `CATEGORIES` array + `scoreKeyByCategory` map are the ONLY frontend
   touchpoints needed — every tab, issue filter, history-comparison row, and PDF category grouping
   (`AuditReportPdfService` groups by `run.Issues.GroupBy(i => i.Category)`, fully generic) already
   iterates generically over these two structures. Confirmed zero other per-category hardcoding
   exists anywhere in the controller, PDF service, or page component.

This is a lower-risk, more end-to-end-scored insertion point than 2934's dashboard extension —
worth defaulting to THIS pattern (not the AiVisibility-dashboard one) for any future Super-Scan
leaf task whose check is a page-content/schema audit rather than an AI-answer-layer measurement.
