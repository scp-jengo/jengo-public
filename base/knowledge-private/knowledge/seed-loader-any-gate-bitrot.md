---
title: Seed loaders with "all-or-nothing" gates cause silent content bitrot in long-lived DBs
level: 2
date: 2026-04-18
source: task 869cyq5xm (personalitytest HPI audit)
tags: [pattern-recognition, data-seeding, deployment, ef-core, audit]
---

# Seed-loader all-or-nothing gate = silent bitrot

## The pattern

A backend app seeds reference/test content with a pattern like:

```csharp
if (await db.Tests.AnyAsync()) return; // Already seeded
// ... load every Seed*.sql in Data/ folder
```

The gate is correct for a fresh install: don't double-seed. But the moment a
*single* row exists, the loader short-circuits — forever. Any `Seed*.sql` file
added later (e.g. to replace placeholder content, or to add a new test) never
runs on that database, even though it runs fine on fresh dev boxes.

Symptom seen in prod: HPI test had 42 `Vraag X (As Y)` placeholder rows and
7 `As 1..7` axes. The repo had `SeedHoganhpiTest.sql` with 206 real Dutch
questions and proper axis names, idempotent via a DELETE-then-INSERT block.
It had shipped months earlier but never executed on prod — `AnyAsync()` was
`true` the whole time.

## Why this class of bug is easy to miss

1. **Invisible in dev.** Fresh dev DB seeds correctly, all tests pass, content
   looks right. Bug only manifests on DBs that existed before the seed file
   was added.
2. **Test-coverage gap.** Unit tests that exercise `ScoringService` pass fine
   with placeholder axes named `As 1..7`; only user-facing audits catch it.
3. **CI doesn't see it.** CI usually runs against a fresh DB per test run.

## Audit heuristic (for any ClickUp task flagged "content is placeholder")

Before writing a migration or a data-fix PR:

1. Grep `Data/` or `Seeds/` for a `Seed<feature>.sql` or equivalent that
   covers the target slug/id.
2. If found: the fix is probably "deploy this seed manually on the target DB,"
   not "write new content."
3. If the seed file is idempotent (DELETE-then-INSERT wrapped in a `DO $$` or
   transaction), it's safe to run against prod without a loader change.
4. Do NOT change the `AnyAsync()` gate itself unless you're also refactoring
   every other seeded entity — flipping the gate can double-seed non-HPI tests.

## Fix options (in preference order)

1. **Manual psql run on prod** of the already-existing seed SQL — simplest,
   no code change, no deploy needed. Use when seed is idempotent.
2. **Per-entity gate** (`if (!await db.Tests.AnyAsync(t => t.Slug == slug))`) —
   refactor seed loader to check per seed file. Higher blast radius, needs
   unit tests for each seeder.
3. **Migration-based seeding** — move content seeds into EF Core migrations.
   Works for new content but doesn't retroactively fix existing prod rows.

## Two subcases of "placeholder content" audit tasks

Not every placeholder-content task is a seed-that-never-ran (option 1). Grep
the actual seed file before deciding. Two subcases observed 2026-04-18:

- **Subcase A — "real content exists, seed never ran" (HPI, 869cyq5xm).**
  `SeedHoganhpiTest.sql` already contains 206 real Dutch questions. Fix = run
  the seed manually on prod. No content authoring needed.
- **Subcase B — "seed itself IS placeholder" (MMPI-2 869cyq5y0, Belbin 869cyq5x0).**
  `SeedMmpi2Test.sql` / `SeedBelbinTest.sql` literally contain `INSERT ... 'Vraag N (As M)'`
  and `'As 1'..'As N'`. Fix has two parts, because the `AnyAsync()` gate will keep
  skipping a rewritten seed on prod:
  1. Rewrite `Seed<Test>.sql` with real content (helps fresh installs only).
  2. Add an **async upgrade method** to `backend/Data/SeedData.cs` — follow the
     established repo pattern of `UpdateBigFiveTestToDutchAsync` (lines 305–333):
     detect placeholder state by slug + axis Name pattern, apply updates via EF
     Core entity writes OR by executing a paired `UpdateXContent.sql`. Call it
     from `SeedAsync` **before** the `AnyAsync` short-circuit at line 13.
  The async-method approach is what this repo already does (vs. EF Core
  migrations), so new upgrades should mirror it rather than invent a new pattern.
  `UpdateXContent.sql` should be idempotent (matched by `TestId`+`OrderIndex`,
  guarded `WHERE \"Name\" LIKE 'As %'` / `\"Text\" LIKE 'Vraag %'`).

Decision test: `grep -c 'Vraag \d\+ (As \d\+)' backend/Data/Seed*.sql`. Nonzero
= subcase B (needs content authoring + update migration). Zero = subcase A
(seed is already good, just run it).

## Related

- `personalitytest` repo: `backend/Data/SeedData.cs:13` is the gate.
- Seed files follow `Seed<TestName>Test.sql` naming; 20 such files exist.
- Admin UI at `/admin/tests/:id` (`frontend/src/pages/admin/TestEditorPage.tsx`)
  is the manual fallback when running SQL isn't an option.
