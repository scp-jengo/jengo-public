---
title: jengo-agi — live-verify a service (NodeRegistryService et al.) without booting the risky full Program.cs host
source: task 1041 (JengoWork board 11, jengo-desktop), review session, 2026-09-09
type: technique
date_integrated: 2026-09-09
tags: [jengo-agi, testing, verification, node-registry, dashboard-broadcaster]
relevance_to_jengo: unblocks real live verification for jengo-agi service-layer PRs where a prior
  session settled for "code inspection only" because booting Program.cs is unsafe on this host
---

# Live-verifying a jengo-agi service without the full host

## Problem this solves

jengo-agi's `Program.cs` is a single large ASP.NET Core minimal-API host that, on startup, also
spins up real background services: ClickUp/JengoWork pollers, GitHub pollers, and — critically —
`AgentCoordinator`, which can dispatch real Claude Code sessions. Booting it on this shared
orchestration box to verify a small service-layer change (e.g. a new field on `NodeRegistryService`)
is genuinely unsafe, not just slow. A prior session (task 1962, PR #163, same day) explicitly
recorded choosing "verified the route wiring by code inspection instead" for exactly this reason —
correct caution, but it leaves service-layer behavior (does the persisted store round-trip the new
field correctly? does a heartbeat actually update it?) unverified by anything except reading code.

## The technique

Most jengo-agi services depending on `DashboardBroadcaster` don't need the real SignalR hub wired to
real clients — they just need *an* `IHubContext<DashboardHub>` instance that won't throw when called.
A minimal `ServiceCollection` with `AddSignalR()` registered gives you a completely real (not mocked)
`IHubContext<DashboardHub>` in a few lines, with zero network exposure and zero other background
services started:

```csharp
var services = new ServiceCollection();
services.AddSignalR();
services.AddLogging();
var provider = services.BuildServiceProvider();
var hub = provider.GetRequiredService<IHubContext<JengoAGI.Hubs.DashboardHub>>();
var broadcaster = new DashboardBroadcaster(hub, NullLogger<DashboardBroadcaster>.Instance);

var config = new ConfigurationBuilder()
    .AddInMemoryCollection(new Dictionary<string, string?> { ["NodeRegistry:EnrollmentKey"] = "test-key" })
    .Build();

var svc = new NodeRegistryService(config, NullLogger<NodeRegistryService>.Instance, broadcaster);
// svc.Enroll(...), svc.Heartbeat(...), svc.Get(...), svc.All() now exercise the REAL,
// currently-compiled service and its real JSON-file persistence (AppContext.BaseDirectory/nodes.json)
```

Drop this into a throwaway `[Fact]` in `tools/JengoAGI.Tests`, run it with
`dotnet test --filter <TestName>`, then delete the file before finishing the review (per the
standing "add, run, then remove before finishing review" convention already used elsewhere in this
checklist) — it should never land in the permanent suite unless it's actually worth keeping.

## Why this is safe where booting Program.cs isn't

`DashboardBroadcaster.BroadcastNodeUpdateAsync` only calls `_hubContext.Clients.All.SendAsync(...)`
inside a try/catch — with no real clients connected this is a complete no-op, not an exception.
`DashboardBroadcaster`'s constructor sets `_agentCoordinator = null!` and only touches it via
`SetAgentCoordinator`/other explicit setters that this technique never calls — so nothing here can
accidentally reach `AgentCoordinator.SpawnAgentAsync` or any poller. `NodeRegistryService` itself has
no dependency on those other services at all (`IConfiguration`, `ILogger`, `DashboardBroadcaster` is
its whole constructor).

## Generalizes to

Any jengo-agi service whose constructor is `(IConfiguration, ILogger<T>, DashboardBroadcaster, ...)`
with no other dependency chain back into `AgentCoordinator`/the pollers — check the constructor
signature first; if it pulls in `AgentCoordinator` or a poller service directly, this shortcut
doesn't apply and code-inspection-only (or a fuller, more deliberate isolated-host boot) is still the
right call.

## Connections

- Complements [[headless-verify-handwritten-schema-selfheal-via-old-branch-worktree-646]] (a
  different "verify without the risk of the real thing" pattern, for schema self-heal ordering).
- The caution this technique routes around is documented in task 1962's own AGENT_PROGRESS.md entry
  (jengo-agi PR #163): "booting the full host on this shared box runs real ClickUp/JengoWork/GitHub
  pollers and can dispatch real Claude Code sessions."
