# EF Core ExecuteSqlRaw runs string.Format over the SQL: literal braces must be doubled, and plain ADO stores the doubled form literally (TaskManager, task 6196)

## What happens

`db.Database.ExecuteSqlRaw(sql)` in EF Core (checked on Microsoft.EntityFrameworkCore.Sqlite 10.0.10, SQLite 3.49.1) runs `string.Format` over the SQL even when no parameters are passed. Verified 2026-10-22 in a scratch console app:

| How the SQL is sent | SQL text | Result |
|---|---|---|
| `ExecuteSqlRaw` | `... DEFAULT '{{}}'` | stored default is `'{}'`, existing rows get `{}` (correct) |
| `ExecuteSqlRaw` | `... DEFAULT '{}'` | `System.FormatException: ... Expected an ASCII digit` |
| plain ADO `DbCommand` | `... DEFAULT '{}'` | stored default `'{}'` (correct) |
| plain ADO `DbCommand` | `... DEFAULT '{{}}'` | stored default `'{{}}'` literally = invalid JSON |

So the trap points both ways: the right text depends on which API sends it. A `FormatException` is not a `SqliteException`, so a `TryExec` helper that only catches `SqliteException` (as in `TaskManager.Api/Program.cs`) does not swallow it and the app dies at boot. PR #590 changed three `'{{}}'` defaults to `'{}'` as a "cleanup", 40 API tests failed at boot, and develop was reverted (d206a8ae).

## Fresh database vs legacy database

With `EnsureCreated` the model creates the table and columns; if the model has no `HasDefaultValue` the column has no DB default and EF writes the entity-initializer value (`"{}"`). The later self-heal `ALTER TABLE ... ADD COLUMN` then fails with "duplicate column", which is swallowed. The DB default only matters for a legacy database that lacks the column: there it is what existing rows receive.

## Rules

1. In an `ExecuteSqlRaw` string every literal `{` or `}` is doubled. A message of the form "Expected an ASCII digit" with an offset pointing at a `{` in your SQL means an undoubled brace.
2. Never move the same SQL text between `ExecuteSqlRaw` and a plain ADO command without changing the braces. The self-heal helper `SprintSchema` uses plain ADO; `TryExec` uses `ExecuteSqlRaw`.
3. Do not widen the catch to swallow `FormatException`: it would silently skip adding the column. Fail the boot, but make the message name the SQL.
4. Guard with a test that checks what the database actually stores (`pragma_table_info.dflt_value`, a pre-existing row, `JsonDocument.Parse`), using a standalone in-memory `AppDbContext` as `PhaseBackfillTests` does. Drop the column with `ALTER TABLE ... DROP COLUMN` (SQLite 3.35+) to build the legacy shape.

## Task 6196 outcome

Refined, not implemented: the original ticket premise ("`{{}}` is a bug") was wrong. Spec: `SchemaSelfHeal` helper (`TryExec` + `EnsureJsonDefaults`, SQL unchanged), clearer boot error, legacy-DB test. Out of scope: plain-ADO swap (would leave two brace conventions in one file), the two CREATE TABLE blocks (`TransitionTriggers.ActionConfigJson`, `CommercialEstimates.PricingRuleJson`).

Related: [ef-core-ensurecreated-hastables-skip-race-sqlite-alter-before-create](ef-core-ensurecreated-hastables-skip-race-sqlite-alter-before-create.md), [self-heal-alter-column-before-legacy-table-rebuild-drops-it-869eed821](self-heal-alter-column-before-legacy-table-rebuild-drops-it-869eed821.md).
