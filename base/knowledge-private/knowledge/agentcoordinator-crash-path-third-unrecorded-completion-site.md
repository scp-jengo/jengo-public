---
title: AgentCoordinator has a third, silent completion path beyond the two a task's own technical notes named
date: 2026-08-12
task: 365
repo: jengo-agi
---

## What

Task 365 ("daily task success/failure dashboard") named exactly two write sites for
`AgentState`/completion in its own Technical Notes: `AgentCoordinator.cs:519` (normal spawn
completion) and `:982` (`CompleteExternalAgentAsync`). Both are real and both needed the new
`TaskOutcomeHistoryService.RecordOutcome(...)` call.

Grepping the file for every `agent.State = AgentState.Failed` assignment (not just the two
cited line numbers) surfaced a third: the `catch (Exception ex)` block inside the same
`Task.Run` background lambda that hosts the normal-completion path. Before this task, that
catch block did:

```csharp
catch (Exception ex)
{
    _logger.LogError(ex, "Agent {AgentId} crashed", agentId);
    agent.State = AgentState.Failed;
}
```

— it set `State` but never set `CompletedAt` and never called `BroadcastAgentEventAsync`. A
session that threw an unhandled exception (as opposed to finishing with a non-zero exit code,
which the normal path already handles as `success = false`) silently became a `Failed` agent
with a null `CompletedAt`, invisible to anything that reads that field, and with no
"completed"/"failed" broadcast event for the dashboard's live console.

## Why this matters

A task description's own "here are the write sites" claim is a starting point, not a ground
truth — it names the sites the task's author (or a prior grep) happened to find, which can
miss a structurally-identical sibling site nearby. This is the same shape of gap as the
`stale-comment-claiming-shared-content-locates-missing-wiring` and
`opt-in-wiring-gap` pattern family already in this knowledge base, just at the level of "how
many places does a state transition get written" instead of "how many callers wire a shared
helper."

Concretely for `AgentCoordinator.cs`: any future change to how agent completion is recorded,
broadcast, or persisted (outcome history, metrics, notifications) must grep for **every**
`agent.State = AgentState.(Completed|Failed)` assignment in the file, not trust a
task's own line-number citations. As of this task there are three: the normal-completion
path (~519), the crash `catch` block (~534, previously silent), and
`CompleteExternalAgentAsync` (~982).

## Fix applied

Added `agent.CompletedAt = DateTime.UtcNow;` and the same `RecordOutcome(...)` call to the
catch block, matching the other two paths — a crash now durably records as a `Failed`
outcome with a real timestamp, same as any other failure.

## Connections

- [[jengoagi-agentcoordinator-exit-signal-reuse-pattern]] — same file, a different reusable
  "special exit" shape (rate-limit / silent-exit / instant-death signal detection); together
  these two documents cover the two axes (why did it end, where does the state get written)
  worth checking before any future AgentCoordinator completion-handling change.
- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — this task reused
  that exact harness pattern unchanged to verify the fix without booting the live orchestrator
  on this shared host; second confirmed occurrence of `$!` reporting the wrong PID for the
  backgrounded `dotnet run` process (harness PID via `$!` was 147366, the real listening PID
  via `netstat -ano | grep <port>` was 6556) — always resolve the PID via netstat before
  killing, never trust `$!` on this host for a `dotnet run`-launched process.
