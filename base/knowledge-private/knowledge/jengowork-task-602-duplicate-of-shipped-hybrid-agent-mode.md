---
title: JengoWork review task describing a feature already fully shipped under unrelated old ClickUp task IDs
source: JengoWork task 602 (board 1), jengo-agi review session, 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [jengo-agi, jengowork, duplicate-task, worktree-pool, review-flow, task-migration]
relevance_to_jengo: names a discovery technique for a task class distinct from every existing "already-shipped" variant in the knowledge base — the shipping task ID has NO textual relationship to the reviewed task ID at all, so ID-based checks (gh pr search, gh branch search, ClickUp/JengoWork cross-reference) are structurally blind to it.
---

# JengoWork task 602 duplicate of shipped Hybrid Agent Mode feature

## Core Claims
1. JengoWork task 602 ("Hybrid Agent Mode: Add emotion-chat integration alongside Claude Code
   spawning", board 1) was created 2026-08-22 and dispatched straight to `review` with zero
   comments and no linked PR.
2. Every acceptance criterion in its description was already fully implemented and merged to
   `develop` — not under this task's own ID, but under two unrelated *old ClickUp* task IDs
   (`869ct2h3m`, `869ct2h4j`) from 2026-07-21, a month before task 602 existed.
3. `gh pr list --search "602"` and a branch-name grep both came back empty — expected, since
   the shipping commits/PRs never referenced "602" anywhere; they used the old ClickUp IDs.
4. The only thing that surfaced the match was a topic-keyword grep (`grep -i "hybrid.agent\|emotion.chat"`)
   of `jengo-registry-machine/worktrees.pool.md`, which happened to have a detailed entry for
   the original implementation, including its own prior discovery note: that implementation
   session *also* found no task-ID-based signal and only found ITS predecessor via
   `git log --all --grep` keyword search.

## Key Concepts
- **ID-orphaned duplicate**: a task whose deliverable already exists in the codebase, but under
  a completely different, non-derivable task ID — distinct from a stacked-PR duplicate (same
  task, prior session) or a sibling-ClickUp-ID duplicate (adjacent IDs, same batch). No
  ID-pattern-matching check can find this; only content/keyword search can.
- **Cross-system task ID discontinuity**: JengoWork (the new task manager) and the historical
  ClickUp board are NOT the same ID space. A JengoWork task minted fresh today can describe
  work that was already done under an old ClickUp ID with zero cross-reference between the two
  systems — nothing links them except the English words in the title/description.

## Key Relations
- Task-ID-based duplicate detection (gh pr search, branch grep, ClickUp cross-link) is
  necessary but NOT sufficient — it only catches duplicates that share a derivable ID.
- The worktree pool registry (`jengo-registry-machine/worktrees.pool.md`) is a durable,
  full-text-searchable record of every implementation session's own investigation notes,
  including WHY a task turned out to already be done — it is effectively a second, independent
  index into "has this already been built" that survives across ID-space migrations.
- The exact same investigation technique (topic-keyword grep instead of ID grep) had already
  proven necessary ONE level down, inside the original 869ct2h3m implementation session (finding
  ITS predecessor 869ct2h4j via `git log --all --grep`) — this is a recursive instance of the
  same failure mode, now at the review-task layer instead of the implementation layer.

## Implications for Jengo
- When a review-status task has zero comments and zero PR, and a `gh pr search`/branch grep on
  the task's own ID comes back empty, do not stop there before concluding "no work exists yet."
  Grep the worktree pool registry (and secondarily `git log --all --grep`) for the task's own
  TOPIC KEYWORDS (feature name, not ID) before implementing from scratch — a duplicate can be
  ID-orphaned across a task-management-system migration, not just across sibling ClickUp IDs.
- This reinforces (does not replace) the existing "NO-PR-LINK BUT DESCRIPTION CLAIMS COMPLETION"
  review-prompt guidance, which already tells reviewers to check the worktree pool before
  re-implementing — this instance shows that check paying off even when the description itself
  makes NO completion claim at all (task 602's description reads as an ordinary fresh feature
  request, not "already fixed, see PR in comments").

## Connections to Existing Knowledge
- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — same repo
  (jengo-agi), same verification-without-booting-the-live-orchestrator constraint class.
- Distinct from `satellite-repo-not-in-board-mapping-already-shipped-work.md` (that's a
  board/repo-mapping gap, not an ID-space migration gap) and from
  `seo-god-577-stale-needs-decision-premise-sibling-task-already-shipped-pattern.md` (that's a
  same-system sibling-ID duplicate, findable by ID).

## Actionable Takeaways
- Added to review flow understanding: for a review task with no PR and no comments, run a
  topic-keyword grep of `worktrees.pool.md` as a cheap first move, before any code
  investigation — it can resolve the whole review in one read.
- No BuildReviewTaskPrompt change needed this session (the existing NO-PR-LINK guidance already
  covers the worktree-pool check); this doc exists to record a concrete confirmed instance of
  the ID-orphaned-duplicate variant specifically, for future pattern-frequency tracking.
