---
title: Board 3 review re-dispatch after a bare human "approved" - close the redundant PR, exit via accept obsolete (not review ready)
source: JengoWork task 6068 (taskmanager PR #580), same day as task 6074 (PR #586)
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, board3, review-lane, redundant-pr, needs-input, accept-obsolete]
relevance_to_jengo: a review task whose PR re-merges an already-shipped feature has no good forward lane; picking the wrong exit sends a tester after nothing
---

# Board 3 review re-dispatch after a bare "approved"

## What happened
- Task 6068 ("merge PR review") reviewed PR #580, a rebased re-merge of a feature that PR #238 (v1.2.0) and PR #385 had already put on develop. Net diff: 2 files, +59/-4 (a duplicate test that breaks the test build with CS0111, plus an unrequested notes suffix on 403 messages).
- The first review session requested changes on the PR and parked the task in `review input` with an A/B ask (A recommended: close the PR; B: keep the overload refactor).
- the owner answered with ONE word, "approved", and moved the task `review input -> review backlog`. The dispatch prompt (TODO template) still carries the ORIGINAL description (the stale review checklist), so the real instruction is the last comment, not the description.

## Decisions
1. A bare "approved" on an ask that named a recommended option = take the recommended option. Closing a PR is reversible, so act, and put the residual ambiguity in the confidence reason (review_confidence 92 -> 90).
2. Close with `gh pr close <n> --comment`, keep the branch (restorable, nothing lost). <ci-account> token comes from `git credential fill`, passed as an inline `GH_TOKEN`.
3. Exit lane: from `review backlog` the lane table allows only execute backlog / review input / review ready. `review ready` auto-advances to `testing backlog` and would dispatch a tester for work that is already live. `execute backlog` would re-implement shipped work. `accept obsolete` (lane 1576) IS agent-settable from there (the `allowedTransitions` list does not show it, same as the "always reachable" note in the 5972 doc) and lands exactly there with no err body. Task 6074 used it first; I used `review ready` first, then corrected with a comment and a second PUT. Go straight to `accept obsolete`.
4. Do not touch implementation_confidence in a review-lane session (it belongs to the implementing stage); no code was changed, so no implementation score either.

## Mechanics worth remembering
- Gate comment first, then ONE status PUT; verify with a fresh GET (status + comment id).
- A PUT with `{"review_confidence":90,"review_confidence_reason":"...","status":"review ready"}` returned 200 and the body already said `testing backlog`.

## Connections
- taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted.md (lane table, execute ready auto-advance)
- taskmanager-5972-board3-review-lane-agent-moves-review-ready-lands-testing-backlog-todo-template-reaches-review-dispatch.md (review lane moves)
- needs-input-human-override-requests-decision-options-not-rediagnosis.md (why the A/B ask with a recommendation made a one-word reply sufficient)

## Actionable takeaways
- Redundant/duplicate PR + human "approved" -> close PR, comment, `accept obsolete`. Never `review ready`, never `execute backlog`.
- Read the comments, not the description, on a re-dispatch after `review input`.
