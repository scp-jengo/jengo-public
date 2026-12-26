---
title: DataDrivenAI task 366 — build/dependency rot root causes, and a reusable Newtonsoft/System.Text.Json serialization gotcha
source: JengoWork task 366, PR #34, owner/datadrivenai
type: discovery
date_integrated: 2026-08-18
tags: [dotnet, di, serialization, git-rot, aspnetcore, newtonsoft, system-text-json]
relevance_to_jengo: recurring class of ".NET app that 'should just build/run' actually crashes at startup" bug, plus a genuinely reusable serialization gotcha likely to recur in any repo mixing Newtonsoft.Json and System.Text.Json
---

# DataDrivenAI task 366 — build/dependency rot root causes

## Core Claims

1. "Hasn't been touched since March, unknown if it still builds/runs" undersold the actual state: `dotnet build` succeeded cleanly (0 errors) the whole time — the rot was entirely at **runtime DI resolution** and **hardcoded machine-specific paths**, invisible to a build-only check.
2. `dotnet build DataDrivenAI.sln` succeeding is not proof an ASP.NET Core app will actually start — unregistered DI services and hardcoded paths only surface when something actually resolves them, which for a `BackgroundService` is at `IHost.StartAsync()`, well after `WebApplication.Build()` returns successfully.
3. Injecting `IEnumerable<T>` into a DI-constructed service eagerly constructs **every** registered `T`, even ones that look unrelated to the failure — a crash several layers away from the actual broken registration is a strong signal to check what implements the interface being enumerated, not just the direct dependency chain in the stack trace.
4. Newtonsoft.Json's `JToken` (and therefore `JObject`/`JValue`) implements `IEnumerable<JToken>`. If code round-trips an `object`-typed value through `Newtonsoft.Json.JsonConvert.DeserializeObject<object>(json)` and then hands the result to **System.Text.Json** for serialization (e.g. an ASP.NET Core minimal-API response), every scalar leaf silently becomes `[]` — System.Text.Json sees `IEnumerable<JToken>`, treats the value as a JSON array, and a `JValue` (leaf node) enumerates to zero children. No exception, no warning — just wrong data in every API response, everywhere `Data`/`Output` fields were read back from storage.
5. `.gitignore` entries are not retroactive. A `node_modules/` rule already present in `.gitignore` does nothing to a `node_modules` directory that was already force-`git add`-ed before the rule existed — it keeps showing up as tracked, keeps drifting from what `npm install` actually produces, and can end up missing files a real `npm install` would include (confirmed: the checked-in `vite` package was missing its entire `bin/` directory, breaking `npm run dev` on a clean checkout with zero indication why).

## Key Concepts

- **DI-registration rot**: a service class that compiles fine and is even referenced by other code, but was never added to the `IServiceCollection` — the failure mode is always at first resolution, and for background services that's application startup, not the specific request path that would "normally" exercise it.
- **Cascading eager resolution**: `AgentRoutingService(IEnumerable<IEventAgent> agents, ...)` — constructing `AgentRoutingService` (itself only reached because `EventOrchestrator`'s constructor needs `IAgentRoutingService`, itself only reached because 5 different `BackgroundService`s need `IEventOrchestrator`) forces DI to run every single `IEventAgent` factory, including one (`SpamDetectorAgent`) that calls `Directory.CreateDirectory()` on a hardcoded path with no fallback. The resulting stack trace is 15+ frames of pure DI plumbing before it reaches the actual offending line.
- **Serializer-mismatch corruption**: two JSON libraries in the same solution (Newtonsoft for storage/EF Core interop, System.Text.Json for ASP.NET Core's own request/response pipeline) is common and fine — the bug only appears when an *untyped* (`object`) value crosses from one library's deserializer into the other library's serializer. Typed round-trips (`Dictionary<string,string>`, a real POCO) are unaffected; only `object`/`dynamic` targets are at risk.

## Architecture / Mechanism

The specific chain that crashed `DataDrivenAI.API` at startup, in order encountered (each one only visible after fixing the previous):
1. `EventStoreDbContext` pointed at `E:\data\datadrivenai\eventstore.db` (no fallback in config) → `SqliteException: unable to open database file` during the explicit `EnsureCreatedAsync()` call in `Program.cs`, before `app.Run()`.
2. `ClickUpBacklogMonitorWorker`'s DI factory called `sp.GetRequiredService<IEventBroker>()` — `IEventBroker`/`EventBroker` was never registered anywhere in the solution (confirmed via full-repo grep) → `InvalidOperationException` the moment `ClickUpBacklogMonitorService` (a hosted service) was constructed during `IHost.StartAsync()`.
3. `ClickUpReaderService`'s constructor needs the **API-local** `ClickUpClient` (`DataDrivenAI.API.Services.ClickUpClient`, the one with `GetTasksAsync`) — but only the near-identical `DataDrivenAI.Hosting.Services.ClickUpClient` (no `GetTasksAsync` at all) was registered via `AddHttpClient`. C#'s same-namespace-wins name resolution meant the file compiled fine (`ClickUpClient` unqualified resolved to the local one), but DI had never heard of it.
4. `SpamDetectorAgent`'s constructor calls `Directory.CreateDirectory(@"E:\data\email\spam_examples")` unconditionally — reached only via the `IEnumerable<IEventAgent>` cascade above.
5. ~20 total hardcoded `E:\data\...` literals across `backend/`, `library/`, `tray/`, `autonomous-coder/`, `dashboard/DataDrivenAI.Dashboard/` (the .NET one) and one test assertion.

## Implications for Jengo

- When a task frames a dormant repo as "unknown if it builds" — run the build first, cheaply, before assuming the rot is build-level. It very often isn't; it's DI/config rot that only a real `dotnet run` surfaces.
- When an ASP.NET Core app crashes at startup with a deep DI-resolver stack trace, don't stop at the first frame that looks like "your" code — walk to the actual leaf constructor throwing, then check whether it's reachable via an `IEnumerable<T>` injection elsewhere. The proximate crash site and the actual owning feature can be unrelated.
- Before trusting an event/data field coming back from any storage layer that mixes Newtonsoft and System.Text.Json in the same request lifecycle, check whether the read path deserializes to `object` with Newtonsoft and the write-out path serializes with System.Text.Json (or vice versa). If so, verify with a live round-trip — `curl` the endpoint and actually look at a scalar field, don't just check the HTTP status code.
- A checked-in `node_modules` (or any dependency directory) that predates its own `.gitignore` rule is a standing trap — `git status` looks clean (nothing new to add) but the tracked tree can silently diverge from what a real `npm install`/`pip install`/etc. would produce. If a "works on the committer's machine but breaks cleanly checked out" report ever surfaces, check `git ls-files <dep-dir> | wc -l` before assuming it's a lockfile/version issue.

## Connections to Existing Knowledge

- Corrects a stale claim in [[datadrivenai-eventbus-board-repo-and-subsystem-map]] — see the addendum added to that file this session. The two-subsystem split it documents is still accurate, but its claim that "pollers don't publish to the bus yet" was wrong: they publish to `IEventOrchestrator` (subsystem 2), which is also what the dashboard's live event feed actually reads from. `DataDrivenAI.Core.Events.EventBroker` (subsystem 1) is the smaller, separate one used only by the ClickUp backlog monitor.
- Same general class as [[headless-orchestration-no-browser-mcp-transient-playwright-install]] (verification-without-assuming pattern) — this task's VERIFICATION GATE was only satisfiable by actually running the app and polling a real ClickUp list, not by reading the code and reasoning about what "should" happen.

## Actionable Takeaways

- For any ".NET app that should just run" task: build first (cheap), then actually `dotnet run` it and read the FULL startup log before touching code — the real blocker is very often several DI layers away from what the task description guesses.
- For any repo mixing Newtonsoft.Json and System.Text.Json: grep for `JsonConvert.DeserializeObject<object>` (or any untyped Newtonsoft deserialize) feeding a value that later gets serialized by ASP.NET Core's own pipeline. Prefer `System.Text.Json.JsonSerializer.Deserialize<object>` (produces a `JsonElement`, which System.Text.Json round-trips correctly) for anything destined for an HTTP response.
- When a repo's dependency directory (`node_modules`, `vendor`, etc.) is unexpectedly tracked in git despite a matching `.gitignore` rule already present, that's a real signal worth investigating — not just noise to route around.
