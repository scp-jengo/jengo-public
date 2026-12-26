# Task 5670 (board 3): a delivered task re-enters Execute backlog via sprint start - verify, do not rebuild, do not re-park

**Date:** 2026-10-20 | **Repo:** <github-org>/taskmanager | **Role:** TODO template, execute backlog

## What happened
PR #457 (human move accepts below-threshold scores) merged on 16 Oct and the human acceptance was
`tested_accepted` on 17 Oct. Afterwards the task was moved acceptance -> execute backlog by hand (agent parked
it in execute input with a question), then the owner cut effort 5 -> 3 and sent it through quotation
(stale EUR 100 quote replaced by EUR 60), and on 20 Oct 11:26 a team member's "sprint 25 started" bulk-moved it
plan backlog -> execute backlog (activity row: `moved a team member a team member | plan backlog -> execute backlog | sprint 25 started`).
An agent was dispatched on a task with nothing left to build.

## Reading the signal
- `GET /api/items/{id}/activity` shows the move reason ("sprint N started"). A sprint-start move carries no note and is a
  bulk side effect, not a request for new scope. The first park already asked the question once; a second park would repeat it.
- Task description unchanged since the merge + no human comment after `mergedAt` => the HUMAN-TESTING-FAILED-AFTER-MERGE
  check does not fire.

## What worked
1. `git fetch`, detached worktree off `origin/develop` (verification only, nothing committed), `grep` for the hook.
2. `dotnet build --no-incremental`, then `dotnet test --no-build --filter ConfidenceAutomationApiTests` -> 29/29.
3. Redo the mutation check yourself: put `false &&` in front of the call-site `if` in `TransitionEventService`,
   rebuild, rerun -> 3 tests fail (incl. the first). `git checkout --` the file, confirm no tracked diff, remove the worktree.
4. One TL;DR comment, then `PUT {"status":"execute ready"}` -> lands in `review backlog` by itself (board 3 rule, see
   taskmanager-5972 doc). Review/testing then close it against the merged PR.

## Gotchas
- Wider filter `FullyQualifiedName~Transition` also catches `SprintLifecycleApiTests`; 2 fail on UNMODIFIED develop
  (lane-id expectations 15 vs 19, 40 vs 44) - unrelated, do not chase them in a different task.
- **Agents cannot raise `implementation_confidence` above the human-set value** (HTTP 403 body, task 5447:
  "agents cannot raise implementation_confidence above the human-set value (88); only a human may raise it"). Do not put
  "88% -> 90%" in the rationale comment before the PUT answered; PUT first, comment after, or keep the value. I posted the
  wrong line and needed a correction comment (comments cannot be deleted).
- Pre-POST race re-check before each comment: ids 30167 was newest each time, nothing raced.

Related: taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready (execute ready lands in review backlog),
the 5995/6019 "human move out of an input lane = decide, do not re-park" feedback.
