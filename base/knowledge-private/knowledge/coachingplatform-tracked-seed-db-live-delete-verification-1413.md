---
title: coachingplatform tracks its tenant SQLite seed DBs in git — live-verify destructive endpoints against them, then git-checkout revert before committing
source: JengoWork task 1413 (Coaching Platform board 8, <github-org>/coachingplatform PR #42)
type: pattern
date_integrated: 2026-09-03
tags: [coachingplatform, sqlite, verification, gitignore, tenantinitservice, foreign-keys]
relevance_to_jengo: reusable verification recipe for any future destructive/data-mutating endpoint work in this repo, plus a real bug found while building it
---

# coachingplatform: verifying destructive endpoints against a git-tracked seed DB

## Core Claims

1. `data/tenants/<slug>/coach.db` (+ `-shm`/`-wal`) is **tracked in git** for this repo, not
   gitignored — the repo's `.gitignore` only excludes `data/*.db` at the root `data/` level
   (`data/*.db-shm`, `data/*.db-wal`), which does NOT match the nested `data/tenants/<slug>/*.db`
   path. This is easy to miss: a naive glance at `.gitignore` implies these files are safe to
   mutate freely during local verification. They are not — `git status` will show real diffs.
2. `TenantInitService.InitialiseerSchema` runs unconditionally on every server startup for every
   tenant registered in the (also git-tracked but separately, `data/admin.db`) `Tenants` table —
   including legacy/committed tenants like `manon`. It calls `Seed.Vul(...)` for the default
   tenant on every restart, which is not obviously idempotent for row counts — restarting the dev
   server 2-3 times during a single verification session measurably drifted `DossierRegels`/
   `Berichten` row counts upward versus the git HEAD snapshot, unrelated to any test mutation.
3. **Real bug found this way:** `TenantInitService.cs` runs
   `ALTER TABLE "Afspraken" ADD COLUMN "GoogleEventId" TEXT NULL` (try/catch-wrapped) BEFORE the
   later `CREATE TABLE IF NOT EXISTS "Afspraken"` statement that first-creates the table on any
   tenant db where `Afspraken` didn't already exist. On a first-touch db the ALTER silently
   no-ops (table doesn't exist yet), then CREATE TABLE runs without `GoogleEventId` in its
   literal column list — the column is permanently missing until the NEXT restart (when the
   table now exists and the ALTER finally succeeds). Confirmed live: a fresh `git worktree add`
   checkout's `manon` db 500'd with `no such column: a.GoogleEventId` on `Afspraken` queries on
   first run, self-healed after one restart. Filed as JengoWork task 1427.
4. Only `DossierRegels` and `Berichten` (the two tables handled purely by EF's `EnsureCreated()`,
   since they're mapped from the beginning of the app and configured with
   `OnDelete(DeleteBehavior.Cascade)` in `CoachDbContext.OnModelCreating`) carry a REAL SQL-level
   `FOREIGN KEY ... ON DELETE CASCADE` constraint in the actual committed schema — confirmed by
   dumping `sqlite_master` from `git show HEAD:data/tenants/manon/coach.db`. Every OTHER table
   added later (`Gesprekken`, `ToetsAfnames`, `GroepLeden`, `CursusInschrijvingen`, `Afspraken`,
   `WachtwoordResets`, `EmailBevestigingen`, `PlanStapDetails`, `AiGebruiken`,
   `BerichtEmbeddings`, ...) was bolted on via raw `ExecuteSqlRaw("CREATE TABLE IF NOT EXISTS
   ...")` in `TenantInitService`, none of which declare any FK constraint at all. A deelnemer
   hard-delete must therefore explicitly clean every one of those tables itself — it cannot rely
   on SQLite cascade for anything except Dossier/Berichten, and even those are cheap/safe to
   delete explicitly too (redundant, not harmful, and independent of whether `PRAGMA
   foreign_keys` happens to be on for the connection).
5. **This repo's known local-dev DataProtection gotcha (`coachingplatform-local-verification-
   basename-and-api-prefix-407.md`, point 4) is fourth-time-confirmed here**: `GET
   /api/deelnemers` (the participant overview list) 500s with `CryptographicException: The
   payload was invalid` on a fresh worktree, because the legacy seed participants' (`els`, `jan`)
   `DossierRegel.WaardeVersleuteld` values were encrypted under a DataProtection key ring this
   worktree's `data/dp-keys/` doesn't reproduce identically enough to decrypt (despite the same
   key GUID file being present — plausibly a Windows-account/DPAPI-scoping mismatch, not a
   missing-file problem). This is unrelated to any feature under test; it blocks ANY UI
   click-through of the participant list until worked around.

## Reusable Verification Recipe

For any task adding a data-mutating (especially destructive) endpoint to this repo:

1. Launch the real backend (`dotnet run --urls http://localhost:<port>`), log in via
   `POST /api/auth/login` with the seeded demo coach account (see the repo's seed code).
2. Create a THROWAWAY participant via `POST /api/deelnemers/uitnodigen` (never mutate `els`/
   `jan` directly if avoidable — see point 5 above for why touching their dossier rows is
   actually necessary for a UI check, but keep it minimal and revert it).
3. Seed rows directly into every OTHER dependent table via `python -c "import sqlite3; ..."`
   against `data/tenants/<slug>/coach.db` (WachtwoordResets, EmailBevestigingen,
   PlanStapDetails, ToetsAfnames, GroepLeden, CursusInschrijvingen, Afspraken, AiGebruiken,
   Gesprekken/Berichten/BerichtEmbeddings) — this reaches tables the app's own UI has no fast
   path to populate, giving full coverage without a slow multi-endpoint setup dance.
4. Call the endpoint, then re-open a fresh `sqlite3` connection (separate process from the live
   server — SQLite handles concurrent readers fine) and assert row counts per table.
5. For a genuine browser check: rebuild the frontend once with `MSYS_NO_PATHCONV=1 YYS_BASE="/"
   npm run build` (see `coachingplatform-local-verification-basename-and-api-prefix-407.md` for
   why the default `/coaching/` base 404s locally), navigate straight to `http://localhost:<port>
   /login`, drive it with Playwright. Rebuild ONE more time with plain `npm run build` (no env
   var) before committing — never ship the `YYS_BASE=/` bundle.
6. **Before `git add`, run `git status --short data/` and `git diff --stat -- data/tenants/
   <slug>/coach.db`.** If ANYTHING under `data/` shows as modified/deleted (it will, from both
   your own test mutations and the Seed-on-every-restart drift in point 2), run
   `git checkout -- data/tenants/<slug>/coach.db data/tenants/<slug>/coach.db-shm
   data/tenants/<slug>/coach.db-wal` to fully discard it, and `rm` any brand-new untracked
   `data/tenants/<other-slug>/*` files a multi-tenant startup created. Re-run `git status
   --short` until `data/` shows completely clean. None of this local runtime/test drift belongs
   in the PR.

## Connections to Existing Knowledge

Extends [[coachingplatform-local-verification-basename-and-api-prefix-407]] (adds the
tracked-seed-db git-revert step, plus a 4th confirmation of the DataProtection gotcha it already
documents in its point 4). See also
[[headless-verify-budget-limit-enforcement-via-direct-sqlite-usage-row-plus-coach-scoped-endpoint]]
(same repo, same "write test rows directly via sqlite3" technique, applied there to a read-side
verification rather than a destructive-endpoint one — note its own warning to check `-wal`/`-shm`
sidecars, not just the main `.db` file, which this note generalizes into a full revert recipe).
