---
title: Two sibling SEO God tasks each built their own PlacesService despite an explicit "build once, use in both" instruction
source: Code review, task 569 / PR #666 (seo-god, owner/seo-god)
type: pattern
date_integrated: 2026-08-21
tags: [code-review, seo-god, sibling-tasks, duplication, concurrent-development]
relevance_to_jengo: Concurrent sibling tasks that both name the same shared-infrastructure
  intent in their own scope text can still fully diverge if neither is merged first when
  the other starts — a doc comment claiming "shared" is a claim to verify, not a fact.
---

# Two sibling tasks independently built their own PlacesService

## Core Claims

1. Task 569 (Geo Planner) and task 572 (GBP category audit) both had "Scope: PlacesService
   reuse (shared with the other task) — build once, use in both" as an explicit requirement
   in their own task text. Both were implemented concurrently, in separate branches, and as
   of task 569's review neither PR had merged to `develop` yet.
2. Both implementations built their own independent `PlacesService` class — task 569's under
   `SEOGod.Services.SEO` (Places API Legacy REST: findplacefromtext/textsearch/nearbysearch,
   config key `GooglePlaces:ApiKey`), task 572's under `SEOGod.Services.Gbp` implementing
   `IPlacesService` (Places API New `searchText`, config key `Google:PlacesApiKey` falling
   back to `GooglePlaces:ApiKey`).
3. Both files' own doc comments explicitly claim to BE the shared service ("Shared between
   the Geo Planner (task 569) and the GBP competitor category audit (task 572) — build once,
   use in both") — a claim that was false at review time for both.
4. Practical impact was mitigated by an accidental compatibility: task 572's config lookup
   falls back to task 569's config key, so a single provisioned Places API key (task 550,
   still unprovisioned as of this review) will satisfy both once 572 also merges. The real
   cost is pure code duplication (two independent HTTP wrapper classes hitting two different
   Places API versions for overlapping purposes), not a functional break.

## Key Relations

- A doc comment or PR-description claim of "this is the shared X" is a claim to verify
  against the actual sibling branch's code, exactly like any other completion claim in this
  review protocol family — it is NOT proof of actual sharing, especially when the sibling
  task's own PR is still open/unmerged at implementation time.
- This is the inverse of the already-documented CROSS-TASK-CONVERGENT-PR-SUPERSET pattern:
  that pattern catches sibling tasks converging (same file, redundant work, one PR should
  drop its now-redundant part); this one catches sibling tasks that were EXPLICITLY told to
  converge but instead diverged, because neither was on `develop` yet when the other started.

## Implications for Jengo

- When a task's own scope text says "reuse X from sibling task Y — build once, use in both,"
  check whether Y's own branch/PR is already merged to the base branch BEFORE reviewing
  whether the reuse actually happened. If Y hadn't merged yet at implementation time, some
  duplication is structurally likely and not really the implementer's fault — the "Files to
  Check" instruction only works if checked against the merged base, which didn't exist yet.
- This is a real, disclosed-worthy finding but proportionally a follow-up, not a merge
  blocker, when: (a) the current task's own functionality and tests are complete and correct
  independent of the duplication, and (b) no operational conflict exists yet (e.g. config key
  collision) that would actually break something on merge.
- Correct follow-up action: name both files/namespaces explicitly in the merge comment so
  whichever of the two sibling PRs merges SECOND can consolidate onto the first's
  `PlacesService`, rather than silently leaving two forever.

## Connections to Existing Knowledge

- Sibling finding from the same review session:
  `review-new-brief-producer-json-shape-mismatches-consumer-contract-569.md`.
- Related family: `review-cross-task-convergent-pr-superset-869egbckn.md` (the convergent,
  not divergent, variant of concurrent sibling-task overlap).

## Actionable Takeaways

- When SEO God task 572 (GBP category audit, PR #667) is next reviewed or merged, flag this
  duplication explicitly and recommend consolidating onto whichever `PlacesService`
  implementation is more capable (569's Legacy-API version already supports Nearby Search +
  Text Search with radius/type filtering, which 572's New-API version doesn't need but 569
  does — the New API is Google's forward direction, so migrating 569 onto 572's `searchText`-
  based service, extended with a Nearby-Search-equivalent, is probably the better long-term
  consolidation target rather than the reverse).

## Update 2026-08-21 (task 572 review, PR #667)

Confirmed as predicted: 572's implementation never consolidated onto 569's `PlacesService`
(569 had already merged to `develop` by the time 572's review/merge happened, ~90 minutes
later the same day) — 572 shipped its own independent `SEOGod.Services.Gbp.PlacesService` +
`IPlacesService`, discovered during the routine merge-conflict resolution (git itself flagged
zero conflict on the duplicate class, since the two live in different namespaces/folders and
never share a line — it surfaced only by reading 569's own AGENT_PROGRESS.md entry, which the
conflict resolution required reading anyway, and then checking `origin/develop`'s tree for
the named file). PR #667 was reviewed on its own merits (build clean, 355 new + 32 sibling =
387/387 backend tests, 71 new + 9 sibling = 80/80 frontend tests, ownership/IDOR/caching/
token-deduction all independently verified), merged, and the duplication named explicitly in
the ClickUp comment as a recommended follow-up consolidation task rather than a merge
blocker — confirming the proportionality call above was correct. No consolidation task was
filed automatically in this session; a human should decide priority.
