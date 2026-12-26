---
title: Verifying a private AgentCoordinator kill-path via a public-API + reflection harness, without a full nested CLI dispatch
source: JengoWork task 545 (jengo-agi, "Add a way to cancel an in-progress agent run for a task")
type: pattern
date_integrated: 2026-08-23
tags: [jengo-agi, verification, testing, headless-orchestration, process-management, reflection]
relevance_to_jengo: jengo-agi has no test project at all, and its core dispatch method (ExecuteClaudeCodeSessionAsync) recursively launches a REAL nested `jengo.bat --orchestration` Claude Code session — so the obvious way to "really" verify a change to that method is expensive, slow, and risks interfering with this very host's own live orchestrator. This pattern gets genuine, real-process evidence without paying that cost.
---

# Verifying a private AgentCoordinator kill-path via a public-API + reflection harness

## Core Claims

1. `AgentCoordinator`'s constructor dependencies (`DashboardBroadcaster`, `EmotionChatClient`,
   `PromptConfigurationService`, `TaskOutcomeHistoryService`) are all lightweight and safe to
   construct with `NullLogger<T>.Instance` + a bare `HttpClient` — none of them touch a real DB,
   and `DashboardBroadcaster`'s broadcast calls wrap their body in try/catch, so even a `null!`
   `IHubContext` is safe (the exception is caught and logged, never thrown to the caller).
2. `AgentCoordinator` already exposes public, non-dispatch entry points —
   `RegisterExternalAgentAsync`, `SetAgentProcessId`, `CompleteExternalAgentAsync` — built for the
   autonomous-agent integration, that let a test register a fully-formed `AgentInstance` into the
   coordinator's live `_agents` dictionary WITHOUT going through `SpawnAgentAsync` (which would
   require real ClickUp/JengoWork credentials and launch a real nested CLI session).
3. A private field holding live state that a public method needs to manipulate (here:
   `_runningProcesses`, a `ConcurrentDictionary<string, Process>` added by this task) can be
   reached via one `typeof(AgentCoordinator).GetField("_runningProcesses",
   BindingFlags.NonPublic | BindingFlags.Instance).GetValue(coordinator)` call, cast to its real
   type — no `InternalsVisibleTo`, no test project, no build changes to the target project.
4. Combining 1-3 with a REAL spawned OS process (`Process.Start("powershell.exe", "-Command
   Start-Sleep -Seconds 120")`) produces a test that exercises the actual, compiled kill code
   path against an actual OS process — not a mock, not a re-implementation — while costing
   roughly one `dotnet run` of a ~90-line throwaway console project.

## Architecture / Mechanism

```
throwaway console project (separate .csproj, ProjectReference to the target Web SDK project)
  → new AgentCoordinator(NullLogger..., new DashboardBroadcaster(null!, ...), ...)
  → reflection: grab the private ConcurrentDictionary<string, Process> _runningProcesses
  → RegisterExternalAgentAsync("Test Agent A", "Test")   // public API, real AgentInstance, State=Running
  → Process.Start(...) a real long-running child process
  → SetAgentProcessId(agentId, process.Id)               // public API
  → runningProcesses[agentId] = process                  // reflection-set, simulates what the
                                                           // private ExecuteClaudeCodeSessionAsync
                                                           // would have done for a real CLI agent
  → await coordinator.CancelAgentAsync(agentId)           // the REAL method under test, public
  → assert: Process.GetProcessById(pid) now throws ArgumentException (really killed)
  → assert: a second, untouched "bystander" agent's process is still alive
```

A `Microsoft.NET.Sdk.Web` project (`OutputType=WinExe`, `UseWindowsForms=true` in this repo's
case) can still be referenced via `<ProjectReference>` from a plain console `Exe` project — the
console app only pulls in the library's public/internal-visible surface, it never has to host
the ASP.NET pipeline at all.

## Implications for Jengo

- This closes the gap between "read the diff and reason about it" and "actually run it" for any
  jengo-agi change that touches `AgentCoordinator`'s private state, without needing to either (a)
  add a real test project to a repo that has never had one, or (b) risk a duplicate/competing
  dispatch by booting a second full copy of the live orchestrator on this same host (see the
  existing `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` pattern for
  the sibling technique when the surface under test is an HTTP endpoint rather than a coordinator
  method).
- The "prefer a tracked live object over a re-looked-up-by-id fallback" design itself (point 3
  above, and the shipped `_runningProcesses` field) is a reusable structural answer to "how do I
  safely act on a resource whose numeric OS/DB id might get recycled between when I looked it up
  and when I act on it" — the same shape would apply to e.g. a file descriptor, a socket handle,
  or a DB connection pulled from a pool.
- Always delete the throwaway harness project after use (it lived outside any repo, under
  `C:/temp/`) — it is verification-only scaffolding, not something to ship or leave behind for a
  future session to trip over.

## Connections to Existing Knowledge

- Sibling pattern for the same repo, different surface (an HTTP endpoint rather than a
  coordinator method): `jengo-knowledge-private/knowledge/jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`
- General family of "prove it without a browser/full stack" verification techniques catalogued
  in `jengo-system-private/CLAUDE.md`'s Debugging & Testing section (this pattern was added there
  too, task 545).

## Actionable Takeaways

- Before reaching for a full local `dotnet run` of jengo-agi (or worse, a real nested CLI
  dispatch) to verify a `AgentCoordinator` change, check whether the public
  `RegisterExternalAgentAsync`/`SetAgentProcessId`/`CompleteExternalAgentAsync` trio plus targeted
  reflection on the one private field actually involved can produce the same real-process
  evidence at a fraction of the cost.
