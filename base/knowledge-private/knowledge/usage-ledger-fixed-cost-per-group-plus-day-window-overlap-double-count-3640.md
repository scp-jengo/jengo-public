---
name: usage-ledger-fixed-cost-per-group-plus-day-window-overlap-double-count-3640
description: Two independently-confirmed double-counting bugs in a from-scratch billing-ledger recompute (jengo-cloud-plane task K/3640, PR #15) — a fixed per-resource cost assigned once per grouping dimension instead of once per resource, and a day-window overlap query summing unclipped durations across both days a midnight-straddling interval touches
metadata:
  type: project
---

Reviewing PR #15 (jengo-cloud-plane, task K/3640, usage-event/ledger backbone) surfaced two
real, live-reproduced correctness bugs in `CloudPlane.Api/Data/UsageLedger.cs`'s
`RecomputeLedgerForDayAsync` — both are a generalizable shape worth checking on any future
usage-metering/billing-ledger code (in this codebase's own upcoming L/M/N tasks, or elsewhere).

**Bug 1 — a FIXED cost gets assigned once per grouping key, not once per the resource it's
actually fixed to.** The dedicated-node branch does:
```csharp
foreach (var g in nodeGroup.GroupBy(e => new { e.TenantId, e.ResourceClass }))
{
    ...
    else if (isDedicated) { costCents = dailyCostCents; allocationModel = "dedicated-direct"; }
```
`dailyCostCents` is fixed PER NODE PER DAY (the whole machine is reserved). But the loop
groups by `(TenantId, ResourceClass)`, and nothing stops the SAME dedicated node from
producing events tagged with two different `ResourceClass` values on the same day (the field
is a free string set by whatever calls the ingest endpoint — nothing ties it to the node's own
`ResourceClass`/SKU field, a same-named but semantically distinct column). Each group gets the
FULL `dailyCostCents` independently, so N distinct ResourceClass tags on one dedicated
node/day inflates that node's recorded internal cost to N× its real daily cost. Confirmed live:
one dedicated node (200c/day), two events tagged `"dedicated"` and `"dedicated-gpu-burst"` →
total `InternalCostCents` came out 400, not 200. The sibling SHARED-node branch does NOT have
this bug — its `totalSecondsOnNode` denominator is summed across the whole node group before
the per-(tenant,resourceClass) split, so the shares still sum to exactly the node's daily cost
regardless of how many ResourceClass values appear. **General check: whenever a fixed/flat cost
or quota is assigned inside a `GroupBy` on more than one key, verify the fixed value is
allocated ONCE per the entity it's actually fixed to, not once per group — a fixed cost
naturally needs a shared denominator or an early dedup, the same way the shared-node branch
already has one.**

**Bug 2 — an overlap-window day query sums each event's FULL unclipped duration, so an
interval crossing the window boundary gets counted in both adjacent windows.**
```csharp
var events = await db.UsageEvents
    .Where(e => e.StartedUtc < dayEnd && e.EndedUtc >= dayStart)
    .Select(e => new { ..., e.BillableSeconds })
```
This is correct as a MEMBERSHIP query (does this event overlap this day at all) but the code
then sums the event's raw `BillableSeconds` — the full interval length, not the portion that
falls inside `[dayStart, dayEnd)` — into that day's ledger. `UsageAggregationService` recomputes
"today AND yesterday" every 5 minutes BY DESIGN specifically to handle a session closing near
midnight — meaning this bug fires in production for any interval that genuinely straddles a UTC
midnight, not as a rare edge case. Confirmed live: one 5-minute interval spanning 23:58–00:03,
recomputed for both the day it starts and the day it ends → total `BillableSeconds` across the
two resulting ledger rows came out 600, not 300. **General check: whenever a recompute/rollup
function selects rows via an OVERLAP condition against a bounded window (`start < windowEnd &&
end >= windowStart`), it must either (a) clip the summed measure to the window's own boundaries
before aggregating, or (b) assign the whole raw event to exactly one window (e.g. by
`StartedUtc`'s own day) and use a plain equality/containment filter instead of an overlap one.
An overlap filter is only safe on its own when the recompute never runs on more than one window
for the same raw data, which is not true here (today+yesterday, every cycle).**

Both were found by first reading the code for the specific shape (a fixed value inside a
multi-key GroupBy; a `<`/`>=` overlap filter feeding a plain `.Sum()`), then confirming with a
throwaway xUnit `[Fact]` added directly to the existing `PlaneFactory : IClassFixture` test
class, run once, observed failing with the exact wrong total, then reverted (`git checkout --`)
before posting the review — per the review protocol's own verification-gate discipline: a
static "this looks wrong" read is a hypothesis, a reproduced live test failure is evidence.

See also the review protocol's own IDEMPOTENCY-GATE-KEYED-TO-RECORD-NOT-ACTION-SUCCESS and
MULTI-SOURCE-GATE-REUSE-VS-SINGLE-SOURCE-WRITER checks (jengo-agi review prompt) for the same
family of "a mechanism correct in isolation breaks once a second dimension/writer is added"
review pattern applied to different surfaces (idempotency keys, config gates).
