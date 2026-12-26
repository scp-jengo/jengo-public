---
title: Lango control-plane self-audit collides with hardcoded test Sequence seeds in a shared xUnit fixture
source: task 3149 (Lango board 64), PR #20
type: pattern
date_integrated: 2026-09-16
tags: [lango, testing, ef-core, sqlite, audit-chain, xunit]
relevance_to_jengo: reusable testing pitfall for any Lango.Api.Tests file that directly seeds AuditRecordEntity rows in a class sharing LangoApiFactory across multiple [Fact]s
---

# Lango control-plane self-audit collides with hardcoded test Sequence seeds

## Core claim
`audit_records` has a unique index on `(TenantId, Sequence)`. Any test that seeds
`AuditRecordEntity` rows directly (bypassing `AuditStore.AppendAsync`) with a hardcoded starting
`Sequence = 1` for `LangoApiFactory.TenantId` ("default") can hit `SQLite Error 19: UNIQUE
constraint failed: audit_records.TenantId, audit_records.Sequence` — nondeterministically,
depending on which other `[Fact]` in the same test class ran first.

## Mechanism
`ControlPlaneCatalogue`'s whole design point is that Lango's own admin API is policy-governed
like any other target: every gated call — `EndpointHelpers.GateAsync` →
`ControlPlaneGuard.AuthoriseAsync` — audits the decision, allowed or refused, via
`IAuditSink.AppendAsync`. This is not opt-in per endpoint; it fires for a 403 (missing grant) and
a 400 (bad request past the gate) exactly as it does for a 200. `LangoApiFactory` is an
`IClassFixture<LangoApiFactory>`, so every `[Fact]` in one test class shares the same
`SqliteConnection`-backed database across the whole class's lifetime. If any sibling test in the
class calls a gated endpoint at all — even one asserting a 400/403 — it leaves behind a real,
persisted `AuditRecordEntity` row for `TenantId = "default"` with `Sequence = 1` (or wherever the
tenant's tail happened to be). A later test that seeds its own fixture data starting from
`Sequence = 1` collides with it. xUnit v2's default (sequential methods within one class, parallel
across classes) means this is deterministic given a fixed method-execution order, but that order
is not itself something to rely on — the actual fix is to never assume the tenant's sequence
starts at 0.

## Fix
Before seeding, compute the tenant's real current tail and continue from there:

```csharp
var nextSequence = new Dictionary<string, long>();

void AddAudit(string tenantId, ...)
{
    if (!nextSequence.TryGetValue(tenantId, out var sequence))
    {
        sequence = db.AuditRecords
            .Where(a => a.TenantId == tenantId)
            .Select(a => (long?)a.Sequence)
            .Max() ?? 0;
    }
    sequence++;
    nextSequence[tenantId] = sequence;
    db.AuditRecords.Add(new AuditRecordEntity { Sequence = sequence, TenantId = tenantId, ... });
}
```

This is robust regardless of which sibling tests ran first, and regardless of how many gate calls
they made. Real gate-written audit rows use `TimeProvider.GetUtcNow()` (the shared `FakeClock`,
which never advances unless a test calls `Clock.Advance`), so if a test's own seeded range uses an
exclusive upper bound (`Timestamp < to` where `to` is captured before any gated call), those
gate-written rows naturally fall outside the range and don't need to be filtered out separately —
only the `Sequence` uniqueness needs defending against.

## Implications for future Lango sessions
Any new `Lango.Api.Tests` file that seeds `AuditRecordEntity` (or any other entity with a
per-tenant unique sequence/ordinal the app itself also writes as a side effect of a gated call —
none currently exist besides `AuditRecords`, but the same caution applies if one is added) directly
via `WithDbAsync` should query the tenant's current max first rather than hardcoding a starting
value. This is a one-time-discovery, general pattern for this repo's test suite, not specific to
task 3149's own endpoint.

## Connections
- `src/Lango.Api/Persistence/AuditStore.cs` — the real append path this bypasses.
- `src/Lango.Api/Persistence/ControlPlaneCatalogue.cs` — states the self-governance design intent
  in its own doc comments.
- `tests/Lango.Api.Tests/LangoApiFactory.cs` — the shared fixture and `FakeClock`.
