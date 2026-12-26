---
title: SEO God has a THIRD seoScore producer (ContentScorerService) and the Step-7 SeoScoreComposition targets it - the plugin sidebar, not the dashboard editor (task 307, PR #722 review)
source: JengoWork task 307 (SEO God board 5), PR #722 review, 2026-08-26
type: discovery
date_integrated: 2026-08-26
tags: [seo-god, architecture, scoring, velocity, review, qa-bounce, opt-in-wiring-gap]
relevance_to_jengo: prevents a future agent from wiring SeoScoreComposition into the wrong scorer, and names the review rule for a two-part QA bounce answered by a one-part PR
---

# SEO God's third seoScore producer, and where the Step-7 composition actually plugs in

## Core Claims

1. `seo-god-two-separate-blog-quality-scoring-systems.md` (task 553) named two scorers
   (`BlogPostQualityScorer` generation gate, `ContentScoringService` AI editor widget). There is a
   THIRD: `ContentScorerService` (`backend/SEOGod.Services/SEO/ContentScorerService.cs`), the
   deterministic 8-factor weighted average (title 15 / meta 10 / keyword 20 / depth 15 /
   readability 10 / links 10 / images 10 / headings 10), exposed by `ContentScorerController`
   as `POST /api/content-scorer/analyze`.
2. Its live consumers are NOT in the dashboard frontend: a repo-wide grep finds only the
   WordPress plugin Gutenberg sidebar (`wordpress-plugin/seo-god/assets/js/content-scorer.js`
   via the WP REST proxy `seo-god/v1/content-scorer/analyze`) and the Payload plugin
   (`payload-plugin/src/hooks/contentScoreHook.ts`, `src/endpoints/index.ts`). The dashboard
   blog editor's "SEO" gauge (`ContentScoreCard.tsx` -> `POST /api/content/score`) is scorer #2,
   the AI one.
3. Step 7's `SeoScoreComposition` (PR #487) and `docs/SEO_SCORE_COMPOSITION.md` section 3 define
   "existing seoScore" as scorer #3 (`ContentScorerService.Analyze(input).Score`). So "wire the
   composition into the live path" means: the WP plugin sidebar (backend field + plugin JS +
   proxy passthrough), plus a product decision on whether the dashboard's AI gauge should blend
   IG at all. It is not a one-line DI fix. As of 2026-08-26 `SeoScoreComposition` has zero
   callers outside tests (registered in Program.cs:448 only). Tracked as JengoWork task 787.
4. The publish-gate half IS live after PR #722: `VelocityGuardService.BuildContextAsync` loads the
   candidate post + last `TemplateLookbackPosts` PUBLISHED posts' `StructuralFingerprint`s, runs
   `SEO.InformationGainRule.Evaluate`, stashes `VelocityContext.InformationGainResult`, and the
   synchronous `Velocity.Rules.InformationGainRule` reads it. Consumer: `POST /api/blog/{id}/preflight`
   (PrePublishGatePanel / BlogEditPage final preflight). `EvaluatePreviewAsync` (blogPostId 0)
   degrades to the "not evaluated" stub by design.
5. Review rule that came out of this: the 2026-08-26 QA bounce on 307 named TWO gaps ("wire the
   real rule + composition into the live path"). The implementing session fixed the rule, and its
   AGENT_PROGRESS entry said "Left: nothing for this task's own scope". On review, diff the fix
   against the bounce comment's own list, never against the PR's self-assessment. When the
   unfixed half is a real product decision (which scorer, which UI) rather than a mechanical
   gap, approve on the tested half and file the remainder as its own task with the evidence
   (call sites, doc section, the open decision) so the tester does not re-bounce blind.

## Key Relations

- Velocity step chain in this repo repeatedly ships a service "correctly" and leaves the caller
  to a step that never wires it: 298 (`VelocityAlertService`, never called), 305
  (`VelocityWidget` mounted in dead `Dashboard.tsx`), 308 (`TopicalFocusRule` stub bound as
  `IVelocityRule`, fixed in #714), 307 (`InformationGainRule` stub, fixed in #722; composition
  still unwired -> 787). Same family as [[opt-in-wiring-gap-cluster]].
- The stub-vs-real name collision (`SEOGod.Services.SEO.InformationGainRule` vs
  `SEOGod.Services.Velocity.Rules.InformationGainRule`, same for `TopicalFocusRule`) is the
  mechanism: Program.cs registers both, only the stub is an `IVelocityRule`, and a grep for the
  class name looks "wired". Check which namespace the `IVelocityRule` registration names.
- Both #714 and #722 were opened within an hour of each other and add a parallel ctor param /
  context field / test helper in the same 4 files -> 5 mechanical conflicts, keep-both, then the
  stub-count assertion in `Preflight_Pass_ReturnsAllSixRuleReasons` needs re-deriving
  (Indexation-no-GSC + TopicalFocus-test-default-Bypass = 2), not inheriting from either side.

## Implications for Jengo

- Any "seoScore" task in seo-god: grep THREE class names (`BlogPostQualityScorer`,
  `ContentScoringService`, `ContentScorerService`) and trace the endpoint to its real consumer
  (dashboard vs WP plugin vs Payload) before deciding where a change is visible.
- For a QA bounce that lists N gaps, the review checklist is the bounce comment, not the PR.

## Connections to Existing Knowledge

- [[seo-god-two-separate-blog-quality-scoring-systems]] - this doc adds the third producer.
- [[seo-god-velocity-alert-service-shipped-unwired-298]], [[seo-god-velocity-widget-mounted-in-dead-code-component-305]] - same shipped-but-unwired family, same umbrella.
- [[review-multi-bounce-ticket-advances-when-followups-fully-cover-remainder-869ebn58p]] - the "approve when the remainder is verifiably tracked" precedent applied here.
- [[stacked-pr-on-merged-predecessor-stale-diff-plus-concurrent-merge-gap-657]] - sibling merge-behind pattern.

## Actionable Takeaways

- Composition wiring for IG = task 787: `ContentScorerController.Analyze` (add IG + composite
  fields, keep legacy `score`), `content-scorer.js` render, proxy passthrough, and the owner's call
  on the dashboard AI gauge.
- When reviewing a velocity-step PR, verify the `IVelocityRule` registration's namespace, not
  the presence of a class with the right name.
