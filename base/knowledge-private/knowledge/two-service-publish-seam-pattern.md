---
title: Two-Service Publish-Seam Pattern (SEO God WP audit, 869d7xu12)
source: Step 2 of pSEO velocity integration umbrella (ClickUp 869d7x2fn) — read-only audit of seo-god backend
type: pattern
date_integrated: 2026-05-10
tags: [codebase-pattern, architecture-smell, intercept-seam, audit, dotnet, wordpress, seo-god]
relevance_to_jengo: When a task description hypothesizes "single seam" for cross-cutting writes, verify by scanning ALL parallel service paths AND inline HTTP calls in controllers — not just the named interface.
---

# Two-Service Publish-Seam Pattern

## Core Claims

1. **A task description's "probably one seam" hypothesis is a hypothesis, not a finding.** The Step-2 description (`869d7xu12`) said "Identify the smallest set of seams where a single guard call can intercept all writes (probably `WordPressService.*` methods)." That single-seam hypothesis was wrong. Half the writers go through a sibling service, and one writer bypasses both.

2. **The seo-god backend has two parallel WordPress write paths, not one:**
   - `IWordPressService` (REST API + plugin proxy): 8 writer methods, called by `BlogController.PublishPost`, `SEOController.ImplementSuggestions`, `BatchFixController.ExecuteBatchFix`, the `FAQGeneratorService` loop, and the registered Hangfire publish jobs.
   - `IWordPressSyncService` (plugin endpoints via its own `_httpClient.SendAsync`): 10 writer methods, called by `WordPressSyncController` (every method), `ContentReviewController`, `UrlsController` (FAQ paths), `KnowledgeBaseController.Sync`, `FaqAppearanceController`, `CategoriesController.SyncArticleTaxonomy`, `FreshnessController.ConfirmRefresh`, and the `SyncRetryService` retries. **It does not delegate to `IWordPressService`.**

3. **There is one in-controller HTTP bypass:** `CategoriesController.SyncCategoryToWordPress` (`backend/SEOGod.API/Controllers/CategoriesController.cs:262`) constructs an `HttpRequestMessage` and calls `client.SendAsync` to `/wp-json/wp/v2/{taxonomy}` directly. It pre-dates the corresponding sync-service method and was never refactored to use it.

4. **Two duplicate Hangfire jobs publish the same scheduled posts:** `AutoPublishJob` runs every 15 min; `AutoPublishScheduledPostsJob` runs every 5 min. Both call `IWordPressService.CreatePostAsync`/`UpdatePostAsync` against `BlogPosts WHERE ScheduledPublishAt <= now`. They will double-fire any guard policy unless reconciled.

5. **Two latent (unregistered) writers exist in code:** `PublishingQueueService` and `AutomaticPublishingService`. Neither is `AddHostedService`'d in `Program.cs`. They are dead today but will activate any guard byte-policy mismatch the day someone wires them up.

## Key Concepts

- **Single-seam hypothesis:** the assumption that all writes funnel through one service interface; cheap to install one decorator there.
- **Parallel service path:** a sibling service that talks to the same external system through its own HTTP client, so wrapping the canonical service misses it.
- **In-controller bypass:** a controller that constructs `HttpRequestMessage` inline and calls `IHttpClientFactory.CreateClient().SendAsync(...)`, bypassing every service-layer interface.
- **Latent writer:** writer code that compiles and is registered as a service, but is not started by any background-host registration. Looks dead; will become active if wired.

## Key Relations

- `Single-seam hypothesis` ⇒ tempts you to skip the parallel-path scan.
- `Parallel service path + in-controller bypass + latent writer` ⇒ minimum 3-axis scan needed before claiming "all writers covered".
- `Hangfire RecurringJob duplicates` ⇒ double-billing under any per-time-window guard.
- `_httpClient.SendAsync(HttpRequestMessage)` in business code (vs. typed wrapper methods) ⇒ structural marker that this code is not on the canonical seam.

## Architecture / Mechanism

How to find every WP-write path in a similar codebase, in order:

1. Grep `interface IWordPress*Service` to find the canonical writers.
2. Grep `_httpClient\.(Post|Put|Patch|Delete)Async|httpClient\.SendAsync|client\.SendAsync` across the entire backend (controllers + services + background). Anything inside an HTTP-write context that is not in the canonical writer file = a bypass or sibling writer.
3. Grep registered-service callsites: `_wordPressService\.(Create|Update|Delete|Upload)`, `_syncService\.`, etc.
4. Grep Hangfire job registrations (`RecurringJob.AddOrUpdate`, `BackgroundJob.Enqueue`) and `AddHostedService`. Cross-check against every class in `Background/`.
5. Inspect `IWordPressSyncService.UpdateSeoMetaAsync(int pageId)` — interface methods that are *declared* but write to a DIFFERENT entity than a similarly-named method on the other interface (here: `Page` vs. `BlogPost`) often hide an extra path.

## Implications for Jengo

- **For audit-style tasks ("inventory all X"):** never trust the task description's "probably one seam" hint. Treat it as one *hypothesis* among several; explicitly enumerate "what if the seam isn't one?" and grep for the disconfirming evidence first.
- **For Step-4-style implementation tasks:** when wrapping with a decorator, check whether the interface composition gives full coverage. A decorator on `IFooService` that delegates to `IFooService` only catches what flows through `IFooService`. Sibling services and inline HTTP in controllers are invisible to it.
- **For codebase reviews:** an interface that fans out 10 writer methods plus a sibling interface that fans out 10 more is a structural smell — usually the result of a feature added before the canonical writer existed, then never refactored. Worth flagging to the reviewer.
- **General heuristic:** "one seam" is a finding, not an input. The audit produces the seam count.

## Connections to Existing Knowledge

- Connects to `physicist-check.md` skill — gap #1 (Material Grounding): "What is physically doing this?" applied to "what *actually* sends the HTTP request to WordPress?" produces a list of HttpClient callsites, not a list of interfaces. Interfaces are the map; HttpClient callsites are the territory.
- Connects to `expert-team-critique.md` — the "I think this is good" trigger fires on "I found the single seam" before it has been disconfirmed.
- Connects to the Soft-Layer Governance principle of Semantic Coherence: the *name* "publish entry-points audit" demands coverage of every entry point, not the convenient subset that goes through the canonical service.

## Actionable Takeaways

1. Add this scan order to any future audit-style task:
   1. Canonical interface methods.
   2. Sibling interfaces + their direct HTTP calls.
   3. Inline HTTP in controllers / services.
   4. Background-job writers (registered + latent).
2. When the task description offers a one-seam hypothesis, scan the disconfirming axes before writing the doc — the headline finding belongs at the top.
3. For wrap/decorate-style implementation tasks, draft the DI registration before writing the decorator code, so missing interfaces become obvious immediately.

## Knowledge Graph Additions

- node: `single-seam-hypothesis-trap` (audit anti-pattern) → caused-by: `task-description-hint-anchoring`
- node: `parallel-service-path` (architecture-smell) → instance-in: `seo-god/IWordPressSyncService`
- node: `inline-http-controller-bypass` (architecture-smell) → instance-in: `seo-god/CategoriesController.SyncCategoryToWordPress`
- node: `latent-writer-class` (architecture-smell) → instance-in: `seo-god/PublishingQueueService`, `seo-god/AutomaticPublishingService`
- edge: `audit-style-task` requires-scan-of `parallel-service-path` and `inline-http-controller-bypass` and `latent-writer-class`.
