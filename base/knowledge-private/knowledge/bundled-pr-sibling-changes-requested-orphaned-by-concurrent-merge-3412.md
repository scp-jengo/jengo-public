---
title: One PR bundling N ClickUp tasks — a sibling task's CHANGES REQUESTED can be orphaned by a concurrent session merging the same PR for a different task
source: task 3412 (JengoWork board 37, JengoMail), 2026-09-14
type: discovery
date_integrated: 2026-09-14
tags: [review, concurrency, github, jengomail, bundled-pr]
relevance_to_jengo: applies to any repo/task style where one implementation PR is explicitly bundled across several ClickUp task IDs (a common JengoMail pattern - "Taken 3412-3416 zijn als één feature-branch geimplementeerd")
---

# Bundled multi-task PR: a sibling's CHANGES REQUESTED can be orphaned by a different sibling's merge

## Core Claim

When an implementer bundles several ClickUp tasks into one feature branch/PR (JengoMail does
this routinely - one commit message named 5 task IDs: 3412-3416), each task gets its own
independent REVIEW dispatch, but they all point at the exact same PR. Two of those dispatches
can race: one reviews the PR against a DIFFERENT task's (narrower) acceptance criteria, finds a
real, disclosed defect, and sends that task to `todo` ("moving to todo for this one fix") - a
few minutes later, a second dispatch reviews the SAME PR against ANOTHER bundled task's own
acceptance criteria (which the defect doesn't touch), finds it fully correct, and merges
(`--delete-branch`). The first task's fix now has no branch to land on; the todo-flow session
that eventually picks it up has to notice the branch is gone and start a fresh one off develop.

Confirmed 2026-09-14: task 3416 (JengoMail, "reply signature auto-insert") was reviewed at
12:59:47Z, found a real gap (no `.focus()`/`.setSelectionRange()` call anywhere, contradicting
the task's own explicit "cursor positioned above the signature" Done-when bullet), and was
moved to `todo`. Task 3412 (JengoMail, "Signature DB column + migration" - a different bundled
task in the exact same PR #26, scoped only to the backend column/self-heal-SQL/seed) was
reviewed independently at 13:07Z, found fully correct for ITS OWN scope (verified with a real
simulated pre-existing-DB self-heal run, not just a code read), and merged with `--delete-branch`
before ever checking the sibling task's own thread.

## Why this isn't a review mistake on either side

Task 3412's own acceptance criteria (DB column, self-heal SQL, seed) were 100% correct and
independently verified in the merged commit - nothing about that scope was wrong, and holding
task 3412 in `review` indefinitely to wait on an unrelated reply-window UX polish item would
just stall a fully-done, verified deliverable. This is the same "ORTHOGONAL-DEFERRED-DECISION"
shape covered elsewhere in the review protocol (a real, disclosed follow-up that the merging
task's own diff doesn't depend on is not a merge gate) - just discovered here in the narrower
form of "the follow-up is a DIFFERENT ClickUp task sharing the same PR," not a data/design
decision inside the same task.

## Detection

Before merging a PR you know is bundled across multiple task IDs (check the PR's own commit
message/body for a list of task numbers, e.g. "Taken 3412-3416"), grep
`jengo-knowledge-private/events/reviewer.jsonl` for the SAME PR number under the OTHER task IDs
named in that list:
```
grep '"pr":26' jengo-knowledge-private/events/reviewer.jsonl
```
A recent `changes_requested` entry for a sibling task on the identical PR is a signal worth a
quick read of that task's own comment thread before merging - not necessarily a reason to hold
your own merge (see above), but enough to decide whether to leave an informational comment on
the sibling task once you do merge, so its own todo-flow session isn't confused about a missing
branch.

## Resolution used here

Did not revert or hold the merge (task 3412's own scope was correct and independently verified).
Posted one informational, comment-only note on the sibling task (3416) explaining the branch is
gone and a fresh branch off develop is needed for its fix - no status change, no PR/branch
touched on that task, since it may already be assigned to a concurrent todo-flow session.

## Secondary finding, same session: a stale unpushed local merge commit on a feature branch

Separately, `git worktree add <path> <branch>` reused an EXISTING local branch ref
(`feature/task-3412-3416-mail-signature`) left over from an earlier verification session, whose
tip (`83df567`) was a LOCAL, never-pushed `git merge origin/develop` on top of the real PR commit
(`02aa7779`, matching `gh pr view`'s own `headRefOid`). `git merge-base --is-ancestor` confirmed
the real PR commit was a strict ancestor of the stale local tip, so nothing was lost - but
building/testing against the worktree as first checked out would have exercised a slightly
different tree than what would actually be merged (the local merge had pulled in an unrelated
sibling feature's develop commits). Fix: `git checkout <exact PR head SHA>` (detached) in the
worktree before verifying, not just the branch name, whenever a local branch with that name might
already exist from a prior session. Cleaned up by deleting both the worktree and the stale local
branch after the merge.

## Connections

- Extends [[review-orthogonal-deferred-decision-not-a-merge-gate]] to the cross-task-same-PR case.
- Adjacent to [[review-cross-task-convergent-pr-superset-869egbckn]] (that doc covers two
  DIFFERENT PRs from different tasks overlapping in scope; this is the inverse - ONE PR serving
  multiple tasks, where a fix cycle for one of them gets displaced by another's merge).
