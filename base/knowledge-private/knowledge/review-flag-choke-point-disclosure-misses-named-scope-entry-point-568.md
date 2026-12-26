---
title: A PR's own risk disclosure can miss the exact entry point the task named as in-scope
source: seo-god task 568 / PR #684 (multi-pass content pipeline), review round 3
type: pattern
date_integrated: 2026-08-22
tags: [code-review, feature-flag, background-job, scope-check, disclosure]
relevance_to_jengo: extends the existing review-protocol family of "flag defaults off, real gap only on activation" findings (ORTHOGONAL-DEFERRED-DECISION, DOD-ASSERTS-PRE-EXISTING-PROTECTION) with a check specifically for self-disclosed risk lists in a PR body
---

# A PR's own risk disclosure can miss the exact entry point the task named as in-scope

## Core Claims

1. When a new feature is threaded through an existing SHARED entry point via a config flag
   (rather than a brand-new isolated code path), the flag's blast radius is every existing
   caller of that shared method — not just the caller(s) the implementer had in mind while
   writing it.
2. A conscientious implementer who tests this honestly often finds and discloses the risk in
   the PR body ("if this flag is ever flipped on, endpoints X/Y/Z would block") — but that
   disclosure is itself a claim to verify, not a fact to inherit, because it was written from
   memory of "endpoints I touched" rather than a systematic grep of "every caller of the shared
   method."
3. The task's own Scope/Description section frequently NAMES a specific entry point ("bulk
   queue", "AI Blogs page") that must be wired via the new flag. That named entry point is
   exactly the one most likely to be missed by an ad-hoc disclosure, because it's usually a
   heavier, multi-item, background-adjacent-looking endpoint (e.g. "generate 5 posts from a
   plan") that doesn't read like "a synchronous HTTP action" the way a single-item endpoint
   does — even though it is one, and multiplies the blocking duration by its item count.

## Key Concepts

- **Shared choke-point wiring**: the correct architectural choice (thread `options.Use
  NewPath` / a config flag through one shared method every caller already goes through,
  rather than duplicating logic per-caller) is also what creates the blast-radius risk — every
  existing caller inherits the new behavior automatically, for better (no caller left unwired)
  and worse (no caller opted in deliberately either).
- **Disclosed-but-incomplete risk list**: a PR body naming 4 endpoints as "would block if flag
  flipped on" when a 5th, more severe one (a bulk multi-item generator) exists in the same
  codebase and goes through the identical code path.

## Key Relations

- Config flag defaults OFF + real gap only manifests on manual activation ⇒ same proportionality
  class as ORTHOGONAL-DEFERRED-DECISION / DOD-ASSERTS-PRE-EXISTING-PROTECTION: approve+merge on
  the PR's own tested scope, name the finding as a follow-up, don't block.
- Task's own Scope section names an entry point ⇒ that entry point is highest-priority to check
  against the PR's own disclosure, since it's the one criterion a human reviewer/tester will
  hold the PR to.

## Architecture / Mechanism

`ContentPipelineService` (8-pass humanized content generation) is wired into
`BlogPostGeneratorService.GeneratePostAsync` — the ONE shared method every content-generation
caller in the codebase already calls (`BlogController.GeneratePost`, `.GenerateFromPlan` [[the
task's own "bulk queue"]], `ArticleController`, `AIContentController`, `CompetitorsController`).
A `ShouldUseMultiPassPipeline()` gate checks a per-call override first, then falls back to a
global `ContentPipeline:Enabled` config flag (default `false`). This is architecturally correct
— exactly the "wire into existing generation entry points via configuration" the task asked for.

The PR body's own "Left for human QA" section disclosed: *"The ContentPipeline:Enabled flag also
gates several existing synchronous HTTP controller actions (BlogController.GeneratePost,
AIContentController, ArticleController, CompetitorsController) — if that flag is ever flipped to
true globally without also moving those call sites to a background job, those endpoints would
block for minutes... not fixed here (would mean restructuring 5 unrelated endpoints, out of
scope)."*

That list omits `BlogController.GenerateFromPlan` — the exact "bulk queue" the task's own Scope
bullet named, and whose own in-file code comment even reads `// Bulk queue (task 566)`. It loops
`GeneratePostAsync` sequentially per topic (default count 5) inside one synchronous HTTP request
handler — meaning flipping the flag on would make this specific endpoint block for roughly
5× as long as any of the 4 endpoints the implementer did name, entirely within one HTTP request
with a real timeout ceiling.

## Implications for Jengo

When reviewing a PR that wires a new expensive/slow code path behind a config flag threaded
through a pre-existing shared method:

1. Don't just check whether the PR's own "known risks" list is internally consistent — grep the
   codebase yourself for every caller of the shared method (`grep -rn "GeneratePostAsync("` or
   equivalent), independent of what the PR body already enumerates.
2. Specifically cross-check the task's own Scope/Description text for any named entry point
   ("bulk queue", "batch job", a specific page name) against that grep result — a named entry
   point is what a human tester will click first once the feature ships, so a gap there is the
   highest-priority one to flag even when the overall risk is currently inert (flag off).
3. If the flag defaults to the SAFE state (off) and every other acceptance criterion is met and
   tested: this doesn't block merge (same proportionality as ORTHOGONAL-DEFERRED-DECISION) — but
   name the specific missed entry point explicitly in the merge comment, since the PR's own
   disclosure already set the expectation that "the known list" was complete.

## Connections to Existing Knowledge

- Same proportionality class as [[review-orthogonal-deferred-decision-not-a-merge-gate]] and
  [[review-dod-claims-existing-route-guard-but-none-exists-869eckp84]] — flag/gate defaults to
  the safe state, so the gap is a follow-up not a blocker.
- Distinct from [[review-parallel-implementation-path-ungated-869ebn59q]] (that pattern is about
  a SECOND, entirely separate implementation left ungated; this one is about ONE shared
  implementation whose OWN disclosed blast-radius list is incomplete).
- Task 566's page-assembly orchestrator opt-in-wiring-gap pattern
  ([[seo-god-page-assembly-orchestrator-566-pr671-review]]) is the sibling feature that coined
  "bulk queue" for this exact endpoint — worth checking whenever either feature is touched again.

## Actionable Takeaways

- When a PR body includes a "Left for human QA" / "known limitation" section naming specific
  endpoints, treat that list as a lower bound, not a ceiling — verify it against a fresh grep
  before accepting it as complete, especially against whatever entry point the task's own scope
  named by name.
