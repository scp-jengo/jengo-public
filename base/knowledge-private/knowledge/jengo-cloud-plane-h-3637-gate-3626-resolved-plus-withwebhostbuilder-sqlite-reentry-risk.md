---
name: jengo-cloud-plane-h-3637-gate-3626-resolved-plus-withwebhostbuilder-sqlite-reentry-risk
description: Task H's own "gate 3626" technical note is a future-migration note, not a hard predecessor block — resolved by reading ARCHITECTURE.md's decision #8; also documents why WithWebHostBuilder to swap IExecutionPortal per-test is risky in this repo's test harness
metadata:
  type: project
---

# Task H (3637, jengo-cloud-plane): "gate 3626" resolved as non-blocking; portal-swap testing pitfall

## The gate wasn't a hard predecessor

Task 3637 ("H: Own Machine-onboarding") is the ONLY lettered task in the epic-3629
dependency-map comment that carries an extra annotation beyond the shared B+D
dependency: "G/H na B+D (H **ook gate 3626**)". Its own Technical notes field also
uniquely adds "gate: uitrol nieuwe core-architectuur pas na 3626" (rollout of the new
core-architecture only after 3626) — a line that does NOT appear on sibling tasks G/I/B/D,
which otherwise carry byte-identical boilerplate architecture text. This looked exactly
like the standing TODO-dispatch prompt's PROSE-DECLARED PREDECESSOR pattern: a real,
deliberate, task-specific hard gate naming an unmet upstream (3626 was `todo`, with a
6-step runbook still pending, nowhere near done).

It is NOT a block on starting this task's own implementation. `ARCHITECTURE.md`
(`jengo-knowledge-private/proposals/2026-09-jcw-commercial-control-plane/ARCHITECTURE.md`,
decision #8) says: "Rollout-gates intact: workspaceCore-vlag blijft uit tot 3626 groen;
... nieuwe klanten targeten de nieuwe architectuur zodra 3626 het toelaat." — i.e. 3626
only gates turning ON the NEW core+starter architecture flag for new customers; it says
nothing about the EXISTING (pre-3626) provisioning flow, which stays fully usable in the
meantime. Task 3637's own Solution text confirms it's scoped to the existing flow: "Onboarding-pad dat via de **bestaande** provision-dedicated-flow een node levert" (via the
EXISTING provision-dedicated-flow). So the gate note is a forward-looking migration
marker ("once 3626 lands, THIS path should eventually retarget the new architecture"),
not a "don't start yet" instruction — building against the existing dedicated-node flow
(`portal/provisioner.js`'s `provision-dedicated`/`deprovision-dedicated` routes, already
fully implemented, used unchanged here) is exactly in scope right now.

**Generalized takeaway:** when a lettered epic task carries a technical note singling it
out with an extra "gate: X" beyond the standard dependency graph, don't treat the word
"gate" as automatically meaning UPSTREAM-DEPENDENCY-SHORT-CIRCUIT-style hard block. Cross-
check (a) the epic's own architecture doc for what that gate ACTUALLY controls, and (b)
the task's own Solution/Done-when text for whether it's scoped to pre-gate or post-gate
infrastructure. If the task explicitly targets the "bestaande"/existing flow, the gate is
almost certainly a note about a LATER migration step, not a start-blocker. This is a new,
narrower instance of the general "read docs/ before concluding a fork is real" principle
in [[jengo-cloud-workspace-dedicated-windows-tenant-existing-mode1-infra-3494]] — applied
here to a dependency-graph annotation rather than a backlog decision-fork.

**Not yet resolved by this task, correctly out of its scope:** paid subscriptions
(including `own-machine`) still have zero activation path anywhere (`pending-activation`
is a dead end without a human/billing action) — task P (3645, billing-provider-boundary)
explicitly notes this too in its own PR body. This affects every non-free plan equally;
it's a cross-cutting gap for a future task, not something H should have built.

## WithWebHostBuilder to swap IExecutionPortal per-test: avoid it here

`jengo-cloud-plane`'s `PlaneFactory` (test fixture, `TenantIsolationTests.cs`) holds a
single `SqliteConnection _conn = new("DataSource=:memory:")` and calls `_conn.Open()`
unconditionally inside its `ConfigureWebHost` override. `WebApplicationFactory<T>.
WithWebHostBuilder(...)` — the standard ASP.NET Core pattern for swapping a DI
registration per test scenario — re-invokes the SAME factory's `ConfigureWebHost`
override when building its derived host. Calling `_conn.Open()` a second time on an
already-open connection is a real reentry risk this repo has never exercised (no existing
test file uses `WithWebHostBuilder` at all — confirmed via a repo-wide grep before writing
new tests that would have been the first).

Two new HTTP endpoints in this task (`/dedicated/stop`, `/dedicated/health`) needed to
call `IExecutionPortal` directly from a minimal-API handler (a first for this codebase —
every prior `IExecutionPortal` consumer was a `BackgroundService`, never an HTTP handler),
which made testing the "portal call fails" branch look like it needed exactly this
per-test swap. Avoided the risk entirely by extracting the branch logic into a
Data-layer static class (`DedicatedLifecycle`, extension methods on `AppDbContext`, same
shape as the existing `EntitlementService`/`TenantScope`) that both the endpoint AND a
plain unit test call directly with any `IExecutionPortal` instance (real or
`FakeExecutionPortal`) — no host, no DI container, no `WithWebHostBuilder` needed. The
minimal-API handlers became thin wrappers. This is also just a better shape generally
(matches this repo's own established "one place interprets the rule" convention) and
should be the default answer whenever a future task needs to unit-test what an HTTP
handler does with a swappable service in this specific repo, rather than reaching for
`WithWebHostBuilder`.

Separately (unrelated to `WithWebHostBuilder`, but the same session hit it): this repo's
test classes share ONE class-level DB across all `[Fact]` methods (already known —
`ProvisioningTests.cs` has an explicit pause/restore pattern for exactly this). A
background-worker query that joins `Workspaces` to find "tenants awaiting a node" will
pick up ANY test's leftover pending workspace, not just the current test's own — a test
that seeds a pending dedicated workspace and deliberately never runs the worker (to test
a "no node yet" code path) leaves a permanent contaminant for every later test in the
class. Fix: for a test that only needs "a tenant exists, has no node" (not "a tenant has
a pending workspace"), seed the Tenant + Subscription WITHOUT a Workspace at all — the
worker's join can never see it, no contamination possible, no pause/restore needed.

## Review-session addendum (PR #14 reviewed and merged 2026-09-19)

Two things worth recording from the independent review pass, beyond re-confirming the
build/33-tests/entitlement-gate claims above:

**Cross-repo field-shape verification is cheap and worth doing for every jengo-cloud-plane
PR that claims to call "the existing execution-plane route".** `ExecutionPortal.
ProvisionDedicatedAsync` deserializes the provisioner's response into a C# record
(`driver`/`workspaceId`/`hostname`/`url`/`status`) purely by field name via
`JsonDocument`/`TryGetProperty` — a silent, no-error mismatch (nulls, not exceptions) is
exactly the shape the "NEW-RECORD-PRODUCER-JSON-SHAPE-MISMATCHES-ESTABLISHED-CONSUMER-
CONTRACT" failure class covers, and `jengo-cloud-plane`'s own test suite can never catch it
because `FakeExecutionPortal` hand-builds the exact same shape the C# side expects — it
never round-trips through the real `provisioner.js`. Checked out `/c/projects/jengo-cloud-
workspace` (already-cloned base checkout of the execution-plane repo) and grepped
`portal/provisioner.js` for the `provision-dedicated`/`deprovision-dedicated` handlers
directly: `tn.placement = {mode, driver, workspaceId, ip, url, hostname, status,
provisionedBy, provisionedAt}` on 202, matches the consumer's field names exactly,
including that `hostname`/`url` are genuinely `null` for the mock driver (no `ip` set,
`op_create` only stamps `ws.url` when `ws.ip` is present) — confirming the C# side's own
`result.Hostname ?? result.WorkspaceId ?? ""` fallback for `Node.ExecutionRef` is not
dead defensive code, it's load-bearing for the mock path. **Generalize:** for any future
jengo-cloud-plane PR touching `ExecutionPortal`, don't trust the claimed field mapping from
the PR body or its fake-portal tests alone — grep the real handler in
`jengo-cloud-workspace/portal/provisioner.js` (or wherever the execution-plane route lives)
for the literal response shape before approving.

**Lifecycle-stop pattern that nulls the pointer field in the same write as the terminal
status — found here, likely recurs in sibling tasks.** `DedicatedLifecycle.
StopDedicatedAsync` sets `node.Status = "deleted"` AND `t.NodeId = null` in the same
`SaveChangesAsync`. `/api/overview`'s `dedicated` field is only populated `if (t.NodeId !=
null)`, so the API can never actually report `dedicated.status == "deleted"` to a client —
`app.js`'s own `DEDICATED_STATUS.deleted` badge mapping and the `stopped` branch of
`dedicatedPanel()` are unreachable dead code. Not a functional bug here (the fallback
message shown once `dedicated` is absent — "will auto-provision on next workspace create"
— happens to be accurate for the post-stop state too, since that's genuinely the only way
back), but flagged as a non-blocking follow-up rather than silently accepted, since the
NEXT task to build an analogous stop/deprovision control (pool-node lifecycle under G, or
any future "clear the pointer, mark the target terminal" pattern) could hit the same shape
with a LESS forgiving fallback message. Grep for `\.NodeId = null` paired with a `Status =
"<terminal>"` write on the SAME entity before assuming a terminal-status UI branch is
reachable.

## Connections

- [[jengo-cloud-plane-epic-3629-letter-to-task-id-map-plus-3643-blocked-on-m]] — the
  letter→task-ID map and K/L/M chain status this session's dependency check relied on.
- [[jengo-cloud-workspace-dedicated-windows-tenant-existing-mode1-infra-3494]] — same
  "read the architecture doc before trusting a task's own framing" principle.
- [[jengo-cloud-workspace-dedicated-tenant-runbook-doc-missing-3423-3756]] — same repo
  family; confirms `provisioner.js`/`admin.html` (not a runbook doc) are the ground truth
  for dedicated-node behavior, which this session relied on directly.
