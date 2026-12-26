# Prioritize and schedule handlers always spawn a full agent session; IsRuleBased is a dead flag (task 6217)

Date: 2026-10-21. Source: JengoWork task 6217 (board 3), requested by the owner in meeting 0XWLF7 (16:43-16:46 UTC), scored in the prioritize lane as V13 / E13 / U8 / IC70, landed in `schedule backlog` via the ready auto-advance (no hold).

## Finding
- `jengo-agi` `Services/TransitionExecutorService.cs` `DispatchAsync` ALWAYS calls `AgentCoordinator.SpawnAgentAsync(work)`. `ResolveWorkType` maps lane kinds to `ClickUpTask_TODO/REVIEW/BACKLOG`, so a prioritize or schedule handler fire becomes the full ~60 KB TODO-template Claude Code session (worktree rules, PR search, comment-history reads). That is the "agent bootstrap, search Jengo prompts for full-suite instructions, fetch PRs and comments" the owner saw on screen.
- `Services/PhaseHandlers/PhaseHandlerRegistry.cs`: `PrioritizeHandler.IsRuleBased => true` (a test asserts it), `ScheduleHandler.IsRuleBased => false`. The flag is only echoed into the prompt (`TransitionExecutorService.cs` ~line 198, "Rule-based (no LLM required)"); NOTHING branches on it. The building blocks for a lightweight path (`WritableFields`, `AllowedTargetLaneTypes`, `DefaultConfidence`, `IsRuleBased`, and the optional fail-safe `JevPreflightService` OpenRouter client) already exist.
- Live evidence (`GET /api/boards/3/handler-runs`, last 50 rows, 2026-10-21): 19 schedule-backlog runs and 6 refinement-backlog runs still `dispatched` with no outcome, 2 refinement runs `completed`, 23 deploy runs `superseded`. No schedule run has ever reported an outcome: the run id never reaches the session (task 5958, `stateHandler.correlationId` vs top-level `correlationId`).
- Capacity: 8 slots held by full sessions; 503 `no_capacity` refusals burn the 3 `MaxDispatchAttempts` in about 3 minutes (60 s x attempt), see task 6013.
- NOT explained yet: the 5x "canceled due to the configured HTTP client timeout" on `prioritized backlog`. TaskManager's `transition-events` client has a 30 s timeout (`Program.cs` ~314, `TransitionEvents:WebhookTimeoutSeconds`), and `/api/transition-contracts/execute` awaits `DispatchAsync`; no failed rows in today's runs, so it needs a live TaskManager/AGI log check, not more code reading.

## Implication for the fix (refinement should decide)
1. Schedule is a pure function of value / effort / urgency / lane load: do it in code, no model, report through the outcome endpoint (needs 5958 first).
2. Prioritize needs judgment: one small no-tools model call (Jev-style, fails safe to the full session), not a session.
3. A sweep for runs that stay `dispatched` or exhaust attempts, so a drained backlog does not depend on a model run reporting.
4. Open: which credential (Jev has no OpenRouter key today).

Related: [[taskmanager-6013-automated-lanes-stall-capacity-refusals-burn-retries-triaged-v8-e5-u8-ic70]], [[taskmanager-6020-schedule-backlog-already-automated-35-runs-superseded-root-cause-5958-triaged-v8-e5-u8-ic65]], [[jengowork-handler-session-no-correlation-id-cannot-report-outcome-5958]], [[jengo-agi-5398-jev-openrouter-pr275-merged-mid-review-script-wins-over-apikey-timeout-test-pr276-loop-bug-5584]].
