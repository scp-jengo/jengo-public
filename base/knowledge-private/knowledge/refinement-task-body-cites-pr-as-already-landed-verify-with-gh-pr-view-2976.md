---
title: A backlog task's own body can narrate a predecessor PR in past tense ("Task N (PR #M) added X") when that PR is still open — verify with gh pr view before drafting Done-when around X existing
source: JengoWork task 2976 (jengo-agi, board 1), 2026-09-07
type: discovery
date_integrated: 2026-09-07
tags: [refinement, hard-predecessor, github-pr, task-metadata-trust, jengo-agi]
relevance_to_jengo: applies to every refinement pass on a task whose description cites a sibling task/PR number in past tense as having already shipped something the current task depends on
---

# Task body cited PR #163 as already having added the endpoint it depends on — PR #163 was still open

## Core Claims

1. Task 2976 ("Wire dispatched-session worktree self-report into the dispatch prompt (follow-up
   of 1962)") opened with: "Task 1962 (PR #163, https://github.com/<github-org>/jengo-agi/pull/163)
   added AgentCoordinator.ReportSessionWorktree and POST /api/agents/{agentId}/worktree ... That
   endpoint/method exist and are unit-tested." Grepping the local `develop` checkout for
   `ReportSessionWorktree`/`worktree` found nothing in `Program.cs` and nothing wired anywhere.
   `gh pr view 163 --repo <github-org>/jengo-agi --json state,mergeable,mergeStateStatus` returned
   `state: OPEN`, `mergeStateStatus: CLEAN`, `mergeable: MERGEABLE` — the PR exists and its diff
   does contain exactly what the task described, but it had never merged into develop. The
   sibling task (1962) was still sitting at `review`, not `testing`/`done`.
2. This is NOT the duplicate-ticket "closed" mislabel pattern in
   [[duplicate-ticket-description-misstates-predecessor-as-closed-793]] — that family is about a
   task falsely claiming ANOTHER TASK's status word. Here the claim is about a GitHub PR's
   *content already being live*, phrased in confident past tense ("added X") with no status word
   or hedge at all — closer to the migration-footer trap
   (`refinement-migrated-ticket-original-task-id-reveals-stale-existing-prs.md`) but without a
   "Migrated ... original task" footer to trigger that specific check.
3. Likely mechanism: task 2976 was almost certainly filed by the same automated process that
   authored PR #163 itself (both reference `AgentCoordinator.ReportSessionWorktree` with identical
   phrasing) — a follow-up ticket written at PR-open time, describing the predecessor's own PR
   description as fact, before that PR had gone through review/merge. The gap between "PR opened"
   and "PR merged" is exactly where a follow-up ticket's premise silently goes stale.

## Implications for Jengo

- Whenever a backlog task's own body cites a specific PR number as the source of something it
  depends on, run `gh pr view <N> --repo <owner/repo> --json state,mergeCommit,mergedAt` as a
  matter of course during Phase 2 — regardless of whether the wording contains an explicit status
  claim ("merged", "closed") or a bare "migrated" footer. A confident past-tense verb ("added",
  "built", "implemented") in a task's own narration is not evidence the referenced PR is
  `MERGED`; it only proves the referenced PR *exists*.
- If the cited PR is still open: this is squarely the ordinary HARD PREDECESSORS case (see the
  refinement procedure's "PREDECESSOR CHAIN ALONE IS NOT ONE OF THESE OPEN DECISIONS" rule) — name
  the PR/task explicitly as the first Done-when checkbox and still move the ticket to `refined`,
  don't bounce to `needs input` just because the predecessor hasn't landed.
- Grepping the actual codebase for the specific symbol the task claims exists (here:
  `ReportSessionWorktree`) is a fast, cheap sanity check that catches this class of stale premise
  before it's baked into a refined spec's Done-when list as an assumed-true precondition.

## Connections to Existing Knowledge

- [[duplicate-ticket-description-misstates-predecessor-as-closed-793]] — sibling pattern, one
  level up (task-status claims vs. PR-content claims).
- [[hard-predecessor-at-review-not-merged-ship-behind-stub-interface]] — the TODO-implementation-
  time counterpart: what to do when the predecessor is merged-adjacent but not quite there yet
  (stub-and-degrade) vs. this refinement-time counterpart (name it as a blocking Done-when item
  and still refine).

## Actionable Takeaways

- Added `gh pr view <N> --repo <owner/repo> --json state,mergeable,mergeStateStatus` as a
  standard Phase-2 sanity check whenever a task body names a specific PR number in past tense,
  not only when a "Migrated ... original task" footer is present.
