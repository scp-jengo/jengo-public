---
title: TaskManager 5425 (image paste + drop + card thumbnail, PR #464) - review dispatch landed after the implementer self-merged and moved the task to acceptance; a combined scores+status PUT that returns 403 still writes the scores
source: JengoWork task 5425, REVIEW dispatch 2026-10-16 (<github-org>/taskmanager PR #464, merged 3726791)
type: discovery
date_integrated: 2026-10-16
tags: [taskmanager, jengowork, review, self-merge, score-gate, status-put, non-atomic]
relevance_to_jengo: Next review dispatch on a self-merged TaskManager task should not combine scores and a status move in one PUT, and should re-read the live status right before any write.
---

# 5425 review: self-merged PR, task already in acceptance when the review finished

## What happened
- The implementing session (acting as the the owner account) opened PR #464, moved busy -> review at 22:15:47Z, self-merged at 22:18:36Z,
  moved review -> testing (22:19:00Z, wrote review_confidence 85), then testing -> acceptance (22:20:06Z, wrote test_confidence 87).
  Same pattern as 5423 / 5424 / 5669 (see those notes). The REVIEW dispatch fired off the 22:15:47Z review transition and started on a
  task that read `review` at the first fetch, but was `acceptance` by the time the independent review finished (~15 min later).
- The independent review itself found no defect: merged tree is byte-identical to what was tested, full API suite 2712/2712, tsc clean,
  vitest 1088/1089 (one load-flaky test in an untouched file, passes alone), real Chromium on a scratch instance 10/10 plus extra checks.

## New, reusable facts
1. **A combined PUT `{review_confidence, test_confidence, status}` whose status transition is refused still persists the score fields.**
   `PUT status=testing` from `acceptance` returned HTTP 403 `{"err":"transition from 'acceptance' to 'testing' is not in the allowed
   transitions configured for this lane"}`, yet a re-GET showed review_confidence/test_confidence already overwritten (85 -> 80, 87 -> 74),
   and the activity feed (`/api/items/{id}/activity`) logged NO edit for them. Consequences: (a) the write is non-atomic, so a refused
   status move is not "nothing happened"; (b) an agent can silently overwrite another session's scores with no audit entry, so say
   "old -> new" in the comment yourself. Safer order: GET live status first, send scores alone, then the status PUT as a separate call.
2. **Re-run the live-status guard right before the first write, not only at session start.** A long verification (backend suite 8+ min,
   frontend, browser) is exactly the window in which a self-merging implementer advances the task. Status in acceptance/testing/done =
   terminal-status misfire: do not move status, post at most one comment when real new information exists (here: independent verdict
   plus the score change).
3. **Tie review evidence to the merged code, cheaply:** check out the PR head, `git merge origin/develop`, run everything, then
   `git diff HEAD origin/develop` after the PR merges. An empty diff proves every build/test/browser result was on exactly the merged
   develop commit, which is the strongest statement a post-merge review can make.
4. dnd-kit PointerSensor attaches a window `dragstart` preventDefault once a card drag starts, so an `<img>` inside a draggable board
   card does not hijack the card drag (verified live: grabbing the thumbnail shows the drag overlay). Do not flag `draggable={false}`
   as a missing guard on card children in this board.
5. Windows `python` cannot read Git Bash `/c/...` paths (use `C:/...`), and the shared `jengo-knowledge-private` clone on this host was
   612 ahead / 1223 behind origin: push knowledge through a fresh scratch clone, never fix up the shared one.

## Connections
- taskmanager-5423-collapsible-sections-pr459-selfmerged-before-review-two-named-sections-unowned-by-5419.md
- taskmanager-5424-context-screenshot-pr462-selfmerged-before-review-display-half-only-agent-half-5687.md
- taskmanager-5669-hold-approval-resumes-parked-task-pr454-self-merged-independent-review-adds-refusal-tests-pr460.md
- jengowork-testing-status-server-blocked-review-is-ceiling.md (status/score gate behavior on JengoWork)
