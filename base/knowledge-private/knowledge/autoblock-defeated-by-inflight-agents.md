---
id: autoblock-defeated-by-inflight-agents
tags: [clickup, orchestration]
domain: autoblock
---
# Auto-Block Defeated by In-Flight Agents

**Date:** 2026-04-18
**Source:** Watchdog session on ClickUp task 869cy8aeu (PR #396 SEO Batch Fix)
**Type:** System failure mode — orchestrator safety net circumvented

## The pattern

`OrchestrationService.AutoBlockTaskAsync` is designed as the final safety net against runaway task loops: once a task has been processed ≥10 times, it posts `[AUTO-BLOCKED]`, sets status=`blocked`, and clears the task from `_loopTracking` + `_taskCooldowns`. Intent: the task leaves the polling set permanently because `blocked` is not in `_enabledStatuses`.

Observed failure: auto-block fired on task 869cy8aeu at 13:47 UTC but the task immediately re-appeared in loop-tracking at 13:50 with `LastStatus=review`. Over the next 45 minutes the task cycled twice more before a compliant agent finally exited silently. Auto-block did not stick.

## Root cause

**Race between auto-blocker and in-flight agent sessions.** When `_loopTracking.ProcessCount` hit 10, there were still agent processes running that had been dispatched at ProcessCount 9 or earlier. Those agents:

1. Completed their work after auto-block ran.
2. Executed the `BuildReviewTaskPrompt` terminal-status branch: "already-shipped evaluate-merge → move task to `review` (terminal for this class)".
3. Issued `PUT status=review`, overwriting `blocked`.
4. Orchestrator polled, saw `review`, created a new `_loopTracking` entry (FirstSeen=13:50:31), count started from 1.
5. Repeat — the task can now accumulate 10 more processings before auto-block fires again.

Neither the orchestrator nor the agents checked for `[AUTO-BLOCKED]` in the comment history before committing a status change.

## Generalization

**Any safety-net mechanism that depends on a specific terminal state can be defeated by a concurrent writer that doesn't read the terminal marker before writing.** The fix is not to change the terminal state — it's to make every writer read the marker first and short-circuit.

This pattern shows up elsewhere in the codebase shape:
- Cooldown flags that a parallel agent can clear.
- "Do not re-queue" flags that rely on an agent reading the current status.
- Any "highest-authority" comment that later agents will overwrite if they don't parse comments first.

## Fix applied

1. `AgentCoordinator.cs` `BuildTodoTaskPrompt` + `BuildReviewTaskPrompt`: prepend a new short-circuit clause (placed *above* the existing duplicate-invocation check) — "if ANY prior comment starts with `[AUTO-BLOCKED]`, STOP IMMEDIATELY — no comment, no status change, no PR work".
2. `MEMORY.md` + `feedback_autoblocked_hard_stop.md` — future watchdog/review/todo sessions treat AUTO-BLOCKED as status-agnostic terminal.

## Stronger follow-up (not done this session)

The orchestrator itself could refuse to re-admit a task to `_loopTracking` if its comments contain `[AUTO-BLOCKED]`, regardless of current status. That'd belt-and-suspenders the fix — belt = agent prompts, suspenders = orchestrator polling filter. Worth doing when a future session already has `OrchestrationService.cs` open.

## Cross-connections

- `feedback_orchestrator_review_requeue_loop.md` — the ≥2 already-shipped short-circuit was the *first* attempt to plug this. It failed because agents that ran *before* a 2nd already-shipped comment existed still flipped status back to review. AUTO-BLOCKED short-circuit is the version that doesn't depend on comment count.
- `feedback_check_task_class_memory_before_terminal_status.md` — "terminal=review for evaluate-merge already-shipped" is the exact rule that drove the status-flip. Both rules are correct; the new rule is that AUTO-BLOCKED takes precedence over class-terminal conventions.
