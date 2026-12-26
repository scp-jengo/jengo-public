---
title: Review-stacked PR whose predecessor task itself has an unresolved duplicate-PR situation
source: task 3073 (jengo-agi, Remove the ClickUp worker)
type: discovery
date_integrated: 2026-09-10
tags: [review, stacked-pr, duplicate-implementation, jengo-agi, cross-task-scope]
relevance_to_jengo: a variant of the stacked-PR review checks that fires when the BLOCKER on your own task's PR is a sibling task's own unresolved ambiguity, not a simple "not merged yet"
---

# Review-stacked PR whose predecessor task itself has an unresolved duplicate-PR situation

## Core Claims
1. A "parallel agent run" (two independent implementation passes over the same batch of
   ClickUp/JengoWork tasks) can produce two full stacked PR chains for the same task set. One
   chain gets recognized as a duplicate and self-closes (posting a "heads-up, don't know which
   is intended" comment, then closing itself as superseded) — but that self-closing agent has no
   authority to also resolve duplicates on OTHER tasks in the chain, so a later task's predecessor
   can be left with two live, unreviewed PRs of its own.
2. Reviewing the LAST task in such a chain (task 3073, stacked on task 3074's branch via PR #181)
   found: task 3074 itself (the immediate predecessor) has TWO open PRs — #177 (part of the same
   stacked chain, now `CONFLICTING` against develop because 3 earlier siblings in the chain merged
   ahead of it) and #182 (a separate, standalone implementation against develop, unreviewed). Task
   3074 is still sitting at `review` with no verdict on either PR.
3. This is NOT the same shape as the existing "stacked-pr-base-deleted-auto-close-recovery"
   pattern (predecessor PR silently vanished because its base branch got deleted) — here the
   predecessor PR is alive and visible, just genuinely ambiguous (2 competing implementations,
   no verdict yet). Cherry-picking/rebasing my own PR onto whichever of #177/#182 "looks right" is
   not a mechanical recovery step, it's a real review judgment call that belongs to task 3074, not
   task 3073.

## Key Concepts
- **Batch-duplicate cascade**: when N tasks are refined/implemented as one linear stack by two
  independent runs, the SAME dedup ambiguity that hit task 1 of the stack can recur independently
  at any later link, since deduping task 1's PR doesn't touch task 2..N's own duplicate PRs.
- **Cross-task scope discipline** (already documented for the auto-close-recovery variant):
  reviewing task N should never silently resolve task N-1's own open review question, even when
  the fix would be mechanically easy (e.g. "just take #182, it's not stacked, cherry-pick my
  commit onto it") — another session may already be mid-flight on 3074, and guessing wrong here
  discards real review work either PR represents.

## Architecture / Mechanism
Confirmed on task 3073, 2026-09-10 (jengo-agi):
- PR #179 (task 3073's first-linked PR) was already closed as a duplicate before this review
  session started, with a comment naming the replacement chain: `#175 (3075) -> #176 (3072) ->
  #177 (3074) -> #181 (3073)`, to merge in that order after `#174`.
- By review time, `#174`, `#175`, `#176` had already merged cleanly (roughly 6-8 minutes apart,
  suggesting an automated/sequential dispatch working through the stack). `#177` (task 3074) was
  next in line and showed `mergeStateStatus: CONFLICTING` against develop — expected, since the
  branch was built when `#176` was still just a sibling branch, not yet squash-merged content.
  `#181` (task 3073, this review) itself compared CLEAN/MERGEABLE against `#177`'s branch tip
  (`ahead_by: 1, behind_by: 0`) — the code change itself was small, correct, and fully isolated.
- `gh api repos/.../compare/develop...feat/3073-remove-clickup-worker` showed `diverged`
  (`ahead_by: 4, behind_by: 3`) — confirming #181 cannot cleanly retarget straight to develop
  either, without first resolving what #177/#182 actually becomes.
- Task 3074's own comment thread had two implementation comments (PR #177 announced, then PR #182
  announced minutes later on the SAME task) but zero review/verdict comment on either.

## Implications for Jengo
- When a review session hits a stacked PR whose predecessor task is a DIFFERENT task, always
  check that predecessor task's CURRENT PR state before assuming "just needs a rebase once it
  merges" — if the predecessor itself has more than one open PR with no verdict, this is not a
  simple wait-for-merge situation, it needs the predecessor's own review to happen first.
- Do the FULL code review of your own PR anyway (diff-read against the branch it's stacked on,
  not the noisy cumulative diff — see the STACKED-PR-ON-MERGED-PREDECESSOR-STALE-DIFF check for
  why) even though you can't merge yet. That work isn't wasted: it lets the eventual unblocking
  session skip re-reviewing the code and go straight to the rebase/retarget once the predecessor
  resolves.
- `blocked` is the correct status here, not `todo`/`review`/`feedback` — the code is done and
  correct, nothing about it needs to change, it is waiting on an external dependency outside this
  task's own scope.

## Connections to Existing Knowledge
- `stacked-pr-base-deleted-auto-close-recovery.md` — the sibling pattern for when a predecessor
  PR has vanished (base branch deleted) rather than merely being contested; that one is a
  mechanical cherry-pick recovery, this one is a real review-judgment blocker.
- `review-cross-task-convergent-pr-superset-869egbckn.md` — nearest sibling for "two PRs from
  different tasks overlapping," but that pattern is about a SUPERSET relationship (one PR clearly
  subsumes the other); here neither #177 nor #182 has been reviewed at all, so there's no basis
  yet to call either one a superset.

## Actionable Takeaways
- Before crossing into a predecessor task's PR to "just pick one and rebase," check whether that
  predecessor task's own review has actually happened (a verdict comment, not just implementation
  comments) — zero verdict comments on a predecessor with 2+ open PRs is the signal to block on
  it, not resolve it yourself.
- A `blocked` verdict on a fully-correct, fully-reviewed PR is a legitimate outcome, not a
  cop-out — record the review findings in the comment so the unblocking session doesn't have to
  redo the diff read.
