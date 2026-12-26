# TaskManager: 11 red sprint lifecycle tests are two stale fixtures, not the phase-prefixed lane change (task 6144)

Date: 2026-10-20. Board 3 (Jengo Work), triage pass under the TODO template (prioritize backlog, score-first, no PR).

## What the ticket claimed vs what was true

The ticket (filed by the 6130 review of PR #606) said 11 of 33 tests in the sprint filter were red on develop with `expected lane id 65, actual 69`, and guessed the cause was the phase-prefixed lane-name change (PR #545). Reproduced on a fresh `origin/develop` worktree (60e61237): 11 red / 22 pass, all 11 in `SprintLifecycleApiTests`. The guess was wrong:

1. **10 tests: fixture confidence above the auto-advance threshold.** `CreateItemAsync` (SprintLifecycleApiTests.cs ~l.100) seeds `implementationConfidence = 90, reviewConfidence = 90`. Sprint Start moves the task into the automated `todo` lane via `SprintLifecycleService.StartAsync` (target = `FindTodoLane`, matched by NAME, so #545 is irrelevant). On entry `ConditionBasedAutoAdvance` (confidence at or above threshold 80) hops the task onward (todo id 15 -> id 19, i.e. past review). The tests then compare against `todo.Id`. Same mechanism as the PlanBlockedLane reds and the Waiting-lane fix in PR #581.
2. **1 test: status code, not lane id.** `DirectHumanMove_TodoToPlanned_IsStillRefusedByTheBackwardMap` expects 403; a refused back-step returns 422 `ScoreGateViolation` since PR #484 (admin-overridable). BackwardMovementApiTests already asserts 422.

## Probe that proved it (3 minutes)

In the throwaway worktree, change only the helper to `implementationConfidence = 50, reviewConfidence = 50`, `dotnet build` (the first build must be `--no-incremental`), rerun the filter: 32/33 pass, only the 403-vs-422 assertion left. Discard the probe (`git checkout --`, `git worktree remove --force`).

## Lessons

- A "likely cause" line in a bug ticket is a hypothesis. When Value/Effort hang on it, one build + one filtered test run on a fresh develop worktree is cheaper than the wrong effort estimate; the actual-minus-expected id offset (+4, +7) was the clue that the task moved onward, not that the lane was renamed.
- Every confidence-seeded fixture that lands a task in an automated lane (todo, review, testing) is exposed to the 5453 condition advance. Seed 50 against threshold 80 unless the test is about the advance itself.
- Fixture lane ids are positional: default template position N = board lane id N+1, so an id offset maps back to lane names (todo 15, busy 16, feedback 17, review 18, deployment 19).

## Related

- Sibling triage (same mechanism): knowledge for task 6102 (PlanBlockedLaneApiTests, PR #581 recipe).
- Origin: review of PR #606 (task 6130), where the 11 reds were first noticed and recorded as not caused by the agent-access change.
- Outcome on the task: V3 / E2 / U3 / IC92, comment 30745, landed in `schedule backlog` after `PUT status="prioritize ready"`.
