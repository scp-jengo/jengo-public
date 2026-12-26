---
title: Self-heal ALTER TABLE ADD COLUMN silently destroyed by a later-running legacy table-rebuild migration
source: task 869eed821 (passwordmanager, PR #34, review round 2)
type: discovery
date_integrated: 2026-08-09
tags: [migration-parity, sqlite, self-heal, code-review, data-loss, review-checklist]
relevance_to_jengo: adds a new failure mode to the migration-parity review checklist Jengo already runs on every review-status task touching a self-heal/EnsureCreated startup block
---

# Self-heal ALTER TABLE ADD COLUMN silently destroyed by a later-running legacy table-rebuild migration

## Core Claims

1. When a codebase uses `EnsureCreated()` + idempotent raw-SQL self-heal patches at startup
   (instead of tracked EF migrations), the ORDER those patches run in matters, not just
   whether each one is individually idempotent.
2. SQLite can't alter column nullability/type in place, so a common pattern for "make column
   X nullable" is: create a shadow table with the new schema, `INSERT INTO shadow SELECT
   ... FROM original`, `DROP TABLE original`, `RENAME shadow TO original`. This shadow-table
   rebuild silently reverts to whatever columns its own hardcoded `CREATE TABLE`/`INSERT INTO`
   list contains — it does NOT dynamically carry forward every column the live table currently
   has.
3. If a NEWER self-heal patch does `ALTER TABLE X ADD COLUMN NewCol ...` and an OLDER,
   still-present self-heal rebuild for the SAME table runs AFTER it in the startup sequence,
   the rebuild's shadow table (written before `NewCol` existed) drops `NewCol` and all its data
   the moment it fires — with zero error, zero log line, zero test failure, because
   `ExecuteSqlRaw` on a `DROP TABLE`/`RENAME` sequence has no way to know a column was
   "supposed" to survive.
4. This is a genuinely PRECONDITIONAL bug: it only fires on a database that is still in the
   OLD schema state the legacy rebuild targets (e.g. a column still `NOT NULL` that the
   rebuild exists to make nullable). A brand-new `EnsureCreated()` database never has this
   problem (it's created directly from the current EF model, so the rebuild's trigger
   condition is never true). It also self-corrects on the NEXT app restart (the dropped
   column's ALTER TABLE re-adds it, defaulted) — but every request served on the corrupted
   schema in between the destructive rebuild and the next restart throws a real "no such
   column" 500, and any prior explicit values in that column (not just row *existence*) are
   permanently lost, silently reset to the ALTER's default.

## Key Concepts

- **Self-heal migration**: idempotent raw SQL run at every app boot (`CREATE TABLE IF NOT
  EXISTS`, guarded `ALTER TABLE ADD COLUMN`) instead of a tracked EF Core / Rails / Django
  migration history. Common in small apps that use `EnsureCreated()`.
- **Shadow-table rebuild**: the SQLite-specific pattern for schema changes `ALTER TABLE`
  can't express directly (drop NOT NULL, change a column type, drop a column). Its own
  `CREATE TABLE`/`INSERT INTO` statement is a point-in-time snapshot of "every column this
  table needs," authored once and then aging exactly like any other piece of code that
  doesn't reference the live schema dynamically.
- **Migration-parity gap** (see `review-selfheal-migration-parity-verify-against-entity-mapped-columns.md`
  for the sibling a client-platform pattern): any self-heal system where a NEW patch and an
  OLDER structural change to the SAME table can go out of sync, because nothing forces them
  to be reviewed together.

## Architecture / Mechanism

Startup sequence observed in `passwordmanager` (`backend/PasswordManager.API/Program.cs`):

```
EnsureCreated()                                    // no-op on existing DB
ALTER TABLE ApiKeys ADD COLUMN CanRead ...          // older self-heal patch
ALTER TABLE Credentials ADD COLUMN Level ...        // NEW patch (this PR)          [A]
ALTER TABLE ProjectUsers ADD COLUMN MaxAccessLevel   // NEW patch (this PR)
ALTER TABLE ApiKeyProjectAccesses ADD COLUMN ...     // NEW patch (this PR)
if (Credentials.ProjectId is still NOT NULL):        // OLDER self-heal rebuild, pre-existing
    CREATE TABLE Credentials_new ( ...no Level column... )
    INSERT INTO Credentials_new (...explicit column list, no Level...) SELECT ... FROM Credentials
    DROP TABLE Credentials
    RENAME Credentials_new TO Credentials             [B]
```

`[A]` runs before `[B]`. On any DB still on the pre-nullable-`ProjectId` schema, `[B]`'s
trigger condition (`ProjectId` still `NOT NULL`) is true, so it fires and clobbers `[A]`'s
new column. This is invisible in code review unless you actually trace execution ORDER
across the whole self-heal block for a shared table, not just each patch in isolation.

## Verification method used (no live prod DB touched)

Built a scratch SQLite DB by hand matching the exact pre-migration schema (the column list a
real old production DB would have), then replayed the literal SQL strings from `Program.cs`
in the same order the app executes them (via the `sqlite3` CLI, not a live app boot — cheap
and fast). Seeded one row with a distinguishing value in the new column before running the
rebuild step, then queried for it afterward: `no such column: Level`. This is a stronger,
faster way to test "does this self-heal sequence survive a specific old-schema starting
point" than actually booting the app against a copied prod DB — no live app instance, no
Playwright, no auth, just SQL replay in execution order.

## Implications for Jengo

- **Add to the running review checklist** (the giant per-repo review protocol Jengo's
  orchestrator injects on every review-status task): whenever a diff adds a new
  `ALTER TABLE ADD COLUMN` self-heal patch to a table, grep the SAME file for any OTHER
  block that recreates/rebuilds that same table (shadow-table pattern, `DROP TABLE` +
  `RENAME`), and check the STARTUP ORDER between the two, not just that the new patch is
  individually idempotent. If the rebuild's own trigger condition can still be true on some
  reachable database state, the new column needs to either (a) be added to the rebuild's
  own `CREATE TABLE`/`INSERT INTO` list, or (b) run its `ALTER TABLE` strictly AFTER the
  rebuild block in source order.
- This is a DIFFERENT failure mode than the sibling a client-platform check
  (`review-selfheal-migration-parity-verify-against-entity-mapped-columns.md`), which is
  about a migration existing in EF but NEVER being mirrored into the self-heal block at all.
  Here, the self-heal patch for the new column is present and individually correct — the gap
  is a second, older self-heal block for the SAME table that hasn't been updated to match.
  Both are the same underlying category (self-heal drift across a table with more than one
  patch site) and should be checked together whenever any self-heal system is touched.
- Generalizes beyond SQLite: any ORM/hand-rolled migration system with (1) additive
  self-heal that runs unconditionally at every boot, and (2) at least one destructive/
  rebuild-style migration for the SAME entity that predates the additive patch, has this
  exposure. Postgres `ALTER TABLE ... ADD COLUMN` is safe in place (no rebuild needed for
  nullability changes there), so this is specifically acute for SQLite-backed self-heal
  systems — worth flagging explicitly whenever a reviewed repo uses SQLite + EnsureCreated.

## Connections to Existing Knowledge

- `knowledge/review-selfheal-migration-parity-verify-against-entity-mapped-columns.md` —
  sibling failure mode (missing mirror) vs. this one (stale mirror clobbered by an older
  rebuild). Both fall under "self-heal drift," should be checked in the same pass.
- `knowledge/headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md` —
  already notes "test any schema self-heal against a DB primed with the OLD schema, not just
  a fresh one." This finding is the concrete, high-severity instance that motivated writing
  that note up as its own explicit pattern rather than a one-line aside.
- `whatsappbridge-github-auth-fully-expired.md` / `passwordmanager` repo auth note — needed
  `unset GH_TOKEN GITHUB_TOKEN && gh auth switch -u <owner-account> && gh auth setup-git` again
  this session to reach the private `owner/passwordmanager` repo; still the correct
  fix, re-confirmed.

## Actionable Takeaways

- When reviewing ANY PR that adds a self-heal `ALTER TABLE ADD COLUMN` patch: grep the same
  startup file for every OTHER block touching that table (rebuilds, backfills, drops), and
  check source-order execution, not just each block's own correctness.
- Prefer verifying self-heal migration sequences by literally replaying the SQL strings
  against a scratch SQLite file via the `sqlite3` CLI in source order — faster and more
  certain than booting the real app, and works even with zero access to a real prod DB
  snapshot.
- Where safe defaults conflict (new additive patch vs. an old destructive rebuild for the
  same table), the correct fix is almost always a source-order swap (run the additive patch
  after the rebuild), not touching the rebuild's own tested SQL — smaller, safer diff.
