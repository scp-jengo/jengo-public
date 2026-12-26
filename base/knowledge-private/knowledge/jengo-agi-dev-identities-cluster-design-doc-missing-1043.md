---
title: jengo-agi dev-identities cluster cites a DESIGN.md that doesn't exist in the repo
source: task 1043 refinement (board 1, Jengo AGI)
type: pattern
date_integrated: 2026-08-30
tags: [jengo-agi, clickup-refinement, dev-identities, missing-doc]
relevance_to_jengo: prevents repeated dead-end searches when refining the rest of this cluster
---

## What happened

Task 1043 ("[dev-identities] Developer registry with ownership areas and skills") and its
sibling 1041 (board 11, Jengo Desktop) both cite the same design doc:
`jengo-knowledge-private/proposals/2026-08-jengo-agi-developer-identities/DESIGN.md`. That
path does not exist — `jengo-knowledge-private/proposals/` only contains
`2026-07-client-outcome-pricing`, and the repo is up to date with `origin/main` (confirmed via
`git fetch` + log comparison, not just a stale local checkout). A second referenced doc,
`jengo-knowledge-private/plans/2026-08-23-jengo-desktop-self-configuring-node-plan.md` (cited in
a code comment in `jengo-agi/Services/NodeRegistryService.cs`), is also missing — the entire
`jengo-knowledge-private/plans/` directory doesn't exist locally.

## Cluster affected

Board 1 (Jengo AGI) has four sibling backlog tasks tagged `[dev-identities]`, all still
`backlog` as of this refinement, all likely to cite the same missing DESIGN.md:
- 1043 — Developer registry with ownership areas and skills (this task, now `refined`)
- 1044 — Responsibility-based task assignment (never quota-based)
- 1045 — Dispatch assigned tasks to the owner node + ingest PR results (now `refined`; see
  [[jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045]] — the heartbeat/
  command transport this task dispatches through is already live code, not new infrastructure)
- 1046 — Offline/fallback policy: queue, reassign, or Jengo API-billed identity
- 1041 (board 11, Jengo Desktop) — Report Claude Code provider metadata

## Why this isn't a needs-input blocker

Each task's description already carries the operative design constraint inline, in the
parenthetical after the DESIGN.md citation: **"hub-v1: server = build/deploy/orchestrate hub
only; inference on dev nodes; routing responsibility-based, never quota-based."** That's enough
to write a concrete, buildable spec without the file — this is a missing-citation gap, not an
ambiguous-choice-needing-the owner gap. Don't route to `needs input` for this alone; note the
missing file in Technical notes and proceed from the inline constraint.

## Reuse

When refining 1044/1045/1046 (or re-visiting 1041), don't re-search for the DESIGN.md — it's
confirmed absent. Use the inline parenthetical as the design source, and cross-reference this
note plus the sibling refined tasks for the data shapes already established (Developer entity
in 1043's spec — name, GitHub username, linked node ID(s), list of {project, ownership
area/skill} — is the entity 1044/1045/1046 will build task-routing on top of).

## Update 2026-09-01 — task 1043 shipped (PR #133, `feat/1043-developer-registry`)

The Developer entity is now real code, not just spec. What 1044/1045/1046 can build on:

- **`Services/DeveloperRegistryService.cs`** (`JengoAGI.Services.Developer`) — file-backed
  CRUD (`developers.json`, same pattern as `nodes.json`). Fields: `Id` (guid), `Slug`
  (kebab-case, generated once at creation from `Name`, collision-disambiguated `-2`/`-3`,
  **immutable — `Update` never touches it**, this is the identity slug task 1116/1119 wants for
  event-stream tagging), `Name`, `GitHubUsername`, `OwnershipAreas`
  (`List<DeveloperOwnershipArea>` — `{Project, Area}`), `LinkedNodeIds` (`List<string>`,
  references into `NodeRegistryService`'s `JengoNode.Id`), `CreatedAt`/`UpdatedAt`.
- **`/api/developers`** (GET list, POST create) and **`/api/developers/{id}`** (GET/PUT/DELETE)
  in `Program.cs`, same default-protected OIDC/dashboard auth as `/api/nodes` — not machine-to-
  machine like `/api/node-agent`.
- **Deliberate design choice for 1044/1045/1046 to follow, not just be aware of:**
  `DeveloperRegistryService` has **zero dependency on `NodeRegistryService`**. Cross-referencing
  (`linkedNodeIds` validation on write, resolving `found`/`online`/`overallHealth` on read) is
  done in `Program.cs`'s endpoint handlers, which inject both services — never inside either
  service. This was a conscious tradeoff: `NodeRegistryService` depends on `DashboardBroadcaster`
  → `IHubContext<DashboardHub>`, which is awkward/heavy to construct in a unit test (see
  `AgentCoordinator.cs`'s own comment on `BuildDispatchPrompt` being extracted static specifically
  to dodge this same friction). Keeping `DeveloperRegistryService` free of that dependency chain
  meant its 9 xunit tests (`tools/JengoAGI.Tests/DeveloperRegistryServiceTests.cs`) could
  construct it directly with `NullLogger` + a temp-file store path — no SignalR mocking needed.
  **If 1044/1045/1046 add a task-routing service that needs both Developer and Node data, prefer
  the same pattern: keep it dependency-free of both, and let `Program.cs` (or a thin new endpoint
  layer) do the joining** — don't make `DeveloperRegistryService` or `NodeRegistryService` depend
  on each other or on the new service.
- **Test-seam pattern reusable for any future `*RegistryService`:** an `internal` constructor
  overload taking an explicit store path, unlocked for the test project via
  `<InternalsVisibleTo Include="JengoAGI.Tests" />` in `JengoAGI.csproj` (already had one entry
  for `KnownProjectContextHarness`; this task added the second). Lets tests avoid touching the
  real `developers.json`/`nodes.json` without needing a DI container or mocks at all.
- Dashboard: new "Developers" tab in `wwwroot/index.html`, inline-editable cards mirroring the
  Projects tab's `@blur="save...(row)"` convention, linked-node checkboxes reading from the
  already-loaded `nodes` ref (no separate fetch).
- Verified live end-to-end on a spare port (`Server__Port` env var — see
  [[jengo-agi-local-verify-server-port-not-aspnetcore-urls]] — ASPNETCORE_URLS is ignored) via
  the existing direct-loopback OIDC bypass: full CRUD round trip, a real enrolled test node
  linked to a developer with its enrollment status correctly resolved, and data surviving a
  process kill + restart.
