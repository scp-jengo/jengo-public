---
title: jengo-agi task 4146 (SSH machine onboarding) — an epic's own successor already bypassed its predecessor chain, plus a reusable isolated-harness + vault-ref-with-username pattern
date: 2026-09-30
category: implementation
status: active
---

## Context

Implementing task 4146 ("Onboard machines via SSH with capability preflight checks"), part of the
agent-architecture epic (4142-4153). Its stated hard predecessor, #4143 (versioned agent manifest
schema), was still `planned` — not even refined, let alone implemented.

## The epic-chain-bypass finding

Per the PROSE-DECLARED PREDECESSOR guidance, an unmet predecessor whose own acceptance criteria
this task's Done-when structurally needs ("readiness evaluated against a manifest's machine
requirements") should normally route to `blocked`. Before doing that, `git log --all --grep`
across the epic's numbers (4142-4153) surfaced that **later-numbered epic tasks had already
shipped without waiting for the chain either**: #4149 ("desired-state deployment reconciler") and
#4150 ("agent lifecycle Management API") were both already merged/open, and #4149's own
`AgentDeployManifest.cs` contains a doc comment reading almost verbatim: "the service name ...
must already exist when the machine was onboarded (**#4146**) OR the reconciler will fail."

This means the epic's own downstream work already assumes THIS task's deliverable exists, and
never waited for #4143's formal schema either — #4149 built its own lightweight
`AgentDeployManifest` instead. The real, load-bearing dependency chain in practice was
`4142→4143→4146→4149` on paper, but `4149` had already shipped using an ad-hoc stand-in, making
`4146` (this task) the actual missing link for something already live, not a task waiting on an
unstarted predecessor.

**Resolution:** implemented the independent, valuable core (SSH connect, host-key pinning,
preflight detection, readiness evaluation) against a locally-defined `MachineRequirements` type
explicitly documented as "a forward-compatible stand-in for #4143's eventual schema" — same field
names, same shape, a mapping exercise later rather than a redesign. This is the general lesson:
**before blocking on an unmet predecessor, grep the REST of the epic's own numbered range for
already-shipped work that itself assumes the current task's deliverable** — an epic's stated
linear order is aspirational, not necessarily how implementation actually proceeded.

## Reusable pattern: vault-ref-with-username

`AgentDeployReconciler`'s existing `vault:<projectId>/<credentialId>` env-ref convention only
fetches a credential's `password` field (right for an env-var value). SSH needs BOTH username and
password. Added a sibling resolver (`NodeRegistryService.ResolveSshCredential`) that fetches the
SAME vault endpoint but also reads the `username` field from the response — same auth header, same
ref format, same fail-closed-on-any-error behavior, just one more field extracted. Reusable
whenever a future task needs a full credential pair (not just a single secret value) from the same
vault-ref convention.

## Reusable pattern: OS-agnostic single-command preflight without knowing the target OS first

Rather than asking the caller to declare "this is a Windows host" / "this is Linux" up front, the
onboarding flow runs a POSIX shell script first (`uname -s` etc., emits `OSKIND=...` on success,
nothing recognizable on a Windows target since `uname` doesn't exist there) and falls back to a
PowerShell script (wrapped in `powershell -NoProfile -NonInteractive -Command "..."`, which any
Windows OpenSSH server's default shell — cmd.exe OR PowerShell — can still invoke) only if the
first probe produced no `OSKIND` line. Both scripts emit plain `KEY=VALUE` lines (no JSON tooling
assumed to exist on a target that hasn't been onboarded yet), parsed by one shared, pure, static
`ParsePreflightOutput` — fully unit-testable with canned strings for either shape.

## Reusable pattern: isolated verification harness for a service needing a real `IHubContext<Hub>`

jengo-agi's `DashboardBroadcaster` needs a real `IHubContext<DashboardHub>` — one prior pattern in
this org (`headless-verify-aspnet-cookie-auth-pipeline-via-testserver-2975`) uses a full
`TestServer`/`WebHost.UseTestServer()` for pipeline-level tests. For a service that just needs the
hub context OBJECT (not an actual SignalR connection), a much lighter route works: a bare
`ServiceCollection` with `.AddSignalR()` + `.BuildServiceProvider()`, no host, no Kestrel, no
`app.Run()` — `provider.GetRequiredService<IHubContext<DashboardHub>>()` resolves a real,
functional hub context whose `Clients.All.SendAsync(...)` calls simply no-op (no clients
connected) rather than throwing. This is the correct, minimal choice whenever the target service's
own dependency is "give me an `IHubContext<T>`" rather than "drive an actual SignalR round trip."

## Confirmed operational fact for future sessions

This orchestration host has a Docker Desktop installation (`docker --version` succeeds, v29.5.2)
but its backing service (`com.docker.service`) is **stopped**, and WSL has zero distributions
installed — so a throwaway Linux container is NOT a zero-cost verification option here; starting
Docker Desktop's backend is itself a heavier, host-wide action worth weighing before doing it just
for one verification step. Recorded so a future session doesn't re-discover this from scratch, and
so "add a real Linux VPS credential to vault project" is visible as a concrete, cheap fix if live
Linux-host verification becomes a recurring need.

## Also worth recording: SSH.NET's pinned NuGet version matters

`SSH.NET` 2024.2.0 (the version that shows up first when guessing a version constraint) has two
known high-severity advisories (GHSA-mggc-4xg6-vcxf, GHSA-q939-rpr3-3284, both RCE-adjacent via
`ScpClient`'s default SCP path handling), fixed in 2026.0.0 — always check
`dotnet restore`'s own `NU1903` warnings before treating a package restore as "done," especially
for a security-relevant dependency like an SSH client.

## Connections

- Sibling to the jengo-components extraction cluster's own "stale refined scope" finding
  ([[jengo-components-extraction-stale-refined-scope-source-grew-3x-677]]) — same root shape (a
  refinement-time snapshot of a dependency graph goes stale by implementation time), different
  epic, different repo.
- [[jengo-agi-provider-credential-isolation-4285-refined-one-admin-account-global-pool-no-identity-concept]]
  — another jengo-agi task in the same broader "machine/agent identity" problem space; worth
  cross-checking together if a future task needs to reconcile Desktop-enrolled nodes,
  SSH-onboarded nodes, and per-agent-identity provider credentials into one coherent model.
