---
title: SEO God — AIContentController.CreateDraftFromBrief was a seventh unguarded AI meta-description write path
source: JengoWork task 1324, PR #824 (owner/seo-god), review round 5
type: pattern
date_integrated: 2026-09-03
tags: [review-pattern, seo-god, meta-description-guard, parallel-implementation-path-ungated, no-regen-shortcut-endpoint]
relevance_to_jengo: extends the PARALLEL-IMPLEMENTATION-PATH-UNGATED check with the specific shape of a "skip AI regeneration, use the cached draft as-is" endpoint sitting beside an already-guarded "regenerate via AI" endpoint — the guard lives in the generator service, and any sibling endpoint that bypasses the generator silently loses it too.
---

# SEO God — AIContentController.CreateDraftFromBrief was a seventh unguarded AI meta-description write path

## Core Claims

1. Task 1324 (PR #824) reached review round 5 on the same PR. Rounds 1–4 fixed six independent
   write paths (`MetaDescriptionGuard`/`AuditFixService`, `PageAdvisorService`,
   `BlogPostMetaGeneratorService`, `SEOController.ImplementSuggestions` + `SEOAnalysisAgent`'s
   prompt source). Round 5 found a seventh: `AIContentController.CreateDraftFromBrief`.
2. `AIContentController` has two sibling endpoints that both turn a `ContentBrief` into a
   `BlogPost`: `GenerateFromBrief` (line ~392, calls `_blogGenerator.GeneratePostAsync`, which is
   correctly guarded — `BlogPostGeneratorService.cs:122` already runs `MetaDescriptionGuard`) and
   `CreateDraftFromBrief` (line 413, doc-commented "no AI regeneration — uses outline as
   scaffolding"). The second one parses `metaDescription` directly out of
   `ContentBrief.BriefJson` (raw AI JSON, persisted unmodified at controller-create time) and
   writes it straight to `post.MetaDescription` (line 493) with zero guard call.
3. Reachable live: `ContentBriefPage.tsx:173` calls `POST
   /api/ai/content-brief/{briefId}/create-draft` from a real UI button.
4. Downstream, `WordPressService.UpdatePostAsync` (the normal publish path) does re-run
   `MetaDescriptionGuard` before the live WordPress push — but same as round 4's finding, the
   app's own `BlogPost.MetaDescription` DB record (shown in the post editor before publish) stays
   raw and dirty regardless.

## Key Concepts

- **A guard living inside a generator service protects only callers that go through that
  service.** `MetaDescriptionGuard` was correctly wired into `BlogPostGeneratorService` (the AI
  regeneration path), but a sibling endpoint explicitly built to skip regeneration ("use the
  outline as scaffolding") reads the same underlying AI-produced JSON a different way, and
  inherits none of the first endpoint's protection.
- **Five straight review rounds each finding exactly one more path is a signal, not noise.** This
  codebase has no single choke point for "an AI produced this meta description, before it reaches
  any storage" — every new caller of an OpenAI JSON response needs its own explicit guard call,
  and a per-round grep-and-fix cadence is the correct way to close it out, not a sign the approach
  is broken.

## Architecture / Mechanism

Same PARALLEL-IMPLEMENTATION-PATH-UNGATED shape as round 4's finding
(`seo-god-seocontroller-implementsuggestions-unguarded-sixth-path-1324.md`) and task 1175's
Shopify/Medusa connector gap, but the specific variant here is "a no-regeneration shortcut
endpoint bypasses the already-fixed generator entirely" rather than "a second connector
implementation of the same interface method." The tell: two sibling controller actions producing
the same entity type (`BlogPost` from a `ContentBrief`), only one of which calls through the
guarded service layer.

## Verification method used

A repo-wide grep for `\.MetaDescription\s*=[^=]` across `backend/SEOGod.Services` and
`backend/SEOGod.API` (ripgrep doesn't support lookaround, so a trailing `[^=]` character class
was used instead of a negative lookahead to exclude `==`), then tracing every hit's value source
back to either a `MetaDescriptionGuard.EnsureWithinLimit` call or a raw AI/JSON parse. This
surfaced the gap in under 10 tool calls once the branch's worktree was already available locally
(no need to re-clone — `git worktree list` in the repo's base checkout showed a worktree already
synced to the PR's exact head SHA).

## Implications for Jengo

When a PR is on its Nth review round for the same "close every write path for field X" defect
class, don't just re-verify the paths already named in prior review comments — re-run the same
grep sweep fresh each round. A field with 6 already-found independent write paths in one PR is
strong evidence more exist; treating "the previously-flagged paths are now fixed" as sufficient
for approval, without an independent fresh grep, is how a 7th (or 8th) path ships.

## Connections to Existing Knowledge

- `knowledge/seo-god-seocontroller-implementsuggestions-unguarded-sixth-path-1324.md` (round 4,
  same PR, same defect class)
- `knowledge/review-parallel-implementation-path-ungated-869ebn59q.md` (origin of this check)
- `knowledge/seo-god-iwebsiteconnector-length-guard-wordpress-only-1175.md` (same repo, same
  check, different field-write scenario)
- `knowledge/review-sibling-save-path-shares-unfixed-bug-869eed1d8.md` (closely related but
  distinct: that check is about the SAME save-gate bug duplicated across independently-written
  UI components; this one is about a shared guard living in a service layer that a sibling
  controller action simply never calls into)

## Actionable Takeaways

- If task 1324 comes back for a round 6, re-run the grep sweep fresh rather than trusting the
  cumulative "6 paths fixed" narrative — a memory note in the assistant's own project memory now
  says to check for an eighth path specifically.
- Worth considering, as a structural fix rather than continuing to whack-a-mole individual call
  sites: a single choke point on `BlogPost`/`Page`/`Product` entity save (e.g. an EF `SaveChanges`
  interceptor, or a value object wrapping `MetaDescription` that runs the guard in its setter)
  would make this whole class of bug structurally impossible instead of requiring per-caller
  discipline. Not proposed as a blocking requirement on this task, but worth flagging to the owner
  if an 8th path is found.
