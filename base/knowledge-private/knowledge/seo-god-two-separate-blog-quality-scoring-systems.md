---
title: SEO God has two separate, similarly-named blog-quality-scoring systems
source: task 553 (Reweight blog quality scorer from word count to answer quality), PR #675
type: discovery
date_integrated: 2026-08-21
tags: [seo-god, architecture, scoring, gotcha]
relevance_to_jengo: prevents a future agent from editing the wrong scorer, or assuming a UI
  change is needed/already exists when it isn't, on any task that says "blog quality score"
---

# SEO God has two separate blog-quality-scoring systems

## Core Claims

1. `BlogPostQualityScorer` (`backend/SEOGod.Services/AI/QualityScorer/BlogPostQualityScorer.cs`)
   is a deterministic (now partly LLM-assisted, task 553) pre-publish **gate**. It runs exactly
   once, inside `BlogPostGeneratorService.GeneratePostAsync`, right after AI generation, and its
   only output is a `ContentQueueItem` row (`auto_approve` / `pending` / rejected-and-not-queued)
   consumed by `ContentReviewController`. Nothing in the frontend currently renders this queue.
2. `ContentScoringService` (`backend/SEOGod.Services/ContentScoringService.cs`, task 869ceckam)
   is a completely separate, GPT-4o-powered **live editor widget**: SEO/Readability/Engagement,
   each 0-100, plus suggestions. It's called on a 2s debounce from `BlogEditPage.tsx`'s
   `ContentScoreCard` and gates the Publish button directly in the UI (red/disabled below 70).
3. Both systems independently compute word count / keyword density / readability-ish signals
   with different formulas, and both have their own prompt file
   (`Prompts/AnswerQualityPrompt.cs` vs `Prompts/ContentScoringPrompt.cs` post-553). They do NOT
   share code, a DB row, or a score. A task that says "the blog quality score" without a file
   reference is ambiguous between the two.
4. `ContentReviewController.GetQueue` (`GET /api/content-review/website/{id}`) — which returns
   `BlogPostQualityScorer`'s breakdown JSON — has **zero frontend consumers** as of 2026-08-21.
   The approve/reject/bulk-approve endpoints exist and work, but no page calls them. A task
   asking to make the quality-gate breakdown "visible" is really asking to build a net-new
   review-queue page, not to wire up an existing one.

## Key Relations

- `BlogPostGeneratorService.GeneratePostAsync` → `BlogPostQualityScorer.ScoreAsync` → `ContentQueueItem` → `ContentReviewController` (API exists, UI doesn't).
- `BlogEditPage.tsx` → `ContentScoreCard` → `ContentScoringService.ScoreAsync` → publish-button gate (UI exists, fully wired).
- Both were extended by unrelated tasks that could easily have collided: 869ceckam built the
  editor widget; 553 reworked the generation-time gate. Neither touched the other's files.

## Implications for Jengo

- Before editing "the blog quality/content score" in this repo, grep both class names
  (`BlogPostQualityScorer` and `ContentScoringService`) and check which one the task's own
  "Files to Check" list actually names — don't assume they're the same system or that fixing
  one fixes UI copy for the other.
- If a future task's acceptance criteria says something like "quality score visible in the
  review UI" for `BlogPostQualityScorer`'s output specifically, that's net-new frontend work
  (a `/content-review` page consuming the existing, unused `ContentReviewController` endpoints),
  not a wiring fix — flag it honestly as a bigger scope item rather than quietly claiming it's
  covered because "the data is in the API response."

## Connections to Existing Knowledge

- Sibling pattern to [[stale-comment-claiming-shared-content-locates-missing-wiring]] — here the
  gap isn't a stale comment but a same-named-concept trap between two genuinely separate systems.

## Actionable Takeaways

- Grep for both scorer class names on any "blog quality" task before touching either file.
- Treat "make X visible where the score is shown" as potentially requiring new frontend work if
  a quick grep shows no existing consumer of the relevant API endpoint.

## Update 2026-08-26 (task 307 review)

There is a THIRD producer this doc missed: `ContentScorerService` (deterministic 8-factor weighted average, `POST /api/content-scorer/analyze`), consumed by the WordPress plugin sidebar and the Payload plugin, not the dashboard. It is the "existing seoScore" that Step 7's `SeoScoreComposition` is documented to blend with. See [[seo-god-third-seoscore-producer-composition-targets-plugin-sidebar-307]].
