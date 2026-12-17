---
title: Seed loaders with an if-any-row-exists-skip gate cause silent content bitrot
type: lesson
tags: [engineering, review, process]
---

# Seed loaders with an if-any-row-exists-skip gate cause silent content bitrot

A backend seeded reference content with `if (await db.Tests.AnyAsync()) return;` before loading every seed script. That is right for a fresh install, but once a single row exists the loader short-circuits forever. Seed files added later (to replace placeholder content or add new items) never run on existing databases while working fine on fresh dev setups. In production, a test still had 42 placeholder questions while the repo had held 206 real ones for months.

It is invisible in dev, unit tests pass against placeholders, and CI uses a fresh database each run.

Audit heuristic for "content is placeholder" reports: first look for a seed script that already covers the item. If found and it is idempotent (delete then insert in a transaction), the fix is likely to run it on the target database, not to write new content. Do not change the gate itself unless you also review every other seed it would newly allow to run.
