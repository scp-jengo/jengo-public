---
title: Testing-lane agent for jengo-agi (task 5005) - the unbuilt scope 1570 predicted, and the Rule 3 cap that makes the destination a the owner decision
source: JengoWork task 5005 (board 1, Jengo AGI), refinement pass 2026-10-05
type: discovery
date_integrated: 2026-10-05
tags: [jengo-agi, testing-lane, orchestration, confidence-scores, zero-tolerance-rule-3, refinement, jengowork]
relevance_to_jengo: a future session that implements 5005 (or is asked "can the agent move a task out of testing?") needs the touch-point list, the Rule 3 conflict and the lane-Automated trap without re-deriving them
---

# Testing-lane agent: what it takes, and why the destination needed a human answer

## Core Claims

1. the owner's ask ("Jengo AGI should also handle tasks in the testing lane, only when confidence is high enough; under 80% it stays in testing until a human reviews it") is exactly the "real, unbuilt scope" that [[jengo-agi-testing-status-human-owned-no-dispatch-lane-1570]] described on 2026-09-05. That note's three prerequisites still hold on `origin/develop`: `testing` sits in `TaskBoardStatuses.HumanOwnedStatuses` (`Services/TaskBoardModel.cs`), is skipped by `JengoWorkMonitor.PollForNewTasksAsync`, stripped from `MonitoredStatuses` by sanitizers in `Program.cs` and `OrchestrationService.cs`, and dropped by the universal human-owned guard at spawn time (also in the batch-mate path). There is still no `ClickUpTask_TESTING` work type or `BuildTestingTaskPrompt`; the status-to-worktype maps live in `Program.cs`, `OrchestrationService.cs`, `AgentCoordinator.cs` and `TaskChainProjection.cs`.
2. **Destination conflict.** "Stays in testing below 80%" only makes sense if 80%+ tasks leave testing. The server already allows it: `testing` and `acceptance` are both `LaneKind.Testing`, `LaneKinds.HumanOnly` is `{Done, Closed}`, and `DefaultBoardFactory.ExecutionAllowedTransitions` gives agents `testing -> acceptance | busy | feedback`. But zero-tolerance Rule 3 says "maximum agent status = testing", and `OrchestrationService`'s post-session gate text says "Agents never move a task past testing" (code only reverts `done`/`archive`). So advancing a task is a rule amendment, not just a feature. A refinement pass should not decide that alone: the spec was written with option A (advance to `acceptance`) and option B (never advance, only score and comment) and the task parked in `needs input` with a one-letter question.
3. **Trap: do not flag the testing lane `Automated` in TaskManager** to show it is AI-monitored. The default Tasks view filters to handling=human, which excludes `Automated` lanes server-side, so humans would stop seeing the very tasks (under 80%) they must still review.
4. **Trap: a testing run that fails cannot assume `testing -> todo`.** The agent transition graph from `testing` is `acceptance | busy | feedback`; `todo` is only reachable if the board does not enforce it. Spec says todo, falling back to feedback.
5. **Trap: a re-dispatch loop.** A task left in `testing` after a below-80 pass would be re-polled forever (the existing loop guard auto-blocks after ~10 passes). The spec requires one automated pass per entry into testing.
6. **Trap in the dispatch prompt itself:** the prompt's "Task URL" carries a JengoWork slug (`.../task/R0MeiXzztU`) that is NOT the API id. `GET /api/v2/task/<slug>` returns HTTP 200 with the SPA's `index.html` (text/html), not JSON. Use the numeric "Task ID" (here 5005).

## Implications for Jengo

- Confidence semantics already in the code: `test_confidence` is "set only after actually exercising the task on a test environment" (`TaskScoreGate.cs`); entering a testing lane needs `review_confidence` (gate 3 in `VerifyGateService`). Many shipped tasks carry `test_confidence` 70, so an 80 threshold is a real filter, not a rubber stamp.
- Enabling per board should reuse `MonitoredStatuses` (opt-in, default off); the weakest-link pickup rule (every recorded stage score 80+) and the run's own `test_confidence` 80+ to advance were my defaults, flagged as unconfirmed in the task comment.

## Connections

- [[jengo-agi-testing-status-human-owned-no-dispatch-lane-1570]] - the prerequisites list this task now needs built.
- [[jengowork-agent-testing-lane-gate-blocks-status-put-globally]] - history of which statuses agents can reach on JengoWork.
- [[human-requests-move-to-done-cap-at-testing-plus-file-promised-followup-424]] - precedent: a human's own words do not silently override the Rule 3 cap.

## Actionable Takeaways

- When the owner answers A or B on 5005: A means reword Rule 3 (one named exception, `done`/`closed` stay human-only) in the same PR that builds the lane, plus update `BuildJengoWorkApiNote()` and the post-session gate wording; B needs no rule change.
- Before building, re-read the task description (Done-when has the full checklist) and check `git log origin/develop` for any `testing` work type that landed meanwhile.
