---
title: Review session finds its own PR already closed as duplicate, pointing at a stacked replacement chain
source: JengoWork task 3072 (board 1, Jengo AGI), review session, 2026-09-10
type: pattern
date_integrated: 2026-09-10
tags: [review, duplicate-pr, concurrent-dispatch, jengo-agi, stacked-pr]
relevance_to_jengo: speeds up the review flow whenever two dispatch runs collide on the same task and one side self-resolves before review starts
---

# Review session finds its own PR already closed as duplicate, pointing at a stacked chain

## Core Claim

The standard "Multiple open PRs exist" review branch assumes both candidate PRs are still
OPEN and the reviewer must compare them (draft vs non-draft, file completeness, etc.) to pick
a winner. A faster, distinct case: by the time review starts, ANOTHER agent session has
already noticed the collision and self-closed the losing PR with an explanatory comment naming
the authoritative replacement — sometimes a whole stacked chain of PRs covering several
sibling tasks at once (e.g. "#175 (3075) → #176 (3072) → #177 (3074) → #181 (3073), merge
after #174, in that order"). When this happens, do not re-run the open-PR comparison logic at
all — parse the closing comment for the task-id→PR-number mapping, find the PR number
corresponding to THIS task, and go straight to verifying that one (it may already be merged,
routing into the standard "PR already MERGED" review path).

## Evidence (task 3072, 2026-09-10)

- Task 3072's only PR link in ClickUp/JengoWork comments was #180, opened by an earlier
  session of this same task.
- `gh pr view 180` showed `state: CLOSED`, `mergedAt: null`, `mergeable: MERGEABLE` (not a
  merge conflict — it was closed by choice, not because it became unmergeable).
- The PR's own comments (posted by the `<github-org>` account — i.e., a prior agent session, not
  a human) explained: a parallel run had independently implemented the same 4 sibling tasks
  (3075/3072/3074/3073) as a stacked chain, and named the exact PR numbers and merge order.
  The second comment confirmed it was closed as a duplicate for exactly that reason.
- Cross-checking `#176` (the task-3072 link in the named chain) showed it was already
  `MERGED` into `develop`, cleanly stacked on top of `#175` and `#174` (both already merged
  ahead of it). The correct move was to verify `#176`'s actual incremental diff (via
  `git diff <predecessor-sha> <merge-commit-sha>`, since `gh pr diff` on a stacked PR shows a
  stale cumulative diff — see the STACKED-PR-ON-MERGED-PREDECESSOR-STALE-DIFF check) against
  the task's acceptance criteria, then move straight to `testing` — never re-review or reopen
  the closed `#180`.

## Key Relations

- Complements [[review-same-task-duplicate-pr-newest-is-inferior-draft-869e8pt0z]] (both-open
  comparison case) and the STACKED-PR-ON-MERGED-PREDECESSOR-STALE-DIFF check (task 657/PR
  #107) — this is the "one side already resolved itself" variant of the same collision family.
- The closing comment itself is a reliable source of truth here specifically because it was
  posted by the org's own bot account with a concrete PR-number mapping, not a vague "someone
  else is handling this" — always verify the cited replacement PR's actual merge state rather
  than trusting the comment's claim blindly, same as any other prior-session claim.

## Reuse

When a review session's only linked PR is CLOSED + not merged + not a draft + no obvious
merge conflict, read its own comments before assuming it was rejected — a same-org bot comment
naming a specific replacement PR number for this exact task is common under concurrent
todo-dispatch and is cheap to verify (one `gh pr view` call) before falling back to the
heavier both-PRs-open comparison flow.
