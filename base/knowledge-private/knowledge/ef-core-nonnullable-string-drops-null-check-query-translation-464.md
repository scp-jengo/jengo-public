---
title: EF Core silently drops a `== null` check on a non-nullable C# string property
source: JengoWork task 464 (taskmanager, "Replace sequential board/task IDs with short unguessable IDs")
type: discovery
date_integrated: 2026-08-18
tags: [ef-core, sqlite, nullability, query-translation, self-heal-migration, dotnet]
relevance_to_jengo: "Every project Jengo maintains that self-heals schema via raw ALTER TABLE (taskmanager, jengo-agi, whatsapp-bridge, coachingplatform...) writes a one-time backfill loop keyed on `column == null`. This bug makes that backfill silently match zero rows — the column gets added, but never populated — with no error, no crash, and misleading absence-of-logging as the only symptom."
---

# EF Core silently drops a `== null` check on a non-nullable C# string property

## Core Claims

1. When a C# entity property is declared as a non-nullable reference type (`public string
   PublicId { get; set; } = string.Empty;`, with `<Nullable>enable</Nullable>` active),
   EF Core's default model-building convention infers the *database column* as `NOT NULL` —
   purely from the CLR type, independent of what the actual database schema says.
2. That inferred "column is required" fact feeds EF Core's query translator. A LINQ predicate
   like `b.PublicId == null || b.PublicId == ""` gets simplified: the `== null` half is
   constant-folded away as impossible ("this column can never be null"), leaving only
   `WHERE PublicId = ''` in the generated SQL.
3. This is silently WRONG whenever the real database disagrees with the model — which is
   exactly the self-heal-migration scenario: a column added via raw `ALTER TABLE ... ADD
   COLUMN X TEXT NULL` on an already-populated table starts genuinely NULL on every existing
   row (SQLite has no "backfill a default into existing rows" behavior for a nullable ADD
   COLUMN). The C# model says "never null"; the live data says otherwise. EF trusts the model.
4. The failure mode has almost no signal: no exception, no warning, the app starts and serves
   traffic normally. The backfill loop's `.ToList()` just returns an empty list every time,
   forever, and every subsequent restart repeats the same no-op.

## Key Concepts

- **Nullable reference type (NRT) annotations are compile-time, but EF Core's model builder
  reads them at runtime via Roslyn-emitted `NullableAttribute`/`NullableContextAttribute`
  metadata** — this is NOT purely a compiler hint; EF's conventions genuinely consume it to
  decide column nullability by default (this is the documented, intentional EF Core 6+
  behavior of inferring `IsRequired` from NRT annotations).
- **`.IsRequired(false)`** on a `PropertyBuilder` is the escape hatch: it tells EF "the
  database column is nullable" independent of what the C# type says, without touching the
  domain type itself (no need to make the property `string?` everywhere it's read).
- **`IQueryable<T>.ToQueryString()`** (EF Core 5+) prints the exact SQL a LINQ query would
  send, without executing it — the fast, authoritative way to confirm a suspected translation
  bug instead of reasoning about it from behavior alone.

## Architecture / Mechanism

```
C# model:  public string PublicId { get; set; } = string.Empty;   // non-nullable
EF model (inferred): Boards.PublicId NOT NULL                      // convention, from NRT
Real DB (after raw ALTER TABLE ... ADD COLUMN PublicId TEXT NULL): actually nullable

LINQ:  db.Boards.Where(b => b.PublicId == null || b.PublicId == "")
SQL (WRONG, what EF actually emits):  WHERE PublicId = ''
                                        ^ `== null` silently dropped — model said "can't happen"
```

## Diagnostic sequence that found it (reusable)

1. Backfill loop reported `boardsToFix.Count == 0` even though raw `sqlite3`/`python -c
   "sqlite3..."` inspection of the same file showed real `NULL` values in that exact column.
2. Ruled out "stale build" by running the compiled DLL directly (`dotnet TaskManager.Api.dll`
   from `bin/Debug/...`, not `dotnet run`) — same result, so not a build-cache issue.
3. Added a one-line `Console.WriteLine(query.ToQueryString())` right before materializing the
   query — bypasses all ASP.NET Core logging-level ambiguity (which had already produced a
   red herring: EF's own `Executed DbCommand` info logs were inconsistently present/absent in
   the console output for unrelated reasons, wasting time on a wrong hypothesis).
4. The printed SQL read `WHERE "b"."PublicId" = ''` — no `IS NULL` anywhere. That's the whole
   bug, confirmed in one line, no more guessing.

## Implications for Jengo

- **Any self-heal backfill loop that filters on `someNonNullableStringProp == null`** in a
  project using EF Core with NRT enabled needs `.IsRequired(false)` on that property's model
  config, or the backfill silently no-ops forever. This pattern recurs every time a new
  "add an opaque/tracking/imported-from id column, backfill existing rows" feature is built —
  confirmed prior instances in this same codebase (`ClickUpListId`, `ClickUpTaskId`,
  `ClickUpCommentId`, `IsAgent`) all happen to be gated by "was the ALTER newly applied" as a
  boolean flag rather than a `== null` row-level query, which is why none of them hit this bug
  before — `PublicId` (task 464) is the first backfill in this codebase to filter row-by-row
  on nullability instead.
- **Don't trust "0 rows found" from a backfill query as proof the backfill already ran.**
  Verify against the raw database file directly before concluding a migration is idempotent
  and complete.
- **When ASP.NET Core / EF Core logging looks inconsistent (some queries logged, others
  silently absent, no clear level-based explanation), don't spend time reasoning about
  logger configuration — reach for `Console.WriteLine`/`.ToQueryString()` immediately.** It's
  a single line, needs zero configuration, and gives ground truth instead of a hypothesis.

## Connections to Existing Knowledge

- Related self-heal/backfill pattern conventions already documented for this codebase's own
  house style: `Program.cs`'s `TryExec` guarded-ALTER pattern (duplicate-column exception
  swallow) — this bug sits one level deeper than that, in the *row-level backfill query* that
  runs after a successful ALTER, not in the ALTER itself.
- See `knowledge/headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md`
  for the sibling insight that a self-heal ALTER should always be tested against a DB primed
  with the OLD schema, not only a fresh `EnsureCreated()` database — this task is a concrete
  confirmation of exactly that risk: `EnsureCreated()` on a fresh test DB builds the column as
  genuinely nullable-per-Fluent-config from the start (no legacy NULL rows ever exist to find),
  so the entire automated test suite (32/32 passing) never exercised this code path at all —
  only a manual legacy-schema migration test caught it.

## Actionable Takeaways

- When adding an opaque/tracking id column with a "backfill NULL rows" step, always: (a) mark
  the property `.IsRequired(false)` in `OnModelCreating` even though the C# type stays
  non-nullable, and (b) verify the backfill against a hand-built legacy-schema database (via
  an old-commit binary, or a hand-crafted `ALTER TABLE` on a copy), not just a fresh
  `EnsureCreated()` test database.
- When a query "finds nothing" and you're sure it shouldn't, reach for
  `IQueryable.ToQueryString()` before any other diagnostic technique — it's cheaper and more
  authoritative than log-level archaeology or DLL-staleness suspicion.
