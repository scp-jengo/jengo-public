---
title: Task 5396 (human-view filter bar) - review fix round - a parallel session pushed the same fix to the PR branch first; version-level aggregates under row filters
source: taskmanager task 5396, PR <github-org>/taskmanager#360, 2026-10-14 (TODO dispatch after CHANGES REQUESTED)
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, human-view, release-bundle, ship, filters, date-bound, concurrent-session, push-rejected, sqlite-lock, verify-script]
relevance_to_jengo: a "changes requested" TODO dispatch can race a sibling implementer on the SAME branch; and a filter must never reshape a version-level aggregate that a mutating action acts on
---

# What happened
The review (see taskmanager-5396-human-view-filters-narrow-the-bundle-preview-but-ship-reloads-unfiltered-and-due-until-misses-noon-utc-pr360.md)
asked for two fixes on feat/5396-human-view-filters. Two sessions took the follow-up at the same time: the original implementer
(session B) pushed 4c532dc at 17:00:27, and this session pushed minutes later. The signal was the push itself:

    ! [remote rejected] HEAD -> feat/...: cannot lock ref 'refs/heads/feat/...':
      is at 4c532dc... but expected 3254e29...

The task status was already back at `review` by then (session B had moved it). Nothing in Step 0 could have shown it: the thread
had no "claimed" comment for the fix round, `gh pr list` showed one open PR, and the worktree list had no 5396 entry.

# How it was resolved
1. `git fetch`, read the other commit (diff + message) BEFORE touching anything: same two defects, different details.
2. `git merge origin/<branch>` (never rebase), conflict only in HumanViewController -> kept this session's version, because it
   was a superset: it also survives `dueBefore=9999-12-31` (`Date.AddDays(1)` throws ArgumentOutOfRange -> 500; the sibling's
   version would) and lists only bundles that hold a matching task. The sibling's two tests were compatible and stayed (32/32).
3. Re-ran the affected suite on the MERGED tree, then pushed, then ONE JengoWork comment naming both commits, what differs, and
   the one open design call (listed-only-when-relevant vs always-list) with a one-line override path. Status already `review`:
   left alone, only implementation_confidence overwritten with this session's own judgment (85 -> 80).

# Design rule worth keeping
A version-level aggregate (release bundle) under per-task filters (assignee, due date):
- build it from UNFILTERED rows (a second load, `mergedOnly`, only while a task filter is on) so list + count == what the
  mutating action (Ship) will move;
- let the filter decide only whether the aggregate is LISTED (>= 1 matching task), never what it contains;
- say so in the UI next to the action button ("shown whole").
Date-range filters from a date picker are whole DAYS: from = first instant of the day, until = first instant of the NEXT day,
exclusive; clamp the last representable day.

# Verify-script traps hit this session
- A shipped bundle does NOT vanish: the preview deliberately keeps done-lane work as release content (InBundle = Accept stage,
  acceptance OR done lane). Assert on the Ship response (shipped ids == the ids the card listed) and on lane names, not on the
  card disappearing.
- Python `sqlite3` opens an implicit WRITE transaction at the first UPDATE. Holding it while calling the API makes the API's
  next INSERT fail with "SQLite Error 5: database is locked" (a 500 that looks like a product bug). Create everything through
  the API first, then open the connection, update, commit, close.
- The scratch instance has no vault, so /api/approvals answers 403 and the browser logs one console error per call: subtract
  those, assert nothing else.
- Kill the scratch API by the PID that `netstat -ano | grep :<port>.*LISTENING` shows, never by image name.

# Reuse
- On any TODO dispatch for a task sitting after CHANGES REQUESTED: right before the first push, `git ls-remote origin <branch>`
  against the SHA you branched from; if it moved, stop and read the new commit first (same as a competing PR, only on the branch).
- Merge conflict between two equivalent fixes: pick the superset deliberately and say which parts of the other were dropped.
