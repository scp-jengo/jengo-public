---
title: coachingplatform self-heal ALTER TABLE running AFTER a backfill INSERT that references the new column crashes the whole API on any fresh tenant
source: JengoWork board 8, PR #26 (<github-org>/coachingplatform), tasks 1003/1004/1005
type: gotcha
date_integrated: 2026-08-30
tags: [coachingplatform, sqlite, ef-core, self-heal-migration, review-protocol, verification]
relevance_to_jengo: sharpens the general "test self-heal ALTER TABLE against an OLD-schema db, not just fresh" guidance with a live-confirmed, more severe variant — the crash happens on a genuinely FRESH db, not just an old one
---

# Backfill INSERT referencing a not-yet-added column, placed before its own ALTER TABLE self-heal statement, crashes the whole process on any brand-new tenant

## Core Claims

1. `TenantInitService.InitialiseerSchema` runs a long, linear sequence of `CREATE TABLE IF NOT
   EXISTS` / idempotent `try { ALTER TABLE ... ADD COLUMN ... } catch { }` / one-off backfill
   `INSERT`/`UPDATE` statements, unconditionally, on every boot, for every known tenant, inside
   `Program.cs`'s top-level `Main()` — with no per-tenant try/catch around the whole call. An
   unhandled exception anywhere in this sequence, for ANY single tenant, takes down the entire
   API process before it starts serving any request, for every tenant.
2. PR #26 added `"LaatsteTitelCheckAantal"` to the column list of a pre-existing legacy-gesprekken
   backfill `INSERT INTO "Gesprekken" (...)` statement (to fix a *different*, real bug: a NOT NULL
   constraint failure on a second boot). It did NOT move the `ALTER TABLE "Gesprekken" ADD COLUMN
   "LaatsteTitelCheckAantal"` self-heal statement, which sits ~25 lines LATER in the same method
   (pre-existing there since task 919, unrelated to this PR) — it was already positioned after the
   backfill block, which used to be harmless because nothing earlier referenced the column.
3. Net effect: on a tenant whose `Gesprekken` table is created fresh this same boot (the base
   `CREATE TABLE IF NOT EXISTS "Gesprekken"` statement does not include this column — it's only
   ever added via the later idempotent ALTER), the backfill INSERT now fails immediately with
   `SQLite Error 1: 'table Gesprekken has no column named LaatsteTitelCheckAantal'` — an unhandled
   `SqliteException` inside `Program.cs`'s startup tenant-seed loop, crashing the whole process.
4. This is **worse**, not equivalent, to the bug the PR was fixing: the old bug only manifested on
   a tenant's SECOND boot (a specific, narrower window); the new bug manifests on EVERY tenant's
   FIRST boot ever — i.e. on a genuinely fresh checkout/deploy, or on ANY new tenant signup after
   this PR deploys (since tenant provisioning runs through the exact same `InitialiseerSchema`
   call). A production deploy of this PR would crash on its very first boot for any tenant beyond
   ones whose SQLite file already happens to carry the column from a prior run.

## Why review sessions can miss this

- `dotnet build` is clean — this is a pure runtime/data-ordering bug, invisible to compilation.
- The repo has no committed test project exercising `TenantInitService` directly.
- A review session working from an EXISTING (already-committed) tenant `.db` file (`manon` in this
  repo, checked into git) never hits the bug — that tenant's schema already has the column from a
  previous boot, weeks before this PR. The bug only fires for tenants whose SQLite file is created
  FRESH during the run under test — exactly the state of a brand-new `git worktree` checkout
  (`data/tenants/<other-seeded-tenant>/` exists as a directory with `instellingen.json` but no
  `coach.db` yet, since only one tenant's DB is committed).
- The PR's own manual test claim ("Verse installatie boot nu ook een tweede keer schoon") describes
  testing exactly the SECOND-boot scenario the fix was aimed at — plausible that the environment
  used for that test already had a first-boot-created `Gesprekken` table (with the column) sitting
  around from before this specific fix was written, so the FIRST-boot path was never actually
  re-exercised from true zero after the fix landed.

## How this was caught

Standard PR-review live verification (per `zero-tolerance.md`'s VERIFICATION GATE and this
project's `coachingplatform-local-verification-basename-and-api-prefix-407` recipe): rebuilt the
frontend with `MSYS_NO_PATHCONV=1 YYS_BASE="/" npm run build`, launched the real backend via
`dotnet run` on a scratch port from a freshly-created `git worktree` of the PR branch (not the
ambient base checkout, which can carry stale runtime state from earlier sessions). The process
crashed with a full stack trace during startup, naming the exact tenant (`the owner`) and exact
missing-column error — no synthetic reproduction needed, this fired on the very first `dotnet run`.

## Implications for Jengo

- The existing guidance ("test a self-heal ALTER TABLE against a db primed with the OLD schema,
  not just a fresh one" — see `headless-verify-json-contract-via-seeded-throwaway-db-instead-of-
  browser.md`) is necessary but not sufficient. **Also test the reverse: does anything EARLIER in
  the same startup sequence reference a column that a LATER statement is what actually adds it?**
  Grep the whole self-heal method for the new column name and confirm every reference to it sits
  AFTER the `ALTER TABLE ... ADD COLUMN` line that creates it, not just that the ALTER statement
  itself is idempotent.
- When a PR's own stated fix is "added column X to an existing backfill/seed INSERT", always check
  where the corresponding `ALTER TABLE ADD COLUMN X` sits relative to that INSERT in the SAME
  file — a fix that makes an INSERT reference a column can turn a previously-harmless-but-late
  ALTER TABLE into a hard blocker.
- A truly fresh `git worktree` checkout (not the long-lived ambient base repo, and not reusing an
  existing worktree with leftover runtime data) is the correct environment to catch this class of
  bug — an ambient checkout with days/weeks of accumulated tenant `.db` files can mask it
  indefinitely.
- Because `InitialiseerSchema` runs unhandled inside `Program.cs`'s `Main()` for every tenant in a
  single loop with no per-tenant isolation, this bug class is disproportionately severe for this
  specific codebase: ANY tenant's schema-init failure — not just a new one being provisioned —
  takes the whole multi-tenant platform down at boot, not just that one tenant's requests.

## Connections
- [[ef-core-ensurecreated-hastables-skip-race-sqlite-alter-before-create]] — task 1427, same file
  (`TenantInitService.cs`), different specific bug shape (ALTER before its own CREATE TABLE,
  silently omitting a column rather than crashing startup). Explains precisely why a clean
  single-call test against a fresh SQLite file can't reproduce most bugs in this family:
  EnsureCreated() successfully creates the full model schema on a truly uncontested fresh db —
  the ordering hazard only resurfaces when EnsureCreated() gets skipped (a pre-existing table
  from a race, or a genuinely old-schema db).
- [[coachingplatform-local-verification-basename-and-api-prefix-407]] — the local dev-server
  verification recipe used to reach this bug.
- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — PR #26 bundles JengoWork
  tasks 1003/1004/1005; all three were sent back to `todo` together on this one finding, since
  none can be verified while the backend can't boot.
- General self-heal-migration verification guidance referenced in
  `jengo-system-private/CLAUDE.md`'s headless-verification bullet list
  (`headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md`).


## Update 2026-10-10 (task 5220, Coach OS board 8): the same trap with a NEW column - and why the ALTER-path test did not catch it

Adding `Gesprek.CoachOvername` (bool, NOT NULL) hit the *other* half of this family. On a tenant database created fresh by `EnsureCreated()`, EF
emits `"CoachOvername" INTEGER NOT NULL` with **no SQL default** (the DEFAULT 0 only comes from the self-heal `ALTER TABLE ... ADD COLUMN`, which is a no-op
when the column already exists). The pre-existing legacy backfill `INSERT INTO "Gesprekken" (...)` does not list the new column, so the *second* boot of
any such tenant that has a deelnemer with loose `Berichten` died with `SQLite Error 19: 'NOT NULL constraint failed: Gesprekken.CoachOvername'` - unhandled,
whole process down. The code comment two lines above the ALTER even said "die INSERT noemt deze kolom al" (for `LaatsteTitelCheckAantal`); reading it did not
make me add mine to the INSERT.

- **Found by:** the live scratch run (restart of a backend on a data dir that already had seeded Berichten), not by `dotnet test` - the first unit test I wrote
  (drop the column, re-init, assert default 0) takes the ALTER path, which *adds* DEFAULT 0 and so passes. Only a test that starts from an EF-created table
  with legacy rows (`Gebruikers` + `Berichten` with `GesprekId` NULL inserted after the first `InitialiseerSchema`, then a second call) reproduces it.
  That test now exists (`InitialiseerSchema_OpVerseDbMetLegacyBerichten_BackfillMaaktGesprekMetCoachOvernameUit`); with the INSERT fix reverted it fails with the exact
  error above, with the fix it passes.
- **Rule for the next column on `Gesprekken` (or any table that has a raw `INSERT` in `TenantInitService`):** `grep -n 'INSERT INTO "<Table>"'` in
  `TenantInitService.cs` and add every new NOT NULL column to the column list *and* the SELECT; keep the ALTER before that INSERT (see above); write the
  fresh-db-plus-legacy-rows test, not only the dropped-column test.
- A test row that is an *anonymous* gesprek older than 30 days is deleted by `ChatPurgeService.PurgeVoorDb` during the same `InitialiseerSchema` call, so give
  such a row a current `LaatsteActiviteit` or the assertion fails for the wrong reason.
- Related: [[sqlite-alter-table-add-column-missing-default-drift-crashes-startup-917]] (the same family from the other side), [[coachingplatform-generate-chat-suggestions-saves-chat-vragen-doc-plus-stub-llm-e2e-recipe-3909]] (scratch-run recipe, extended 2026-10-10).
