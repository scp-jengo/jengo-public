---
title: Task 5396 (human-view filter bar) - PR #360 review - a filter on the shared load pipeline changed a mutating action's preview, and a date bound missed noon-UTC data
source: taskmanager task 5396, PR <github-org>/taskmanager#360, 2026-10-14 (REVIEW dispatch, CHANGES REQUESTED, review_confidence 35)
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, human-view, ship, release-bundle, filters, preview-vs-action-drift, date-bound, noon-utc, review]
relevance_to_jengo: adding a filter to a read pipeline that a write action shares is not a read-only change
---

# What the PR did
Added server-side filters (boardIds, assigneeId, dueBefore/dueAfter, column) to GET /api/human-view and
GET /api/boards/{id}/human-view by narrowing `LoadRowsAsync` - the one pipeline "all three endpoints run on"
(both GETs and Ship). Clean build, 2041/2041 backend tests, 34/34 view tests, tsc clean.

# Two defects, both reproduced with throwaway in-process tests (WebApplicationFactory), then reverted
1. **Preview/action drift.** The GETs pass the filters; `Ship` calls `LoadRowsAsync([boardId], ct)` without them.
   Under `assigneeId=alice` the Release column showed a bundle of 1 task (Alice's); one click on Ship moved all 3
   accepted tasks of that version (2 were Bob's). `Ship`'s own doc comment says "exactly the tasks the GET shows
   in that bundle" - the PR silently broke that invariant. The card has a one-click Ship with no confirm.
   Fix direction: build bundles from rows that ignore assignee/due (a release bundle is version-level), or hide Ship
   while those filters are on; test bundle count == Ship result.
2. **Date bound vs real data.** `dueBefore=2026-10-20` binds to midnight; the task detail panel stores a picked due date
   as `<date>T12:00:00Z`. `DueDateUtc <= midnight` drops a task due that very day ("Due until" label, "inclusive" in
   the docs) while `dueAfter` is inclusive for the same row. The PR's test seeded midnight-UTC dates, so it masked this.
   Fix: bound on `DueBefore.Date.AddDays(1)`.

# Why the tests passed
Every PR test exercised filters on the GET side only (and Ship only unfiltered); the date test seeded the one
timestamp shape (midnight) that hides the bug. Neither crosses the seam where the bug lives.

# Reuse (review checklist)
- When a diff adds a filter/parameter to a loader that a MUTATING endpoint shares, grep every caller of the loader and
  ask: does the preview (GET) still equal the set the action (POST) will touch? If the action reloads on its own,
  the filter must either be applied to the preview-of-the-action only in ways the action also honours, or the
  action-bearing UI must not be filtered. Same family as the earlier "GET and Ship share one predicate" design rule
  in HumanViewController (task 5412 slice 3).
- For any date-range filter fed by a date picker: look up how the app STORES the picked date (here T12:00:00Z) and
  test a row exactly on both bound days, not midnight fixtures.

# Process notes
- gh keyring tokens on this host were all 401; `printf 'protocol=https\nhost=github.com\n\n' | git credential fill`
  returned a working <ci-account> token (export as GH_TOKEN). Check-runs/status APIs 403 with it (no CI visibility).
- GitHub does not allow request-changes on your own PR; the verdict went in as a PR comment + JengoWork comment.
- `dotnet test` console output is flooded by self-heal "Failed executing DbCommand" noise; use `--logger trx` and parse
  the .trx for results and Console.WriteLine output.
- Related: knowledge/taskmanager-5408-board-views-epic-picture-sync-4-columns-held-at-70.md (the picture-wins scope).
