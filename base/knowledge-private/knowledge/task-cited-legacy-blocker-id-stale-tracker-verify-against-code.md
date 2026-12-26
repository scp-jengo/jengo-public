---
title: A task-cited "blocked" dependency ID can be a stale/legacy tracker reference — verify against the codebase, not the tracker's status field
source: JengoWork task 556 (SEO God, "Add brand signal dashboard"), 2026-08-21
type: pattern
date_integrated: 2026-08-21
tags: [clickup, jengowork, dependency-check, migration-drift, verification]
relevance_to_jengo: refines the existing UPSTREAM-DEPENDENCY / PROSE-DECLARED PREDECESSOR
  short-circuit used on every TODO dispatch — that check assumes the cited blocker ID resolves
  to a live task whose status is trustworthy evidence. It isn't always.
---

# Legacy blocker ID doesn't resolve → don't stop at "task not found", check the actual code

## Core Claims

1. A refined task's own "Technical Considerations" section can cite a dependency by an ID from
   a PRIOR tracker (ClickUp) that no longer exists in the CURRENT tracker (JengoWork) — the
   refinement carried the prose forward across a migration without translating the ID.
2. Even after finding the same-named task under its NEW id (via board keyword search), that
   task's live `status` field can itself be stale/wrong — stuck at `todo` in the tracker while
   the underlying capability is already fully implemented and merged in the codebase.
3. The existing UPSTREAM-DEPENDENCY SHORT-CIRCUIT protocol (used on every TODO dispatch) treats
   an upstream task's tracker status as ground truth for whether the dependency is met. When the
   tracker itself has drifted from reality, that check would wrongly conclude "blocked" and
   route the dependent task to `needs input`/`blocked` — even though nothing is actually blocking
   agent-doable work.

## Key Concepts

- **Legacy ID citation**: task 556's description said "GSC Integration task 869ceckbk is
  currently blocked; verify what is blocked there." `GET /task/869ceckbk` on JengoWork returned
  the SPA's `index.html` (a 404 masquerading as 200 with HTML body) — that ID is a pre-migration
  ClickUp id with no JengoWork equivalent record.
- **Board keyword resolution**: `GET /list/<listId>/task` + substring-match on `name` (here:
  "Google Search Console Integration") found the live equivalent under a plain numeric id (217).
- **Tracker-status drift**: task 217 was `todo`, with a description reading like an unrefined
  original spec (OAuth connect page, query table, "Background job: Sync queries daily") — but a
  `grep` of the actual codebase (`backend/SEOGod.Services/GoogleSearchConsoleService.cs`,
  `Background/GscIngestionWorker.cs`, `Controllers/GoogleSearchConsoleController.cs`) showed a
  complete, production OAuth + ingestion + query-breakdown implementation already merged to
  `develop` (via task 869cf620m / PR #622 and earlier). Nobody ever flipped 217's tracker status
  after the work landed under a *different* task id.

## Implications for Jengo

- When a cited blocker ID 404s (or returns a non-JSON/HTML body) on the current tracker, do NOT
  treat that as "the dependency doesn't exist, so it's unverifiable, so route to needs-input" —
  search the board by the blocker's own descriptive keywords first (same technique as the
  TOPIC-KEYWORD FALLBACK PR search, just applied to task lookup instead of PR lookup).
- Once a same-named live task is found, its `status` field alone is NOT sufficient evidence the
  dependency is unmet. Cross-check the files/services the CURRENT task's own "Files to Check"
  list names — if they already exist, are wired into DI/Program.cs, and have tests, the
  dependency is satisfied regardless of what the tracker says. This is the same discipline
  NAMED-FILE-ALREADY-EXISTS CHECK already applies to a task's OWN named files; it generalizes to
  an UPSTREAM task's named files too.
- Net effect on 556: correctly proceeded as NOT blocked, saved what would otherwise have been an
  incorrect `needs input` routing on a fully agent-doable task.

## Connections to Existing Knowledge

- Generalizes [[jengowork-migrated-task-comment-array-is-reverse-chronological]] (JengoWork
  migration artifacts corrupting more than just comment order) and
  [[todo-task-files-to-change-already-exist-pre-dating-task]] (a task's own named files
  predating it) — this is the same "trust the code over the tracker" principle applied one hop
  upstream, to a cited dependency rather than the task's own scope.

## Actionable Takeaways

- On the UPSTREAM-DEPENDENCY SHORT-CIRCUIT check: if the cited upstream ID doesn't resolve
  (HTML/404 body, not a JSON task object), search the board by the upstream's own descriptive
  keywords before concluding "unverifiable dependency, route to needs-input."
- Once resolved, don't trust the upstream task's `status` field alone if the current task's
  "Files to Check" section names concrete files — grep for them and read them; a merged
  capability under an untouched tracker status is common enough (confirmed 2x now across
  different repos) to always check code first when the description gives you exact file paths.
