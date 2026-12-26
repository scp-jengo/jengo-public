---
title: ClickUp→JengoWork migration can snapshot a task moments before it closes, creating a permanent phantom duplicate
source: JengoWork task 599 (board 1, Jengo AGI), TODO dispatch, 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [jengowork, clickup-migration, jengo-agi, version-tracking, duplicate-task, race-condition]
relevance_to_jengo: explains a specific already-shipped-duplicate shape that none of the existing duplicate-detection short-circuits name explicitly — a migration-timing race, not a human re-filing or an agent re-queue
---

# ClickUp→JengoWork migration race captures a task moments before its own closure

## Core Claims

1. JengoWork task 599 ("Add deploy-time version tracking to Jengo AGI", board 1) is a verbatim
   duplicate of ClickUp task `869e8vwzm` — same title, same description text character-for-
   character, including the identical provenance line `> Intake via version-tracking-check at
   2026-07-23 23:18 UTC`. The ClickUp original was fully fixed by PR #50
   (https://github.com/<github-org>/jengo-agi/pull/50, merged 2026-07-24T01:15:38Z) — confirmed
   still live and working today: `JengoAGI.csproj` has `<Version>0.1.0</Version>` and 60
   `vX.Y.Z` git tags exist (v0.1.0 through v0.1.59), proving `SelfDeployService`'s tag-on-deploy
   mechanism has been running continuously in production since the merge, not just merged once.
2. The `clickup-to-jengowork-board-migration-playbook.md` migration script only pages ClickUp
   tasks in a **non-terminal status** at the moment it runs — a one-time snapshot, not a live
   sync. `869e8vwzm`'s gap-task creation timestamp (23:18 UTC, 2026-07-23) sits ~2 hours before
   its own fixing PR merged (01:15 UTC, 2026-07-24). If the jengo-agi board's migration ran
   inside that ~2-hour window — while `869e8vwzm` was still sitting at a non-terminal status
   (`todo`/`review`), simply because nobody had yet moved it to `testing` — the migration
   correctly copied it as "still open" per its own rules, and the copy has had zero knowledge of
   the original's closure ever since. This is a **race between the migration snapshot and the
   task's own natural lifecycle**, not a data-quality bug on either side.
3. This is a different failure shape from the previously-documented
   [[jengowork-duplicate-clickup-migration-tasks-plus-vault-credential-invalid-not-absent]] case
   (two independently-filed ClickUp tickets describing the same feature, both migrated) — here
   there was only ever ONE real ClickUp ticket, correctly unique on the ClickUp side, and the
   duplication was manufactured entirely by the migration's timing.

## Key Concepts

- **Migration-snapshot race**: a one-time, non-live migration that pages tasks by status can
  capture a task in-flight, moments before a human/agent would have closed it out — the copy
  then never reflects the close, forever, since the two systems share no live cross-reference.
- **Auto-filed gap task**: `VersionTrackingService.EnsureGapTaskAsync` (jengo-agi) dedupes per
  `MonitoredProject.VersionGapTaskId` — a single field on a single project config entry. This
  correctly prevents the SAME project entry from re-filing a second gap task on the SAME
  tracker, but has no way to know a stale copy already exists on a DIFFERENT tracker via
  migration; it isn't the source of this particular duplicate (the live jengo-agi project entry
  today has `TaskSource: jengowork`, `VersionGapTaskId: null`, `VersionTrackingType: GitTag` —
  correctly detects the gap is already closed, so it will never re-file).

## Key Relations

- Migrating a board mid-lifecycle (rather than only fully-closed-out boards, or re-diffing
  against live ClickUp state right before each task is created on JengoWork) risks freezing any
  task that happens to be "in progress but not yet marked terminal" at migration time.
- The existing PR-ALREADY-MERGED SHORT-CIRCUIT and DUPLICATE-SIBLING-TICKET checks in the TODO
  dispatch prompt (topic-keyword `gh pr list --search`, `git log --grep`) are what actually
  caught this — they do not need to know about the migration mechanism specifically to catch
  its output; a topic-keyword PR search (`--search "version"` / `"deploy"`) surfaced the merged
  PR #50 in one call, cross-referencing ClickUp task 869e8vwzm from the PR body.

## Implications for Jengo

- No code fix is warranted in jengo-agi itself — `VersionTrackingService`'s dedup already
  behaves correctly for its own tracker; the gap is entirely in the one-off migration script's
  methodology, which lives outside the committed codebase (per the playbook, "no purpose-built
  migration tool").
- Any FUTURE ClickUp→JengoWork board migration should add one guard the existing playbook
  doesn't mention: re-fetch each candidate task's live ClickUp status immediately before
  creating its JengoWork copy (not just once at the start of the page-through), or skip any
  task whose `date_updated` is within the last few hours of migration start — a task that
  recently changed is more likely to be closing out right as the migration runs.
- When a TODO-dispatch task turns out to be exactly this shape (verbatim-matching description,
  including an identical provenance timestamp, to an already-merged PR's cited ClickUp task),
  the fastest confirmation is a topic-keyword `gh pr list --state all --search <topic>` sweep —
  it surfaced this one in a single call, well before any deeper migration-timing archaeology was
  needed to explain WHY the duplicate existed.

## Connections to Existing Knowledge

- [[jengowork-duplicate-clickup-migration-tasks-plus-vault-credential-invalid-not-absent]] —
  sibling failure mode (duplicate ClickUp tickets both migrated), different root cause
  (migration-timing race here vs. pre-existing ClickUp-side duplication there)
- `clickup-to-jengowork-board-migration-playbook.md` — the migration procedure this race
  exposes a gap in (non-terminal-status snapshot has no live-recheck step)
- `jengowork-migrated-task-comment-array-is-reverse-chronological.md` — same family of
  "migrated task behaves subtly differently from a native one" gotchas

## Actionable Takeaways

- Task 599 closed out via ONE ClickUp comment (evidence: csproj `<Version>`, 60 live git tags)
  and a `testing` status move — no new PR needed, no re-implementation.
- Filed here as its own doc rather than folding into the existing duplicate-migration-tasks doc,
  since the root cause (migration race vs. pre-existing double-filing) is different enough that
  a future session searching for "why does this migrated task look done already" should find
  the specific mechanism, not just the symptom.
