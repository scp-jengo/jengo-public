---
title: TaskManager 6197 - SprintLifecycleApiTests red in the full suite too; two stale-test causes (fixture confidences vs condition-based auto-advance, 403 vs 422)
source: JengoWork task 6197 (board 3), prioritize-lane score pass, 2026-10-21
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, tests, release-gate, condition-based-auto-advance, backward-transition, triage]
relevance_to_jengo: a ticket's stated premise ("the full-suite gate passes") was contradicted by the build agent's own test-results.json; reading it first changed the scores and the fix scope
---

# TaskManager 6197 - 11 red SprintLifecycleApiTests

## Core claims

1. The ticket said the 11 failures are "filtered-subset fixture drift" and that "the full-suite build-agent gate passes". Both are wrong. `C:\buildagents\taskmanager\test-results.json` (commit 7640d6fb, 2026-10-21 07:07Z) lists exactly the same 11 `SprintLifecycleApiTests` names among 39 failures (3037 passed, `baselineExcluded` 0), and the 09:02Z log repeats it.
2. The tests do NOT assert absolute lane ids. They resolve lanes by name (`LaneAsync(c, boardId, "todo")`) and compare `(sprintId, todo.Id)`. A shifted id (expected 440, actual 444) means the item landed in a LATER lane of the same board.
3. Cause 1 (10 of 11 tests): `CreateItemAsync` in `SprintLifecycleApiTests.cs` seeds `implementationConfidence = 90, reviewConfidence = 90`. `ConditionBasedAutoAdvance.EvaluateEntryAsync` (Services/ConditionBasedAutoAdvance.cs, the "task 5453" skip) sees an automated Execute/Review lane whose stage confidence is already >= the 80 threshold and hops the task on entry: todo -> review -> deployment (todo + 4 lane ids on the v2.3 template). Dropping those two fields (keep `intentConfidence`) took the class from 13/24 to 23/24 passing locally.
4. Cause 2 (1 test): `DirectHumanMove_TodoToPlanned_IsStillRefusedByTheBackwardMap` expects HTTP 403, but the backward-movement gate now answers 422 with body `{"gate":"backward_transition","missing":[],"reason":"'todo' -> 'planned' is not on the backward movement map ..."}`. That is deliberate (task 5459, covered by `GateOverrideApiTests`), so the expected status is stale. The `Contains("backward movement map")` assertion still holds.

## Mechanism / how to reproduce

- Fresh detached worktree of `origin/develop` (4a60e943 here), then `dotnet test TaskManager.Api.Tests/TaskManager.Api.Tests.csproj --filter "FullyQualifiedName~SprintLifecycleApiTests"` -> 11 failed / 13 passed in ~11 s after the build.
- `dotnet test <project> --no-incremental` is NOT a valid switch on SDK 10.0.300 (MSBuild MSB1001 "Unknown switch"). For a clean rebuild run `dotnet build --no-incremental` first, then `dotnet test --no-build`.
- Confidence auto-advance only fires for agent score writes on an existing task, but the ENTRY path (`TransitionEventService.RecordCoreAsync` -> `ConditionBasedAutoAdvance`) fires on any move into an automated lane, human or agent, if the stage score is already set. Fixtures that pre-seed scores therefore change where a moved task ends up.

## Implications for Jengo

- Before accepting a ticket's "full suite is green" claim, read the build agent's `test-results.json` / `build-status.json` (and `scripts/release-gate.py` / `docs/release-gate.md` for what a red suite blocks). It took two file reads and flipped the diagnosis.
- Triage scores: V8 / E2 / U5 / IC85 on the Fibonacci scale. Value rests on these 11 being the largest block of the 39 reds that keep the release gate failing; effort is two test-only edits in one file. Other red classes (SprintManagementApiTests 6, PlanBlockedLane 2, SprintTimebox 2, WaitingLane 2, ExecutionLaneGuardrails 2, TerminalWorkflow 2, singles) probably share a cause, NOT verified.
- Side finding: the 09:00Z build run failed on `frontend src/SprintsView.tsx(757,246) TS1117` (duplicate object property), `deployedBranchVersion` 756 vs `developVersion` 762 (6 awaiting release). Not part of 6197; noted in the task comment only.

## Connections

- [[taskmanager-score-pass-values-snap-to-fibonacci-scale-write-comment-after-put-5989]] (score scale, PUT scores first, then comment, then `prioritize ready`, which lands on `schedule backlog`).
- `jengo-knowledge-private/knowledge/taskmanager-6193-swimlane-state-api-cannot-express-explicit-expanded-no-timestamps-no-role-ui-prioritize-v5-e5-u2-ic75.md` (same score-pass flow).
- feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first (stale bin/obj gives false failures; here the worktree was fresh so it did not apply).

## Actionable takeaways

1. Refinement/implementation of 6197: delete `implementationConfidence`/`reviewConfidence` from `CreateItemAsync` (set them explicitly only in tests that need them), change the one 403 expectation to 422, run the whole class, then the full suite, then sweep the other red classes for the same two causes.
2. Any new TaskManager integration fixture that creates items should leave stage confidences null unless the test is about the confidence pipeline.
3. In a prioritize-lane dispatch wrapped in the TODO template, a throwaway detached worktree for a read-only repro is fine (remove it with `git worktree remove --force` afterwards); do not commit from it.
