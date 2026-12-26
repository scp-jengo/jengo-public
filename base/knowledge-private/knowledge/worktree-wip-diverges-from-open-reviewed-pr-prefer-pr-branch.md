---
title: A task-ID-matching worktree can hold a divergent, larger WIP rewrite that should be ignored in favor of an already-open, already-reviewed PR
source: task 869efqfd4 (jengo-agi, "Add a JengoWork worker"), 2026-08-08
type: pattern
date_integrated: 2026-08-08
tags: [worktree, pr-routing, step-0, false-positive, scope-creep]
relevance_to_jengo: directly extends the Step 0 "check for existing PR" protocol every TODO/orchestration dispatch runs
---

# Worktree WIP diverging from an open reviewed PR — prefer the PR branch

## Core Claims

1. `git worktree list` finding a path/branch that matches the current task ID is NOT
   automatically the right base to build on — it can be a *different, divergent, larger*
   implementation attempt than the one already reviewed and open as a PR.
2. When an open PR already exists for a task, with specific, narrow reviewer feedback,
   that PR branch is definitionally the correct base — regardless of what other WIP exists
   in a same-task-ID worktree.
3. A large uncommitted diff is not evidence of *more* progress. It can be evidence of an
   abandoned redesign a prior session started instead of doing the narrow fix the reviewer
   actually asked for.

## Key Concepts

- **Task-ID worktree ≠ canonical worktree.** The existing "STRUCTURAL CROSS-CHECK" step
  (`gh-pr-list-open-state-false-empty-crosscheck-worktree.md`) and "ABANDONED-WIP-NO-PR
  VARIANT" (`worktree-pending-diff-prior-session.md`) both assume the discovered worktree
  is either (a) the only lead when no PR exists yet, or (b) worth reconciling forward. They
  don't cover the case where a *different, competing* PR/branch already exists and is the
  one carrying real reviewer sign-off.
- **Signature-shape drift as a smell.** In this case the WIP had renamed a field
  (`JengoWorkListId` → `JengoWorkBoardId`), changed a delegate signature
  (`Func<WorkItem,Task>` → `Func<string,string,Task>`), and introduced a new abstraction
  (`ITaskSourceClient`) — none of which the actual reviewer comment asked for. That's the
  tell: compare the WIP's diff shape against what the reviewer's comment literally lists as
  broken. If the WIP changes things the reviewer never flagged, it's a parallel attempt, not
  a continuation of the reviewed line of work.

## Architecture / Mechanism

Sequence that surfaced this:
1. `Step 0` fetched ClickUp comments → found PR #67, with a *specific 2-bug* review comment
   (a field never copied in `UpdateProjectFull`, a wrong drive letter in a vault-key path
   string) and the task bounced back to `todo`.
2. `git worktree list` in the base repo showed `869efqfd4-jengowork-worker`, a worktree
   already named for this exact task ID.
3. That worktree had ~330 lines of *uncommitted* changes across 10 files — far more than
   the 2 narrow bugs the reviewer named, touching files the reviewer comment never
   mentioned, and using a different field name than the one the reviewer's comment cited
   verbatim (`JengoWorkListId`).
4. Diffing the WIP against the actual PR branch (`origin/feat/jengowork-worker`) confirmed
   it was a structurally different implementation, not a superset/fix of the reviewed one.
5. Correct move: leave that WIP file untouched (don't delete, don't ship it), open a
   *second* worktree tracking the actual PR branch by name, apply only the 2 fixes the
   reviewer named, and push there.

## Implications for Jengo

- When Step 0's structural cross-check (`git worktree list`) and the PR search (`gh pr
  list`) disagree — worktree suggests one thing, PR search finds a different, real, open,
  reviewed PR — the PR wins. Don't reconcile the worktree's uncommitted diff into the PR
  unless it visibly overlaps with what the reviewer actually asked for.
- Don't delete the divergent WIP either — it might be a legitimate exploration the human
  wants revisited later (e.g. the `ITaskSourceClient` abstraction may be a deliberate
  future refactor). Just don't let it silently become "the fix" for a differently-scoped
  review comment.

## Connections to Existing Knowledge

- Extends `worktree-pending-diff-prior-session.md` (ABANDONED-WIP-NO-PR VARIANT) — that
  pattern assumes no PR exists yet; this is the sibling case where a PR *does* exist and is
  the one to trust.
- Extends `gh-pr-list-open-state-false-empty-crosscheck-worktree.md` — that pattern trusts
  the worktree over a false-negative `gh pr list`; this one is the opposite: `gh pr list`
  (via ClickUp comment history) correctly found the real PR, and the worktree was the
  red herring.
- Related: `abandoned-worktree-reuse-reintroduces-cut-scope.md` — same family of bug
  (reusing a worktree whose scope no longer matches the ground truth), different specific
  cause (scope narrowed by description-rewrite there, vs. a competing unreviewed rewrite
  here).

## Actionable Takeaways

- Added a STEP-0 sub-case to `BuildTodoTaskPrompt` (jengo-agi `AgentCoordinator.cs`):
  before reusing a task-ID-matching worktree's uncommitted diff, diff its file list and
  field/API names against the ACTUAL reviewer comment's literal wording. If the WIP
  changes things the review never named, treat the WIP as a parallel dead end and build
  the fix directly on the real PR's branch in a fresh worktree instead.
