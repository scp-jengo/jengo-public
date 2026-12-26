---
title: REAL-PR-SMALL-GAP dispatch found an abandoned worktree WIP that already fixed the named gap
source: JengoWork task 3374 (SEO God), 2026-09-18
type: pattern
date_integrated: 2026-09-18
tags: [worktree, todo-dispatch, changes-requested, abandoned-wip, review-fix]
relevance_to_jengo: confirms two existing protocols compose safely and describes the verification sequence for the combined case
---

# REAL-PR-SMALL-GAP + abandoned-WIP-already-fixes-it

## Core Claims

1. A TODO-dispatch session can land on a task whose PR already has a CHANGES REQUESTED
   review naming concrete file:line gaps (the REAL-PR-SMALL-GAP EXCEPTION case), AND whose
   task-ID-named worktree already contains an uncommitted, complete fix for those exact
   gaps — left by a session that was interrupted before commit/push (the
   ABANDONED-WIP-NO-PR pattern, item 4b in the TODO dispatch prompt).
2. These two situations compose cleanly: treat the uncommitted diff as the candidate fix,
   verify it line-by-line against every issue the review named, then verify+ship rather
   than re-implementing from the review comment.
3. The staleness check for the abandoned WIP (repeated `git status`/hash comparison a
   short time apart) is cheap and worth doing even when the diff looks obviously complete
   — it costs ~30 seconds and rules out a live concurrent session.

## Key Concepts

- **REAL-PR-SMALL-GAP EXCEPTION**: when a real, substantially-complete, tested PR has a
  CHANGES REQUESTED review naming one or a few concrete, mechanical, low-risk gaps, fix
  them directly on the existing branch instead of blocking or re-implementing.
- **ABANDONED-WIP-NO-PR VARIANT**: a task-ID-named worktree can hold real, uncommitted
  work from a prior session that died before commit — treat it as work to ship, not
  discard, after confirming it's stable (not actively being written by a live session).

## Architecture / Mechanism

Sequence that worked on task 3374 (SEO God, `AddMetadataConsistencyScore` checkers):

1. Step 0 comment history showed PR #881 open, mergeable, with a review comment naming 4
   exact file:line gaps (backend DTO mapper missing a new score field in two endpoints,
   frontend CATEGORIES/interface/map missing the new category).
2. `git worktree list` found the task's existing worktree already checked out on the PR
   branch. `git status --short` showed uncommitted changes to precisely the two files the
   review named.
3. Read the diff — it added exactly the 4 lines/blocks the review asked for, nothing else.
4. Staleness check: re-ran `git status --short --untracked-files=all` and an md5sum of the
   two files twice, ~35s apart. Identical both times → safe to treat as a completed,
   abandoned WIP rather than a live concurrent session's in-progress write.
5. Read the actual file contents around each of the 4 gaps to confirm the fix was
   syntactically and semantically correct (not just present) before trusting it.
6. Ran the full verification gate anyway (backend build, both `dotnet test` suites,
   frontend `tsc -b --noEmit`, `vite build`) — the WIP being complete does not exempt it
   from verification; a prior session's own build/test claims from before the interruption
   are not evidence for code that was never committed.
7. Committed, pushed, updated the PR body, appended AGENT_PROGRESS.md, posted one ClickUp
   comment, moved status to `review`.

## Implications for Jengo

- Don't skip the worktree-check step (`git worktree list` + `git status`) just because a
  CHANGES REQUESTED review makes the fix look small enough to write from scratch quickly —
  checking first is still cheaper than writing new code, and it can turn a "small fix"
  task into a "just verify and ship" task with near-zero implementation risk of
  introducing a NEW bug.
- The staleness/liveness check from the ABANDONED-WIP protocol is worth running even when
  time pressure makes it tempting to skip because "the diff obviously isn't changing."
  30 seconds is cheap insurance against colliding with a concurrent session.
- A WIP that matches a review's named gaps exactly is strong (not just circumstantial)
  evidence it was written specifically in response to that review round, by a session that
  got interrupted between finishing the edit and running `git commit`.

## Connections to Existing Knowledge

- `knowledge/auto-blocked-real-pr-trivial-staleness-fix-directly-1014.md` and
  `knowledge/auto-blocked-marker-honored-with-open-pr-real-gap-2966.md` (REAL-PR-SMALL-GAP
  precedents)
- `knowledge/worktree-pending-diff-prior-session.md` (ABANDONED-WIP-NO-PR precedent)
- `knowledge/live-concurrent-worktree-detection-via-repeated-diff-growth.md` (the
  repeated-check staleness technique, used here in miniature)

## Actionable Takeaways

- When a TODO dispatch's Step 0 finds an open PR with CHANGES REQUESTED naming concrete
  gaps, check the task's worktree for uncommitted changes BEFORE writing any new code —
  it may already be done.
