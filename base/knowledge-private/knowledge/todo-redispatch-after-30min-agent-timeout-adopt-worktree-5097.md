# TODO re-dispatch after a 30-minute agent timeout: adopt the dead session's worktrees, finish the tail (task 5097)

**Date:** 2026-10-08. **Task:** JengoWork 5097 (AUTH-00, IAM board 44), a large multi-repo deliverable.

## What happened

- Agent `agent-4b14c6` (ClickUpTask_TODO, task 5097) ran 10:50:43Z -> 11:20:45Z and was killed: coordinator state
  `Failed`, `errorMessage: "Timed out after 30 minutes"`. The re-dispatch `agent-91d666` started three seconds later.
- The dead session had done nearly all the real work but none of the visible tail: PoC committed and pushed in
  `passwordmanager` (no PR), six docs written in `iam-system-5097` but still **untracked** (nothing committed), six
  follow-up tasks created, but **zero** task comments and status still `todo` (only `implementation_confidence=65` set).
  From the task's point of view it looked untouched except for one human comment.
- The Step 0 "live-vs-stale" protocol (repeat `git status` 3+ times over minutes) is the slow way to learn this.

## Fast, definitive check

`curl -s http://localhost:8199/api/agents` and look at the entry whose `currentWork` is the task id:

- earlier agent `state: Failed` + `errorMessage: "Timed out after 30 minutes"` and the only `Running` entry for that task
  is your own `agentId` -> the earlier worktree is **abandoned**. Adopt it now; no waiting window needed.
- a second `Running` entry for the same `currentWork` -> genuinely concurrent; stay read-only.
- cross-check your own process: walk `$PID` parents to the `claude.exe`; its creation time equals the task's
  `date_updated` (the dispatch touched the task) and the new agent's `spawnedAt`.

## What to do with an adopted dead-session tree

1. Re-verify its claims yourself: clean rebuild, then the tests it cites (`dotnet build --no-incremental` then
   `dotnet test --no-build --filter ...`; `dotnet test --no-incremental` is not a valid switch and fails with MSB1001).
   Full-suite failures: classify by test class and compare with the documented baseline instead of counting.
2. Read its docs for factual claims (spot-check evidence rows), run a secret scan over the new files.
3. Commit what is untracked (append to `AGENT_PROGRESS.md`, check the diff is pure addition), push, open the PRs
   (`--base develop`), then the comment, then busy -> comment -> review (see
   `jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md`).
4. Say plainly in the task comment that a previous session timed out and what you re-verified vs. did not re-run.

## Lesson for large tasks (30-minute budget)

Anything that spans several repos plus documents plus follow-up tasks does not fit in one 30-minute session if the
tail (commit, push, PR, comment, status) is left to the end. Commit and push each deliverable the moment it lands, open
the draft PR and post the "Started: <PR>" comment early, and keep the status move last. The dead session here lost
nothing, but only because the work was on disk; a killed session with uncommitted work in a *removed* worktree would have.

Related: `watchdog-live-concurrent-session-detection-before-worktree-edit.md`,
`fresh-concurrent-dispatch-open-unmerged-pr-short-circuit.md`.
