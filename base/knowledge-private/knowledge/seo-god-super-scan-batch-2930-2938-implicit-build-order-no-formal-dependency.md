---
title: SEO God Super-Scan batch (tasks 2930-2938) has an implicit build order the formal `dependencies` field never encodes
source: task 2938 (JengoWork board 5, TODO session, 2026-09-06)
type: discovery
date_integrated: 2026-09-06
tags: [jengowork, task-dependencies, seo-god, batch-tasks, prose-declared-predecessor]
relevance_to_jengo: a whole batch of 9 freshly-created sibling tasks (2930-2938) shares one product goal and each later task assumes an earlier sibling's deliverable already exists as a callable surface — every one of them will independently hit this same block unless flagged up front
---

# Super-Scan batch (2930-2938) implicit build order

## Core Claims

1. Tasks 2930-2938 on JengoWork board 5 (SEO God) are all titled `[Super-Scan] ...` and share
   one identical opening paragraph citing an "AI Visibility Program 06-09" plan
   (`jengo-knowledge-private\proposals\2026-09-ai-visibility-program\PLAN.md`) that does **not
   exist anywhere in this repo** — confirmed via `find`/`Glob`, no `proposals/2026-09-ai-visibility-program`
   directory. This matches the already-documented "uncommitted proposals path" gap
   (`jengo-agi-no-db-plus-multi-agent-conflict-skill-missing-1962.md`, reconfirmed on task 2944)
   — background only, not itself a blocker for individual tasks in the batch.
2. The batch has a real internal dependency graph that is nowhere in the formal `dependencies`
   array of any of the 9 tasks (confirmed empty on 2938's own GET). Task 2932 ("Composite
   publieke scan-endpoint met GEO-score en permanente rapport-URL") is the orchestrator every
   downstream task assumes exists: 2935 (report UI), 2936 (one-click fixes), 2937 (cost
   controls), and 2938 (jengo-agi scheduling/alerting) all describe wiring INTO "de composite
   scan" (definite article, singular — referring to 2932's own deliverable, not something each
   task builds itself). 2932 in turn composes 2930 (Gemini/Claude providers), 2931
   (auto-prompt generation), 2933 (NL-entity subscore), 2934 (GEO-score engine).
3. As of this session all 9 tasks are still `todo`, none has a worktree or PR (`git worktree
   list` on both `seo-god` and `jengo-agi` base repos — no `-2930` through `-2938` suffix
   anywhere), and no session has touched any of them (`grep` of `reflection.log.md` for the IDs
   returns nothing). This is a from-scratch dispatch, not a re-queue.
4. The existing `FreeScanController`/`FreeScanJobService` in `seo-god` (backend/SEOGod.API) is
   the CURRENT scan surface — but it is only the basic tech-audit layer (structured-data
   coverage, opportunities list). It has no AI-answer-layer, no GEO-score, no 4-engine
   sampling, no permanent report URL. It is explicitly what task 2932 is meant to extend
   ("Breid de anonieme FreeScan-flow uit tot een composite run"). Grepping for `CompositeScan`/
   `GeoScore` across the whole seo-god backend returns zero hits — confirming 2932's scope is
   entirely unbuilt, not just unlinked.
5. The existing brand-radar trend/alert endpoints (task 562, `AiVisibilityController`,
   `BrandSignalsController`) DO already exist and are reusable once wiring is possible — task
   2938's own text explicitly notes this ("trendopslag ... bestaan al"), correctly
   distinguishing what's reusable from what's missing.

## Mechanism / Why the existing PROSE-DECLARED PREDECESSOR check almost missed this

The TODO-dispatch prompt's existing "PROSE-DECLARED PREDECESSOR" check looks for explicit
phrases naming a task ID or an unambiguous phrase like "HARD PREDECESSOR"/"depends on"/"gated
on". Task 2938's own text contains none of those — the dependency is only visible from (a) the
shared `[Super-Scan]` title prefix implying a batch, (b) the definite article "de composite
scan" implying a specific, singular, other deliverable rather than something to build inline,
and (c) actually reading every sibling task's title+description to confirm 2932 is that
deliverable and is still unbuilt. A keyword grep alone (looking for "predecessor"/"depends on"/
task-ID citations) would NOT have caught this — it required fetching the whole board list
(`GET /list/<id>/task`) and reading titles for the shared prefix + overlapping scope language.

## Implications for Jengo

- Any session dispatched to 2930, 2931, 2933, 2934 (2932's own inputs) can proceed independently
  — they're genuine leaf-level building blocks with no forward reference to 2932.
- Any session dispatched to 2932 itself is the correct starting point — no blocker, should
  proceed to implement the composite orchestrator (though it will want 2930/2931/2933/2934's
  outputs to be feature-complete rather than build them inline; a partial/stubbed version could
  unblock 2932 sooner if needed).
- Any session dispatched to 2935, 2936, 2937, or 2938 will hit the exact same block this session
  found: `de composite scan` (2932) does not exist yet. Each should independently confirm 2932's
  live status before implementing (`GET /task/2932`) rather than assuming it's still blocked from
  a stale read — 2932 can ship while this doc is still fresh.

## Connections to Existing Knowledge

- `jengo-agi-no-db-plus-multi-agent-conflict-skill-missing-1962.md` — same missing
  `proposals/2026-09-ai-visibility-program/PLAN.md` path gap, reconfirmed a third time.
- `duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated.md` — a related but
  distinct pattern (sibling ticket already diagnosed, diagnosis never propagated); this doc is
  the same family (batch of tasks, one has the real answer) but for a genuine build-order
  dependency rather than a duplicate/overlap.

## Update 2026-09-06 — task 2932 shipped

PR #859 (`owner/seo-god`, branch `feat/2932-composite-scan`) ships a real, working
`POST/GET/claim /api/composite-scan` — status is `review`, not `todo`, as of this update. See
`seo-god-composite-scan-ephemeral-website-pattern-2932.md` for the implementation pattern used
(reuses LightweightCrawlerService + BrandEntityAuditService + the existing OpenAI/Perplexity
IAiVisibilityProvider; a new NapEntitySignalExtractor covers a same-site NAP check only, not the
external directory/KvK cross-check task 2933 still owns). Any session dispatched to 2935-2938
should re-`GET /task/2932` rather than assuming it's still unbuilt — but note PR #859 is not yet
merged, so "the composite scan" exists on an open PR/branch, not yet on `develop`.

## Actionable Takeaway

When a task's title carries a shared batch prefix (e.g. `[Super-Scan]`, `[Epic-X]`) and its own
description references "the X" (definite article) rather than describing X's construction
inline, fetch the WHOLE board/list and read every same-prefix sibling's title+description before
implementing — the real predecessor is very likely one of them, even with zero formal
`dependencies` entries and no explicit "depends on" phrase.

## Update 2026-09-07 — task 2931 shipped, confirms the "leaf task" prediction and surfaces a
NEW duplication risk this doc didn't originally call out

PR #861 (`owner/seo-god`, branch `feature/2931-prompt-set-generator`) ships
`PromptSetGeneratorService`: crawl a bare URL via `LightweightCrawlerService`, detect
brand/category/language, generate 10 buyer-style questions via one `OpenAIService` call, with a
deterministic fallback. New unauthenticated `POST /api/prompt-set-generator`. Confirms the
"genuine leaf-level building block" prediction above — 2931 had zero forward dependency on 2932
and proceeded independently with no blocker.

New finding this doc's original scan missed: `CompositeScanJobService.GeneratePromptsAsync`
(shipped by 2932's own PR #859, still unmerged as of this update) already has its own **inline,
near-duplicate** prompt-generation implementation — same system-prompt shape, same
`OpenAIService.CompleteAsync` call, same JSON-array-with-line-fallback parser
(`CompositeAnswerLayerPromptParser`), independently written before 2931 existed. This is exactly
the kind of duplication task 577's own description warns against ("niet dupliceren") but for a
*sibling* task's inline code, not an already-shipped shared service — the original batch scan
only looked for forward references ("uses the composite scan"), not backward ones (a leaf task's
own service silently reimplementing what a same-batch sibling's task will need). 2931's PR
deliberately did NOT refactor `CompositeScanJobService` to call the new shared service, to avoid
editing #859's in-flight branch — that refactor is now real, concrete follow-up work once #859
merges: replace `CompositeScanJobService.GeneratePromptsAsync`/`DefaultPrompts`/
`CompositeAnswerLayerPromptParser` with a call to `PromptSetGeneratorService.GenerateFromUrlAsync`
(adapting `CompositePromptSuggestion` from `GeneratedPrompt`).

Takeaway for a batch with an implicit build order: after a leaf task ships, re-scan sibling
tasks/PRs for inline logic the leaf's new shared service could have replaced, not just for
forward "depends on the orchestrator" references — a leaf and an orchestrator built concurrently
can each solve the same sub-problem independently before either lands.

## Update 2026-09-07 — task 2933 shipped, confirms the deferred-wiring pattern held up under
review

PR #862 (`owner/seo-god`, branch `feature/2933-nl-entity-trust-signals`) ships
`NlTrustSignalsChecker`: KvK/BTW number detection, a Google Business Profile link check, NAW
consistency (reusing `NapNormalizer.NamesMatch`/`AddressesMatch`/`PhonesMatch` against the site's
canonical `BusinessIdentity`, exactly as the task asked), a WhatsApp/phone schema.org
`ContactPoint` check, and privacy/cookie policy findability — each failed check ships a concrete
fix suggestion, wired as a new `AuditCategory.NlTrustSignals` scored into the existing Technical
Audit's `OverallScore` aggregate. Reviewed and merged same-day: build clean, 921/921 backend unit
tests (8 new), 1065/1065 legacy tests unaffected, every helper call independently traced against
the real codebase (not just trusted from the PR's own claim).

Confirms the deferred-wiring disclosure this doc's own Phase 0 update already predicted was
coming: the task's own acceptance text says the deelscore belongs "in de composite scan," but
task 2932's PR #859 is still open/unmerged, so 2933 shipped against the Technical Audit instead
(the closest existing MERGED surface) and left the composite-scan wiring as a named follow-up.
Verified live rather than trusting the claim: `gh pr view 859` confirmed still OPEN at review
time, and `gh pr diff 859 | grep -n 2933` confirmed PR #859's own `NapEntitySignalExtractor`
already has an explicit code comment reserving "task 2933's scope" for this exact fuller
KvK/NAW/WhatsApp/privacy checklist to replace it once #859 merges — the deferral was genuine, not
an excuse to skip acceptance criteria. Reviewer takeaway for the rest of this batch (2935-2938):
this same deferred-wiring shape (ship against the best current merged surface, disclose the real
open-PR blocker, let the orchestrator's own reserved-scope comment corroborate it) is a legitimate,
now twice-confirmed pattern for this batch — don't treat "acceptance criteria says X, but PR ships
Y instead" as an automatic CHANGES REQUESTED without first checking whether X's actual prerequisite
is a named sibling task that is itself still unmerged.
