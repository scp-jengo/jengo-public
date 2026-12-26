---
title: A committed SQLite dev-fixture DB with a NOT NULL column added without a DEFAULT crashes the whole app on startup, non-deterministically-looking across otherwise-identical runs
source: task 917 (coachingplatform/Coach OS), PR #22 review-fix verification, 2026-08-30
type: discovery
date_integrated: 2026-08-30
tags: [sqlite, schema-migration, ef-core, coachingplatform, headless-verification, data-drift]
relevance_to_jengo: reusable diagnostic for "local dotnet run crashes on startup with a NOT NULL constraint failed" across any repo using this codebase's idempotent try/catch ALTER TABLE ADD COLUMN convention (coachingplatform, and any sibling repo copying the same TenantInitService pattern)
---

# SQLite ALTER TABLE ADD COLUMN without DEFAULT on a committed dev-fixture DB crashes the whole app at startup

## Core Claims

1. coachingplatform's `TenantInitService.InitialiseerSchema` uses an idempotent
   `try { db.Database.ExecuteSqlRaw("ALTER TABLE \"X\" ADD COLUMN \"Y\" ... NOT NULL DEFAULT 0"); } catch { }`
   pattern per tenant DB at every startup, matching every other additive-migration line in the file.
   This is safe IF the column was always added with an explicit `DEFAULT`.
2. Two of this repo's three committed dev-fixture tenant DBs (`data/tenants/edino/coach.db`,
   `data/tenants/the owner/coach.db`) already had `Gesprekken.LaatsteTitelCheckAantal` as
   `INTEGER NOT NULL` with `dflt_value = NULL` (no default at all) — confirmed via
   `PRAGMA table_info(Gesprekken)`. The THIRD tenant db (`manon`) had the same column correctly
   as `NOT NULL DEFAULT '0'`. All three were initialized by the exact same current source code.
3. Because SQLite's `try/catch`-guarded `ALTER TABLE ADD COLUMN` only fires once per column name
   (a second attempt throws "duplicate column name", silently swallowed), a column that was ever
   added without a `DEFAULT` — by an EARLIER version of the same line, at whatever point in this
   repo's history that specific dev-fixture DB was last regenerated — stays permanently
   default-less. The current source code is completely correct; the drift lives entirely in
   already-committed binary fixture files.
4. The crash itself: `TenantInitService.InitialiseerSchema` runs a legacy-data backfill
   `INSERT INTO "Gesprekken" (explicit column list NOT including LaatsteTitelCheckAantal) SELECT ...`
   for every tenant, every startup. For `manon` (has a real default) this succeeds silently. For
   `edino`/`the owner` (no default), SQLite raises `SQLite Error 19: NOT NULL constraint failed:
   Gesprekken.LaatsteTitelCheckAantal` — and since this runs inside `Program.cs`'s `Main()` in a
   `foreach (tenant in adminDb.Tenants.ToList())` loop with no per-tenant try/catch, the exception
   is unhandled and takes down the ENTIRE application before Kestrel ever starts listening — every
   tenant, not just the one with the bad column, becomes unreachable.
5. This looked non-deterministic across two `dotnet run` attempts in the same session (one
   succeeded, reaching "Application started"; a later one with identical code and unrelated CLI
   flags crashed) purely by accident of which prior actions had or hadn't touched the on-disk WAL
   state — the underlying trigger (the bad column existing) was constant the whole time. Don't
   trust one successful run as proof the app is healthy; a schema-drift bug like this can appear
   to pass on a lucky ordering and fail on the very next identical-looking attempt.

## Architecture / Mechanism

```
TenantInitService.InitialiseerSchema(factory, slug):
  CREATE TABLE IF NOT EXISTS "Gesprekken" (... 8 columns, no LaatsteTitelCheckAantal ...)
  INSERT INTO "Gesprekken" (8-column list) SELECT ... FROM legacy Gebruikers/Berichten   <- line 445, CRASHES here for edino/the owner
  ...
  try { ALTER TABLE "Gesprekken" ADD COLUMN "LaatsteTitelCheckAantal" INTEGER NOT NULL DEFAULT 0 } catch {}  <- line 466, runs AFTER the crash point, too late to matter this run
```

The ALTER TABLE that would fix a fresh/empty table is textually AFTER the backfill INSERT that
needs it. For a genuinely fresh (never-before-run) tenant DB this ordering is harmless (the
INSERT's `WHERE NOT EXISTS` guard skips everything, so the column being absent doesn't matter yet
— it gets added correctly by the ALTER TABLE moments later, before this same run ever tries to
`SELECT`/read it). The bug only manifests on a tenant DB that: (a) already has legacy pre-migration
Gesprek-worthy data needing backfill, AND (b) already has the target column present-but-defaultless
from some earlier partial/buggy migration run. Both conditions were already true for the two
committed fixture files.

## Diagnosis Method

1. `dotnet run` crash trace names the exact table/column
   (`NOT NULL constraint failed: Table.Column`) and the exact source line
   (`TenantInitService.cs:line 445`) — read the stack trace fully, it's precise.
2. Don't assume the crash is in the source code just because the stack trace points there — check
   the DATA first: `sqlite3 <dbfile> "PRAGMA table_info(<table>);"` for each per-tenant DB the app
   initializes at startup. A `dflt_value` column of `NULL` on a `notnull=1` column that the
   CURRENT source code always adds with an explicit default is the tell.
3. Fix for VERIFICATION purposes only (never edit the schema-init source code for this — it's
   already correct): drop the defaultless column directly
   (`sqlite3 <dbfile> "ALTER TABLE X DROP COLUMN Y;"`, requires SQLite 3.35+, confirmed available
   as `C:\ProgramData\chocolatey\bin\sqlite3.exe` 3.53.2 on this host) so the app's own idempotent
   `ADD COLUMN ... DEFAULT` line re-adds it correctly on the next start. Safe only when the table
   has zero rows for that tenant (confirmed via `SELECT COUNT(*)` first) — otherwise a proper
   rebuild-and-copy migration is needed instead of a blind drop.
4. `sqlite3` opened these files reliably; Python's `sqlite3.connect()` on the same path
   intermittently raised `unable to open database file` / `FileNotFoundError` for no discernible
   reason across otherwise-identical commands in this Bash-tool session on this host — switching
   to the `sqlite3` CLI resolved it immediately. Worth trying the CLI first on this host if a
   Python sqlite3 connection to a path under `/c/projects/...` misbehaves.

## Implications for Jengo

- Before diagnosing a `dotnet run` startup crash as a source-code bug, check whether the failing
  statement is a data-dependent migration/backfill running against a REPO-COMMITTED SQLite fixture
  file — the source code can be entirely correct while a stale binary fixture silently carries
  forward a defect from an earlier, already-superseded version of the same migration line.
- Any repo using this "per-tenant SQLite file + `try{ALTER TABLE ADD COLUMN}catch{}` at every
  startup" convention (coachingplatform's `TenantInitService`, and any sibling repo — e.g.
  a client-platform-style per-entity SQLite stores — copying the same idempotent-migration
  pattern) is subject to this exact drift class whenever an `ADD COLUMN` line is edited to add a
  `DEFAULT` clause AFTER already having shipped without one. Consider: could a future review flag
  "does every `ADD COLUMN ... NOT NULL` in this file have an explicit `DEFAULT`, and if one didn't
  originally, do already-deployed/committed DB files need a one-time backfill migration rather
  than relying on the try/catch alone?" as a standing checklist item for this repo family.
- This was NOT introduced by task 917's own diff — confirmed via `git log` that these fixture DBs
  are effectively untracked-by-recent-history dev artifacts (only `manon`'s copy is even
  git-tracked; `edino`/`the owner`'s are local-only, never committed) — so it's a pre-existing local
  dev-environment hazard, not a regression to fix in this PR. Documented here rather than folded
  into the PR, per the "unrelated pre-existing bug found during verification" handling family.

## Connections to Existing Knowledge

- `coachingplatform-vite-base-path-plus-sapi-audio-verify-917` — same task's implementer-side
  verification recipe (local serving + SAPI audio); this doc is what was needed on top of that
  recipe to get a working local backend at all, on this specific host/session.
- Extends the existing dp-keys/dossier-decrypt family already noted in this repo's
  AGENT_PROGRESS.md (task 396, task 917's own review): `els`/`jan`'s seeded `DossierRegel` rows hit
  a DIFFERENT pre-existing local-dev-only bug (`CryptographicException: The payload was invalid`,
  a DataProtection key mismatch) that ALSO crashes/500s specific endpoints for those two seeded
  participants specifically — confirmed this session it also breaks the NEW SSE streaming
  endpoint (`/api/gesprekken/{id}/berichten/stream`), not just the previously-documented
  `GET /api/deelnemers/{id}`. Same workaround applies: use a participant with zero `DossierRegel`
  rows (this session inserted one directly via `sqlite3` rather than going through
  `/api/intake` + email-confirmation, which is the faster path when `Bevestigd=1` can be set
  directly and the account isn't meant to be kept).

## Actionable Takeaways

- When a coachingplatform local `dotnet run` crashes with a `NOT NULL constraint failed` naming a
  column that IS present in `TenantInitService.cs` with an explicit `DEFAULT`, suspect committed
  dev-fixture drift before touching source code — run `PRAGMA table_info` on every per-tenant DB
  the app initializes.
- Prefer the `sqlite3` CLI over Python's `sqlite3` module for ad-hoc inspection of this repo's
  tenant DB files on this host — it was measurably more reliable in this session.
- For local verification needing a participant with no dossier-decrypt risk, inserting a row
  directly via `sqlite3` (same `WachtwoordHash` as a known seeded user, `Bevestigd=1`, zero
  `DossierRegel` rows) is faster than the `/api/intake` + email-confirmation-token round trip, and
  is safe to do directly on the tracked `manon` fixture as long as it's reverted with
  `git checkout` before committing (this session's `testvoice917` row and edino/the owner's dropped
  column were never staged or committed — verified via `git status --short -- data/` before and
  after).
