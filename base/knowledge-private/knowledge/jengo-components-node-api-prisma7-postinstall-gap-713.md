---
title: jengo-components node-api starter — Prisma 7 postinstall gap + non-throwing config default
task: 713
date: 2026-09-05
---

## What happened

Task 713 (`<github-org>/jengo-components`, `starters/node-api/`) had a prior-session draft PR
(#26) that looked complete: full Express + Prisma auth backend, README claiming `npm install
&& npx tsc --noEmit exits 0`. On review, that exact command failed with 6 TypeScript errors
(`Module '"@prisma/client"' has no exported member 'PrismaClient'`) on a genuinely clean
`node_modules`.

## Root cause

Prisma 7's `@prisma/client` package ships with **no generated client types** until `prisma
generate` runs — the schema-derived `PrismaClient`/`Prisma` types don't exist in
`node_modules/@prisma/client` until that command executes. The starter's `package.json` had
`"prisma:generate": "prisma generate"` as a manual script but **no `postinstall` hook**, so a
plain `npm install` never ran it. The prior session's own "verified" claim in
`AGENT_PROGRESS.md` was likely true only because their shell still had a stale generated client
from an earlier manual `prisma generate` sitting in `node_modules` — a wiped `node_modules` is
what surfaced the gap.

## The naive fix breaks a different contract

Adding `"postinstall": "prisma generate"` alone is not sufficient. This repo's
`prisma.config.ts` (Prisma 7 moved the datasource URL out of `schema.prisma`) used the strict
`env('DATABASE_URL')` helper from `prisma/config`, which **throws immediately at config-load
time** if the env var isn't resolvable — regardless of which command is running. A freshly
scaffolded project has no `.env` yet (only `.env.example`), so the new `postinstall` hook now
failed `npm install` itself with `PrismaConfigEnvError: Cannot resolve environment variable:
DATABASE_URL`.

Fix: use `process.env.DATABASE_URL ?? 'file:./dev.db'` (the same default `.env.example`
documents) instead of the `env()` helper. `prisma generate` never opens a real connection — it
only needs *a* string to satisfy config validation — so a placeholder default is enough to let
`npm install`/`tsc --noEmit` succeed with zero setup, while `migrate`/`db push` still honor a
real `.env` value once one exists.

## Generalizable lesson

For any Node/TS starter template built on Prisma 7+:
1. **Always** wire `postinstall: prisma generate` — don't rely on a documented manual step, a
   fresh consumer (or CI) running bare `npm install` will silently ship a broken `tsc` build.
2. **Never** use `prisma/config`'s `env()` helper for a datasource URL in a template meant to
   work zero-setup — it eagerly throws on missing env vars at config-load time, which now runs
   during `npm install` (via the postinstall hook) before a `.env` file necessarily exists. Use
   a plain `process.env.X ?? <default>` fallback instead, mirroring whatever default
   `.env.example` documents.
3. When a task's own "How to test" line is a literal shell command, run it from a **truly
   fresh** state (`rm -rf node_modules package-lock.json` first) rather than trusting an
   existing `node_modules` — stale generated artifacts (Prisma clients, build caches) can make
   a broken setup step look like it already passed.

## Related

- Second, unrelated finding same session: [[jengo-components-starters-section-silent-duplicate-merge]]
