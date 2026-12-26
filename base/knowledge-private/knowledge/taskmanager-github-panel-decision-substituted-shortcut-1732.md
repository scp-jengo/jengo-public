---
title: taskmanager task 1732 — a recorded architecture decision was silently swapped for a simpler shortcut, and it survived review
source: task 1732 (JengoWork board 3), 2026-09-18
type: discovery
date_integrated: 2026-09-18
tags: [review, taskmanager, github-panel, decision-drift]
relevance_to_jengo: a review-protocol gap distinct from the existing 70+ named checks — worth checking on any task with a Decision-proposal reply in its comment history
---

# Recorded decision vs. shipped implementation can silently diverge, and pass review anyway

## Core Claims

1. Task 1732 had an explicit Decision proposal (comment 6313) with two options for how the
   GitHub branch/PR panel should scope branches to a task: (A) board-wide, reusing existing
   config with zero new fields, or (B) task-specific, requiring a new `WorkItem.BranchName`
   field written by jengo-agi at worktree-allocation time. the owner replied "B ofcourse"
   (comment 6605). The task's own description, `How to review`, and `Technical notes` were
   all rewritten around option B specifically.
2. The implementation that shipped (PR #98, merged 2026-09-10) built neither A nor B as
   specified — it built a *third* thing: matching any repo branch whose name contains the
   task's numeric ID as a plain substring (`name.Contains(taskRef)`). No `WorkItem.BranchName`
   field exists anywhere in `Entities.cs`; no jengo-agi cross-repo change was ever opened
   (confirmed via `pr-dependencies.md`, zero hits for "1732" or "BranchName").
3. This shortcut is a real, functioning approximation of option B in the common case (branch
   names conventionally contain the task ID), but has a genuine correctness gap the recorded
   decision doesn't have: a *different* task whose ID contains this task's ID as a contiguous
   digit substring also matches (e.g. task 217325's branch shows up on task 1732's panel,
   since `"217325".Contains("1732")` is true). With 3700+ tasks in this tracker, this is a
   plausible collision, not just a theoretical one.
4. This drift was never caught in review. The task's own `How to review` text (written for
   option B) literally says "Confirm the new branch field is written only by jengo-agi's
   worktree-allocation path" — a check that, taken at face value, should have failed
   immediately (no such field exists) but apparently was never actually run against the
   merged diff, or was run loosely enough to pass. The task proceeded through config-fix and a
   follow-up PR (#121, ahead/behind + Create PR button) for over a week with nobody surfacing
   that the originally-decided architecture was abandoned.

## Why this matters

This is a different failure shape from the ~70 named review checks already documented in the
review protocol (BULLET-TAG-VS-FULL-SPEC, DOD-ASSERTS-PRE-EXISTING-PROTECTION, etc.) — those
all catch a diff not fully implementing its OWN task's stated scope. This one is about a task
whose scope was explicitly re-negotiated mid-flight (a Decision proposal + human reply), where
the *eventual* implementation quietly reverted to neither of the offered options, and the
task's own review instructions were written for the option that was chosen but never actually
checked against what shipped.

## Actionable takeaway

When a task's comment history contains a "Decision proposal" + a human's reply picking an
option, do not assume later comments describing "implemented and deployed" actually built the
picked option — grep the shipped code for the specific mechanism the decision named (a field
name, a config path, a cross-repo write path). A working *feature* is not evidence the
*decided* architecture was built; it can be a different, unreviewed substitute that happens to
produce similar-looking output in the common case.

## Resolution this session

Reviewed and merged PR #121 (task 1732's follow-up, ahead/behind + Create PR button) on its
own correct, well-tested merits — that PR didn't touch the matching mechanism and isn't the
right place to relitigate the architecture. Filed task 3681 to fix the substring
false-positive specifically (word-boundary-aware matching, or build the originally-decided
`WorkItem.BranchName` field), named the gap explicitly in the task 1732 completion comment, and
moved 1732 to `testing` rather than reopening it — the live feature already works for the
common case and blocking on a full architecture redo wasn't proportional.

## Connections

- Task 3680 (already filed) — a different, adjacent gap in the same `GitHubController.cs`
  (global repo config instead of per-board via RepoWatch).
- Task 3681 (filed this session) — the substring false-positive fix.
