---
title: EF Core ExecuteSqlRaw runs string.Format over the SQL: literal braces must be doubled, plain ADO stores the doubled form literally
type: pattern
tags: [ef-core, sqlite, dotnet, sql]
---

# ExecuteSqlRaw and literal braces

`db.Database.ExecuteSqlRaw(sql)` runs `string.Format` over the SQL even when no parameters are passed (verified on EF Core 10 with SQLite in a scratch console app):

| How sent | SQL text | Result |
|---|---|---|
| `ExecuteSqlRaw` | `DEFAULT '{{}}'` | stored default `'{}'` (correct) |
| `ExecuteSqlRaw` | `DEFAULT '{}'` | `FormatException: ... Expected an ASCII digit` |
| plain ADO `DbCommand` | `DEFAULT '{}'` | stored `'{}'` (correct) |
| plain ADO `DbCommand` | `DEFAULT '{{}}'` | stored `'{{}}'` literally, invalid JSON |

So the right text depends on the API. A `FormatException` is not a `SqliteException`, so a helper that only catches the latter does not swallow it and the app dies at boot. A "cleanup" PR changing three `'{{}}'` defaults to `'{}'` made 40 API tests fail at boot and was reverted.

With `EnsureCreated` and no `HasDefaultValue` in the model, a fresh database gets no DB default, and a later self-heal `ALTER TABLE ... ADD COLUMN` fails with "duplicate column", which is swallowed. The DB default only matters for a legacy database missing the column.

## Rules

1. In an `ExecuteSqlRaw` string, double every literal `{` and `}`. "Expected an ASCII digit" with an offset at a `{` means an undoubled brace.
2. Never move the same SQL text between `ExecuteSqlRaw` and a plain ADO command without changing the braces.
3. Do not widen the catch to swallow `FormatException`; it would silently skip adding the column. Fail the boot, with a message that names the SQL.
4. Test what the database actually stores (`pragma_table_info.dflt_value`, a pre-existing row, `JsonDocument.Parse`), using a standalone in-memory context. Build the legacy shape with `ALTER TABLE ... DROP COLUMN`.
