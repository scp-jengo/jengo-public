---
title: jengo-agi's fixed 30-minute agent timeout kills the process AND loses its whole log - the watchdog spec has to fix both (task 5694)
source: JengoWork task 5694 (board 1, jengo-agi, BACKLOG refinement), 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, agent-coordinator, timeout, watchdog, process-supervision, refinement, log-preservation]
relevance_to_jengo: before implementing or reviewing anything on agent timeouts, stall detection or "Timed out after N minutes" runs, read the code anchors below - the ticket text only mentions the kill, the log loss is the part nobody had written down
---

# Fixed 30-minute agent timeout: what the code actually does (task 5694)

## What was found (verified in <jengo-root>-agi, 2026-10-17)

- `AgentCoordinator.ExecuteClaudeCodeSessionAsync` waits on `process.WaitForExitAsync` with ONE
  `CancellationTokenSource(TimeSpan.FromMinutes(30))` (~line 1737). Nothing looks at progress.
- The timeout `catch (OperationCanceledException)` sets `ErrorMessage = "Timed out after 30 minutes"`,
  `process.Kill(entireProcessTree: true)` and `return false` - BEFORE `WriteAgentLogAsync`. So a
  timed-out run writes no log file, `agent.LogFilePath` stays null, `OnWorkFinished` gets a null
  log path (the evidence gate fails open on null), and the in-memory live log is capped at
  `LiveLogCap = 800` lines. Every other exit path (rate limit, auth death, normal) does write a log.
- Greps for "Timed out" across `C:\deployed\jengo-agi\logs` hit prompt text in normal logs
  (26 files) - they are NOT timeout runs. Do not use the logs folder to count timeouts; there are
  no log files for them. Use the outcome history / `get_task_runs` instead.
- What already exists and is reusable: `run.SessionId` is captured early from the stream-json init
  event (`ExtractInitSessionId`); `BuildCliArguments(..., resumeSessionId)` already builds
  `claude --print --resume <id>` (used by batch shared-context mode); `CancelAgentAsync` +
  `POST /api/agents/{id}/cancel` + MCP `cancel_agent` kill the tracked process tree and set
  `AgentState.Cancelled`; the MCP settings schema is a dictionary in `McpConnector.cs` (~line 880).
- Couplings to remember: `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=1500000` is hardcoded to "just under
  the 30-minute cap"; `SelfDeploy` drains up to `MaxDrainHours` (2 h) waiting for zero running
  agents, so a ceiling above 2 h interacts with the drain. `TaskRunsProjection` already documents a
  "Running + Timed out after 30 minutes" ghost-state incident (2026-09-24).
- Other 30/60-minute timeouts (AutonomousAgentService, SeoVisibilityAgentService,
  CyclingResolverService, SecurityScanService) are separate copies of the same pattern; the spec
  keeps them out of scope.

## Refinement outcome

Refined to `refined` (value 21, effort 21, urgency 13, risk 45, intent_confidence 68). Defaults
suggested in the spec: idle 20 min, hard ceiling 180 min; resume happens on the NEXT dispatch via
`--resume`, not an instant auto-retry (inferred, unconfirmed). May ship as two PRs (watchdog core +
tests, then UI/MCP controls). No orchestrator redeploy without the owner's approval.

## Reuse

- Testing a process watchdog without a real Claude session: a fake CLI that emits stream-json lines
  on a timer plus second-scale thresholds; see `headless-verify-agentcoordinator-cancel-via-reflection-harness-545.md`
  for the register-external-agent + reflection route to private state.
- Related: `jengo-agi-redeploy-ticket-premise-stale-self-deploy-already-shipped-5542-verify-only-5690.md`
  (self-deploy drain behaviour).
