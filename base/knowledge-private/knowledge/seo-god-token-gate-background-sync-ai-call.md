---
title: Gating token costs for an AI call buried inside a background sync pipeline (not an HTTP endpoint)
source: JengoWork task 204 / ClickUp 869ecxezn, SEO God, 2026-08-12
type: pattern
date_integrated: 2026-08-12
tags: [seo-god, token-economy, wordpress-sync, background-jobs, ai-cost-gating]
relevance_to_jengo: SEO God's token economy will keep growing new AI side-effects that don't live behind a clean HTTP action — this is the reusable shape for gating those.
---

# Gating token costs for an AI call buried inside a background sync pipeline

## Core Claims
1. SEO God has two distinct token-gating mechanisms already: (a) `TokenValidationMiddleware` + `[RequiresTokens]` attribute for HTTP endpoints, and (b) manual `ITokenBalanceService`/`TokenCostService` calls inline in a controller action when the middleware's count-multiplier logic can't express the cost (e.g. `FaqsController.GenerateBulk`, `ChangeProposalsController.Accept`).
2. A third shape exists and wasn't previously documented: an AI call that happens deep inside a service method invoked from *multiple* call sites — some HTTP, some background retry jobs (`SyncRetryService`) — where neither the attribute nor a single controller-level manual gate can cover every path.
3. `FaqTranslatorService.TranslateFaqsAsync`, called from `WordPressSyncService.PushTranslatedFaqsAsync` during WP sync, was exactly this shape: reachable from `FAQGeneratorService`, three different `UrlsController` actions, and a background `SyncRetryService` retry — no single request context to hang an attribute on.
4. The fix: push the balance check + deduction down into the shared method itself (`PushTranslatedFaqsAsync`), keyed off `website.UserId` (available via the DB row, not the HTTP user claim) rather than `HttpContext`. This makes every call site — HTTP or background — pay correctly without duplicating the gate at each entry point.
5. Because the surrounding method already treated the whole operation as best-effort (wrapped in try/catch, logging warnings on failure rather than propagating), insufficient balance was made to `continue` past that one language rather than throwing — consistent with the method's existing failure philosophy, not a new one invented for tokens.
6. Deduction happens *before* the OpenAI call and is never refunded on a later failure — this mirrors the already-established convention in `ChangeProposalsController.Accept` ("a partially-successful AI call still burns upstream tokens"), so the new code didn't need to invent a policy, just follow the one already in the codebase.

## Key Concepts
- **HTTP-attribute gate**: `[RequiresTokens("ActionType", CountParameter = "...")]` + `TokenValidationMiddleware` — works only when the whole action is one HTTP request/response cycle.
- **Manual controller gate**: balance check + `DeductTokensAsync` written directly in a controller action — needed when cost depends on runtime data the middleware's simple route/query/body-count lookup can't reach.
- **Service-level gate** (new instance, this task): balance check + deduction pushed into a shared service method with multiple non-HTTP call sites — keyed off a DB-resident owner id, not `HttpContext.User`.

## Key Relations
- Service-level gate is a special case of manual gate — same primitives (`ITokenBalanceService.IsUnlimitedAsync` / `HasSufficientBalanceAsync` / `DeductTokensAsync`), just relocated to where the call sites actually converge instead of duplicated at each one.
- "Best-effort/non-critical" try/catch wrapping (already present for translation-push failures) generalizes naturally to "best-effort token gating": skip-and-log, don't hard-fail the whole surrounding operation.

## Architecture / Mechanism
```
WordPressSyncService.PushFaqsToWordPressAsync (public, many callers: HTTP controllers + FAQGeneratorService + SyncRetryService)
  -> PushTranslatedFaqsAsync (private, per non-default language)
       for each language:
         missing = FAQs without a stored FAQTranslation
         if missing.Count > 0:
           cost = TokenCostService.GetCost("FaqTranslation") * missing.Count
           if !unlimited && !HasSufficientBalance(website.UserId, cost): log warning, continue (skip this language)
           DeductTokensAsync(website.UserId, cost, ..., "FaqTranslation")   // before the paid call, no refund on failure
           IFaqTranslator.TranslateFaqsAsync(missing, code, name)          // the actual OpenAI (gpt-4o-mini) call
```

## Implications for Jengo
- When a future SEO God (or any other token-economy project) task asks "should background/internal AI call X cost tokens", check first whether X has a single HTTP entry point (attribute gate fits) or multiple entry points including non-HTTP ones (service-level gate is the right shape) before reaching for the attribute pattern by default.
- `website.UserId` (or the equivalent owner-id column) is the right identity anchor for a service-level gate — don't thread `HttpContext`/claims through a service that's also called from background jobs.
- Pricing AI-adjacent-but-cheaper operations (translation of already-generated content via a cheaper model) at a fraction of the original-generation cost is the existing convention (`FaqTranslation` = 5 vs `FaqGeneration` = 30) — look for an analogous "generate vs. transform existing content" cost ratio when pricing a new action type instead of guessing from scratch.

## Connections to Existing Knowledge
- Builds on the existing `ChangeProposalsController.Accept` deduct-before-paid-call, no-refund-on-failure convention (same codebase, not a new Jengo-wide pattern) — see `TOKEN_COST_IMPLEMENTATION.md` in the seo-god repo for the original attribute+manual gate design.
- Sibling task [[seo-god-token-balance-869ecwc0c-split-refined]] flagged the same underlying gap (FAQ translation costing nothing) from the dashboard-display angle; this task closed the actual pricing/enforcement decision.

## Actionable Takeaways
- Before implementing a new token-gated action, grep every call site of the underlying service method (not just the controller action the task description mentions) — a background retry job or a second controller path is easy to miss and would silently stay free.
- When a decision-ticket ("should X cost tokens?") gets a one-line "yes, you decide how" answer from the owner, that's a green light to price and implement in the same session — no need to re-ask for confirmation on the specific number as long as it's reasoned from existing cost ratios in the same config.
