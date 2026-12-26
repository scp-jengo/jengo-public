---
title: EF Core ExecuteUpdate/ExecuteDelete do NOT trigger the self-heal ALTER-ordering bug
source: task 3379 (JengoWork board 37, jengomail), 2026-09-16
type: discovery
date_integrated: 2026-09-16
tags: [ef-core, sqlite, self-heal, review-protocol, jengomail]
relevance_to_jengo: refines an existing review checklist item (self-heal ALTER ordering) with a real exception, avoiding both false positives and wasted investigation time
---

# ExecuteUpdate/ExecuteDelete are safe against the self-heal column-ordering bug

## Core Claim

The review protocol carries several checks (taskmanager task 1434, coachingplatform task
1003/1427, a client-platform) warning that a hand-rolled self-heal block (`EnsureCreated()` +
sequential `CREATE TABLE IF NOT EXISTS`/`ALTER TABLE ... ADD COLUMN` calls, no EF migrations)
crashes on a pre-existing database when a normal EF LINQ query against an entity (`.ToList()`,
`.Where().Select()`, `.FirstOrDefaultAsync()`, anything that **materializes** rows) runs
*before* the self-heal block adds a column that entity's C# class has newly gained. EF Core
generates a `SELECT` listing every mapped column for that materializing query, so a genuinely
existing (not-yet-altered) database throws `no such column: ...` — invisible to every test,
since `dotnet test` always builds a schema-complete fresh DB via `EnsureCreated()`.

**`ExecuteUpdate`/`ExecuteDelete` (EF Core 7+) are a structural exception to this failure mode.**
They compile the LINQ `Where(...)`/`SetProperty(...)` expression tree directly into a targeted
`UPDATE`/`DELETE` SQL statement — e.g. `UPDATE "AgentRuns" SET "OwnerEmail" = @p0 WHERE
"OwnerEmail" IS NULL` — referencing **only the columns actually named in the expression tree**,
never the entity's full mapped-column list. A self-heal block can safely call
`db.SomeTable.Where(x => x.OldColumn == null).ExecuteUpdate(s =>
s.SetProperty(x => x.OldColumn, value))` *before* adding brand-new columns that same entity class
has gained in this same PR, with zero crash risk — because the generated SQL never mentions
those new columns at all.

## Evidence

Reviewing PR #34 (jengomail, scoped API keys), `Program.cs`'s startup self-heal block calls
`OwnershipSeeder.Seed(db, app.Configuration)` at a point *before* the `ALTER TABLE AgentRuns ADD
COLUMN SourceApiKeyId/SourceApiKeyName/AllowedAccountIdsJson/AllowedActionTypesJson` and `ALTER
TABLE Proposals ADD COLUMN SourceApiKeyName` statements this same PR adds — an ordering that
*looks* exactly like the taskmanager-1434 crash shape at first read. `OwnershipSeeder.Seed`
does call `db.AgentRuns.Where(r => r.OwnerEmail == null)` and `db.Proposals.Where(p =>
p.OwnerEmail == null)`, both entities newly gaining mapped columns later in the same startup
block — but both calls end in `.ExecuteUpdate(s => s.SetProperty(r => r.OwnerEmail,
defaultOwner))`, not `.ToList()`. Confirmed via EF Core's documented `ExecuteUpdate`/
`ExecuteDelete` translation semantics (server-side, non-materializing, column-list built only
from the expression tree) that this generates SQL touching only `OwnerEmail`, so the ordering
is safe. No live repro was needed to falsify it — the mechanism is deterministic from how EF
Core compiles these two APIs, unlike `.ToList()`'s full-entity `SELECT`.

## Actionable Takeaway for the TASKMANAGER/COACHINGPLATFORM self-heal-ordering review checks

When auditing self-heal ALTER-ordering, the finding only fires for a **materializing** EF LINQ
call (`.ToList()`, `.Single/FirstOrDefaultAsync()`, `.Select()` projecting entity properties,
anything enumerated) against an entity gaining new columns later in the same block. A
`.Where(...).ExecuteUpdate(...)`/`.ExecuteDelete()` call against that same entity, anywhere in
the ordering, is **not** a hit for this check — don't flag it, and don't spend review time
tracing whether it runs before or after the entity's own new-column ALTERs. Still worth
confirming the call really is `ExecuteUpdate`/`ExecuteDelete` and not, say, `.ToListAsync()`
followed by an in-memory loop that happens to look similar at a skim.

## Connections
- Supplements the ordering checks referenced from `taskmanager-selfheal-ordering-incident-1434.md`
  and `coachingplatform-selfheal-alter-table-ordering-vs-backfill-insert-1003.md` — same failure
  family, this is the one call shape that's exempt from it.
