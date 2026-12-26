---
title: SEO God token-balance "0" display is a free-tier gap, not a metering bug — but translation is genuinely unpriced
source: task 869ecwc0c (SEO God, 2026-08-03), surfaced by integration test 869ecw7x8
type: discovery
date_integrated: 2026-08-03
tags: [seo-god, token-balance, free-tier, billing, refinement-disposition]
relevance_to_jengo: recurring shape for "is this a display bug or a real gap" bug reports — verify each named symptom against its own code path rather than assuming one root cause explains all of them
---

## What happened

Integration test 869ecw7x8 found the SEO God dashboard showing a token balance of 0 for the a client project (POG) website, while FAQ generation (5x) and auto-translation (EN/DE) kept succeeding with no blocking. The filer's own hypothesis bundled two possible causes as one question: "is the display wrong (free tier / not linked to usage), or is the balance not being decremented — fix the display or activate the billing."

Investigation found these are **two unrelated findings**, not one bug with two possible explanations:

1. **FAQ generation**: legitimately gated by a *separate* per-website free-tier counter (`FreeTierService.cs:15`, `MAX_FREE_FAQS = 5`), tracked independently of the paid `TokenBalance` model. `TokenValidationMiddleware` checks `IFreeTierService.CanUseFreeTierAsync` *before* ever touching the paid balance (`TokenValidationMiddleware.cs:90-124`) — while free-tier remains, the paid balance never moves. The dashboard's `TokenBalance.tsx` only reads `/api/tokens/balance` and has no idea the free-tier counter exists (that data lives in a separate, unrendered-alongside component, `FreeTierStatus.tsx`). Saldo=0 is **factually correct**; the dashboard just never explains *why* generation still works. This is a pure UI/communication gap.

2. **Translation**: `FaqTranslatorService` (called from `WordPressSyncService` during WP sync, not from any HTTP controller action) has **zero** cost wiring anywhere — `TokenCostsConfig.cs` has no `Translation` field at all (confirmed by reading the class directly: `SiteImport`/`ProfileGeneration`/`ProfileEdit`/`FaqGeneration`/`BlogGeneration`/`SeoAnalysis`/`ImageGeneration`/`ContentOptimization` only), and it isn't gated by `TokenValidationMiddleware` either, because it's invoked deep in a background sync service, not behind a `[RequiresTokens]`-decorated endpoint. This is not "not decremented" (a bug in an otherwise-priced flow) — it was **never priced to begin with**, for any website, ever. Whether that's intentional (bundled free with FAQ generation) is a genuine product/billing decision, not a code fact to verify.

## Disposition chosen

Split rather than bundle:
- 869ecwc0c refined narrowly to the *actionable* UI fix (surface free-tier remaining count next to the paid balance) — no blocking decision needed, went straight to `refined`.
- Spun off a new task (869ecxezn, `needs input` from creation) asking the owner whether translation should ever cost tokens — cross-linked from a comment on 869ecwc0c, not baked into 869ecwc0c's own Technical notes as a blocker.

## Reusable pattern

When a bug report bundles "is X broken, or is Y the real explanation" as a single either/or question, don't assume investigation will resolve to one answer covering the whole report. Check each *named symptom* (balance display, generation success, translation success) against its own code path independently. If one symptom resolves to "legitimate, just needs better UI" (agent-doable, no decision needed) and another resolves to "genuinely never built, and building it requires a business call," don't force them into one ticket via the standard "open-decision → needs input" gate — that blocks the agent-doable part on an unrelated decision. Split: ship the actionable part as its own scoped `refined` ticket, and raise the decision as its own `needs input` ticket, cross-linked. This mirrors the review-phase "split tickets" pattern in `CLAUDE.md` (agent-doable PRs ship + review, human-only asks get a separate comment) — the same split logic applies one stage earlier, during backlog refinement.

## Cross-references

- `jengo-system-private/skills/clickup-refinement.md` — Phase 4 gate on open decisions in Technical notes (the case this pattern is an exception/refinement of)
- `CLAUDE.md` "Split tickets (some asks agent-doable, some human-only)" — the review-phase precedent for the same split logic
