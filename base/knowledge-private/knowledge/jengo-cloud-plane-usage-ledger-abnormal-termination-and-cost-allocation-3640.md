---
name: jengo-cloud-plane-usage-ledger-abnormal-termination-and-cost-allocation-3640
description: How task K (3640, jengo-cloud-plane usage-event/ledger) handles abnormal termination and shared-node cost allocation; a shared-fixture test-isolation gotcha other UsageLedgerTests.cs contributors will hit
metadata:
  type: project
---

Task K (JengoWork 3640, board 31, commercial control plane epic 3629) shipped the
usage-event/ledger backbone in `jengo-cloud-plane` (PR #15): `POST /api/usage/ingest`
(service-credential, idempotent on the existing `UsageEvent` unique index on
`(ExecutionSessionId, IntervalKey)`) + a background `UsageAggregationService` that
reconciles stale sessions and recomputes `UsageLedgerEntry` from raw events. Logic lives
in `CloudPlane.Api/Data/UsageLedger.cs` as `AppDbContext` extension methods, following the
repo's existing `TenantScope.cs`/`EntitlementService.cs`/`PoolAllocator.cs` convention.

**Two design decisions worth knowing before building L/M/N (capacity tuning, margin,
follow-on ledger work) on top of this:**

1. **Abnormal termination = close at last-heartbeat, never at detection time.** A killed
   or vanished session (execution plane process dies, node goes unreachable) simply stops
   producing new heartbeat intervals. `ReconcileLostSessionsAsync` scans for sessions with
   `EndedUtc == null` and `LastHeartbeatUtc` older than a timeout, and sets
   `EndedUtc = LastHeartbeatUtc` (NOT `nowUtc`) — otherwise the ledger would silently
   charge for however long detection took to run (minutes to hours), not for what was
   actually observed. This is the concrete mechanism behind the task's own "verdwenen
   sessie != oneindige usage" requirement.

2. **Shared-pool node cost is allocated by active-time SHARE, never `node-rate × each
   concurrent session`.** The architecture doc (`ARCHITECTURE.md` §7) explicitly warns
   against the naive multiplication, because it double/triple-counts a machine's fixed
   monthly cost whenever more than one tenant is active on it at once — the naive approach
   was my own first instinct while designing this and only got corrected by re-reading that
   line closely. The actual rule: for a shared node, `dailyCostCents = monthlyCost / 30`;
   each tenant's `InternalCostCents` for that node/day = `dailyCostCents * (tenantSeconds /
   totalSecondsOnNodeThatDay)` — the shares always sum to exactly the node's daily cost, no
   more. A **dedicated** node (`Node.TenantId != null`) instead carries its FULL daily cost
   to its one tenant regardless of measured seconds, since the whole machine is reserved,
   not metered per-second. `UsageLedgerEntry.AllocationModel` records which rule applied
   (`shared-active-time` vs `dedicated-direct`) so future re-pricing strategies (task M) can
   compare against the raw data instead of re-deriving it.

**Test-isolation gotcha for anyone adding to `UsageLedgerTests.cs` (or any test class using
the repo's `PlaneFactory : WebApplicationFactory<Program>` `IClassFixture` pattern):** the
in-memory SQLite DB is shared across every test METHOD in the same class (confirmed
existing convention in `ProvisioningTests.cs`'s `PauseNodes`/`RestoreNodes` helpers). A
broad, unscoped assertion on a reconciliation/aggregation method's own return value (e.g.
"how many sessions did this call mark lost") will intermittently fail because sibling
tests' leftover open sessions get swept into the same call. Fix: always re-fetch and assert
on the SPECIFIC entity your test created (by its own GUID-suffixed `ExecutionSessionId`),
never on the method's aggregate return count. Caught this exactly once while writing
`VanishedSession_reconciledAtLastHeartbeat_neverExtendedToNow` (expected `lostCount == 1`,
got `6` — other tests' fixed-date sessions were swept up by the same cutoff window).

See also [[jengo-cloud-plane-domain-schema-pre-seeded-for-usage-ledger-task-b]] (not yet
written — worth creating if a future session needs to explain why `UsageEvent`/
`UsageLedgerEntry`/the idempotency index already existed before K started: task B/3631's
own `Domain.cs` comments explicitly reference "taak K/3640" by name, meaning B's author
designed the schema anticipating this exact task).
