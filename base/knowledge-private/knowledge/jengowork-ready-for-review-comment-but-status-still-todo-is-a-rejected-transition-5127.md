---
title: Task 5127 - a "ready for review" comment with the status still at todo is a rejected transition, not missing work
source: JengoWork task 5127 (Jengo Assistant Gateway, board 78), TODO dispatch 2026-10-13
type: pattern
date_integrated: 2026-10-13
tags: [jengowork, lane-transitions, status-gate, todo-loop, board-78, verification, unstick-sweep]
relevance_to_jengo: explains why a finished task keeps being re-dispatched as todo, and what the cheap correct response is
---

# 5127: finished PR, task looped as todo for days

## What happened
- Task 5127 (gateway audio pipeline) was re-dispatched as TODO three times. Run 1 left a stub draft PR; run 2 left ~5,600 lines as unpushed wip commits; run 3 (agent-e0da59) finished everything: PR #10 ready, 861/861 tests, benchmark doc, a "PR #10 ready for review" comment, `implementation_confidence` 72.
- The task STILL read `todo` 4.5 hours later, so the orchestrator dispatched again. Cause: that run's `todo -> review` PUT was rejected and nobody read the response body. Board 78 only allows `todo -> busy -> review`, and the move out of `busy` needs a comment posted AFTER entering `busy` (gate name `comment`).
- Error text for the first failure: `transition from 'todo' to 'review' is not in the allowed transitions configured for this lane` (a 200 with an `err` body, not a 4xx). Second failure, after `busy` without a fresh comment: `{"gate":"comment","missing":["comment"]}`.

## Signature to recognise it
A task at `todo` whose newest comment says "ready for review" / "PR #N opened", with a non-null `implementation_confidence`, an OPEN non-draft mergeable PR, and a clean pushed worktree. This is NOT unfinished work. Do not rebuild anything.

## Cheap correct response (this session, ~15 tool calls)
1. Confirm the live state: task status, `gh pr view` (state, isDraft, mergeable), worktree `git status` clean and equal to origin.
2. Re-verify independently, not from the old comment: `dotnet build --no-incremental`, `dotnet test`, read the docs against the task's checklist, spot-check seams the tests did not cover (here: the gateway's STT request vs the sidecar endpoint).
3. Move on the lane's real path: PUT `busy`, POST a comment, PUT `review` with `implementation_confidence` in the same call. Read `err` / `gate` in EVERY status response.
4. Do the status moves BEFORE posting a comment that says "moved to review". This session posted the claim first, then had to post a one-line correction comment. Order: `busy` PUT, then the completion comment, then `review` PUT.

## Why it keeps recurring
The TODO prompt tells agents to move to `review`, but lane rules differ per board (37, 74, 75 and now 78 all need `busy` first; see `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md`). A session that finishes late in its time budget posts its summary and fires one status PUT; if that PUT is rejected there is no further turn to notice it. Starting the session by moving to `busy` removes the whole class.

## Related
- `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md`
- `backlog-task-fully-scored-but-never-transitioned-3148.md` (same family, backlog side)
- `gateway-protocol-4197-v1-contract-adopted-wip-behind-stub-pr-merge-onto-shared-pipeline.md` (same repo, same unstick-sweep pattern)
