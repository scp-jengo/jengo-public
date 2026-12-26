---
title: New ContentBrief producer's JSON shape mismatches established consumer contract (SEO God Geo Planner, task 569)
source: Code review, task 569 / PR #666 (seo-god, owner/seo-god)
type: pattern
date_integrated: 2026-08-21
tags: [code-review, seo-god, content-pipeline, json-contract, sibling-task-duplication]
relevance_to_jengo: Adds a new named check to the review protocol baked into jengo-agi's
  AgentCoordinator.cs (BuildReviewTaskPrompt) — "fifty-fifth branch" — covering a failure
  mode none of the existing 54 checks caught: a new producer of a shared, untyped-JSON
  record whose payload shape silently doesn't match what established consumers expect.
---

# New ContentBrief producer's JSON shape mismatches established consumer contract

## Core Claims

1. When a codebase has a shared record type with an untyped "payload" column (a raw JSON
   string, not a strongly-typed sub-entity — e.g. `ContentBrief.BriefJson`), every existing
   consumer of that record type was written against ONE specific JSON shape. A new producer
   of the same record type can emit a structurally different JSON shape and nothing will
   error anywhere: `JsonDocument.Parse` doesn't care what the fields are, and each
   consumer's `TryGetProperty(name, out var x)` calls just return false and silently fall
   back to a default.
2. This is invisible to every mechanical verification gate: the new producer's own tests
   only assert its own payload was persisted (never that a downstream consumer can read it
   back), the build is clean, and no exception is ever thrown anywhere in the pipeline.
3. Severity depends entirely on which specific fields the TASK'S OWN acceptance criteria
   require to survive. If the AC only requires certain flat scalar fields (e.g. "carries
   service + landmark + city into the brief") and those DO show up on a field a human-legible
   consumer already reads (a `Topic`/title string, a list view), this is a real completeness
   gap in the richer payload but not a broken AC — proportional to note as a follow-up, not
   block merge on.

## Key Concepts

- **Untyped JSON payload column**: a DB column storing an arbitrary JSON blob (e.g.
  `ContentBrief.BriefJson`), read by different consumers via ad-hoc `JsonDocument.Parse` +
  `TryGetProperty` calls rather than a shared DTO/schema class. This is a structural risk
  factor — nothing enforces producer/consumer shape agreement at compile time.
- **Silent fallback, not failure**: `TryGetProperty` returning false is not an error; the
  calling code almost always has a sensible-looking default (`title = brief.Topic`,
  `wordCount = 1200`), so the resulting behavior looks intentional rather than broken.

## Key Relations

- A new producer of a shared JSON-payload record type is-a distinct code path from every
  existing producer, and can drift from the established contract with zero connection
  between the two enforced by the type system.
- This finding is a narrower, more concrete sibling of the already-documented
  DUAL-SYSTEM-SETTINGS-TOGGLE-ORPHANED check (an unconsumed settings flag) — here it's an
  entire new payload SHAPE silently orphaned from a shared-typed pipeline, not just one flag.

## Architecture / Mechanism

In seo-god's `AIContentController`:
- `GenerateBrief` (the established producer) creates `ContentBrief.BriefJson` as
  `{keyword, title, metaDescription, secondaryKeywords, headings[], keyPoints,
  wordCountTarget, tone, targetAudience, competitorAnalysis,
  internalLinkingOpportunities, faqSuggestions}` — an AI-generated outline.
- `GenerateFromBrief` and `CreateDraftFromBrief` (the established consumers) both do
  `JsonDocument.Parse(brief.BriefJson)` then `TryGetProperty("headings", ...)`,
  `TryGetProperty("keyPoints", ...)`, `TryGetProperty("title", ...)` etc. — hard-coded
  against that exact outline shape.
- Task 569's `GeoPlanService.QueueSelectedAsync` (a new producer, PR #666) creates
  `ContentBrief.BriefJson` as `{contentType:"location_page", service, city, landmark,
  landmarkType, area, distanceMiles, direction}` — a completely different, flat metadata
  shape with none of `title`/`headings`/`keyPoints`.
- Net effect: `GenerateFromBrief`'s richer context-building (headings → "Structure: ...",
  keyPoints → "Cover: ...") silently produces nothing for a location-page brief; only the
  `brief.Topic`/`brief.TargetKeyword` fallback strings (which DO contain
  service+landmark+city, since `GeoPlanService` set them deliberately) reach the actual
  `PostGenerationOptions.Topic` fed to the blog generator.

## Implications for Jengo

- When reviewing any PR that adds a NEW producer of an EXISTING shared record type with an
  untyped payload field, grep the established consumer(s) for their actual
  `TryGetProperty`/equivalent field-access calls (not just the class/table name) and diff
  that field list against the new producer's payload shape.
- Trace which of those fields the TASK'S OWN acceptance criteria literally require to
  survive before deciding severity — a technically-incomplete richer payload is often a
  legitimate non-blocking follow-up, not a CHANGES REQUESTED blocker, if the literal AC
  wording is satisfied through a different field (here, `Topic`/`TargetKeyword`).
- Added as check "fifty-fifth branch" in jengo-agi's `AgentCoordinator.cs`
  `BuildReviewTaskPrompt` (the giant accumulated review-protocol prompt), so every future
  review session carries this check automatically.

## Connections to Existing Knowledge

- Sibling of `dual-system-settings-toggle-orphaned` pattern (same family: something
  written but never actually consumed downstream), but at the payload-shape level instead
  of a single flag.
- Also connects to the sibling finding from the SAME review session:
  `seo-god-geo-planner-569-placesservice-duplicated-despite-shared-instruction.md` — two
  independent, non-blocking completeness gaps found in one PR review, both flagged as
  follow-ups in the same merge comment rather than blocking a fully-tested, AC-satisfying
  PR.

## Actionable Takeaways

- Reviewing a PR that queues/creates a new instance of an existing shared record type:
  always trace the record's actual downstream consumer(s), not just confirm the new
  producer's own tests pass.
- A follow-up worth filing on SEO God: either give `ContentBrief` a `ContentType`
  discriminator with type-specific consumer branches, or have `GeoPlanService` also write
  the geo-context fields into a `headings`/`keyPoints`-shaped brief so location-page
  articles actually get to use distance/direction/area context, not just the topic string.
