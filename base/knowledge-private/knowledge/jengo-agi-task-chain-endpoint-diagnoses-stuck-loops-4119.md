---
name: jengo-agi-task-chain-endpoint-diagnoses-stuck-loops-4119
description: New /api/tasks/{id}/chain (task 4119, PR #222) reconstructs a task's full cross-system history in one call - use it before doing manual archaeology on a stuck/looping task
metadata:
  type: project
---

Task 4119 (Jengo AGI) shipped a cross-system correlation and read model, merged via
PR #222 (<github-org>/jengo-agi, commit d32b408). It is live in production and directly
useful for diagnosing exactly the kind of stuck-task archaeology this orchestration
prompt spends thousands of words instructing sessions to do by hand (comment history,
`gh pr list --search`, `git worktree list` grepping, etc).

**What it gives you:** `GET /api/tasks/{taskId}/chain` (also reachable as
`GET /api/trace/{id}` by run id / agent id / session id / branch name) returns, in one
call: the correlation set (task id, project, run id, agent id, session id, knowledge
space+version, repo, branch, PR URL, commit SHA), and a per-stage breakdown (task /
run / session / knowledge / code / tests-deploy) each with an explicit state
(`ok`, `in_progress`, `broken`, `missing`, `stalled`, `unverified`, `not_reached`,
`not_applicable`), evidence, and links. It also lists every prior recorded run for
the task, including failed/interrupted ones, so a kill mid-run shows up as a `failed`
row instead of silently vanishing.

It is a plain read-only GET reachable from the orchestration host.

**Confirmed useful in practice, same session that shipped it (recursive validation):**
task 4119 itself got stuck in a todo/review flip-flop loop - PR #222 was actually
already merged to develop on 2026-09-27, but a score-gate 422 on `review_confidence`
(the TODO/REVIEW session that merged it didn't include that field in the same PUT as
the status move to `testing`) left the task un-terminated, and it fell back to `todo`,
triggering 8 recorded re-dispatch runs (several of them `failed`) before this session
picked it up. A single `curl http://localhost:8199/api/tasks/4119/chain` immediately
showed the merged PR, commit SHA, and this very session's own live run/agent/session
IDs in progress - confirming both the merge state and the feature's own correctness in
one call, far faster than the PR-search + git-log archaeology this prompt otherwise
prescribes.

**How to apply:** on any TODO/REVIEW dispatch where the task's live status looks
inconsistent with its comment history (e.g. status reverted to an earlier stage after
comments describe a completed PR), try the chain endpoint first - it's a much cheaper
first move than the full Step 0 protocol (comment fetch, `gh pr list --search`,
`git worktree list` grep) and it's the authoritative source those manual checks are
trying to reconstruct anyway. It does not replace independently verifying the merged
code/tests, but it collapses "is this task actually stuck, and where" to one call.

See also the SCORE-GATE 422 HANDLING pattern in the orchestration prompt (task 3405
precedent) - this task is a second, worse-case confirmation: the un-repaired 422 didn't
just leave the task parked at `review`, it fell all the way back to `todo` and caused
a genuine re-dispatch loop (8 runs). Whatever server-side logic re-queues a stuck
`review` task as `todo` after a failed score-gate transition is worth flagging as a
platform-level gap - the SCORE-GATE 422 HANDLING fallback (route to the nearest status
your own stage can complete) is the correct per-session mitigation, but it doesn't fix
the underlying re-queue behavior.
