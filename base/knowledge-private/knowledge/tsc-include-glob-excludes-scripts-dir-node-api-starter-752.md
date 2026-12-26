---
title: tsconfig "include" glob can silently exclude a real scripts/ directory from a passing "tsc --noEmit" claim
source: JengoWork task 752 (jengo-agi board), review session, 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [typescript, tsc, tsconfig, verification, review, node-api-starter, jengo-components]
relevance_to_jengo: <github-org>/jengo-components' starters/node-api tsconfig ships with this gap by
  default, so every repo scaffolded from it (jengo-llm-router is the first) inherits it silently
---

# tsconfig "include" glob silently excludes scripts/ — a different root cause than the known references-only trap

## Core Claim
A repo's own `tsconfig.json` can have `"include": ["src/**/*.ts"]` with no `"references"` array at
all (so [[tsc-noemit-root-project-references-silent-noop-869egbcc1]]'s specific trap — a
references-only root config silently no-opping under `--build` mode — does NOT apply) and still
silently exclude a real, substantive TypeScript file from every `tsc --noEmit` run, simply because
that file lives outside the `include` glob. `npx tsc --listFiles 2>&1 | grep <file>` returning
nothing is the tell; a bare `npx tsc --noEmit` reports 0 errors either way, since TypeScript only
ever checks the files it was told to include.

## Key Concepts
- **jengo-components' `starters/node-api` template** ships `tsconfig.json` with
  `"include": ["src/**/*.ts"]` but ALSO ships a `scripts/` directory alongside `src/` (containing
  at minimum a seed/register script) — the include glob was written before, or without considering,
  that a real script would live there with real logic worth type-checking.
- Every repo scaffolded from this starter (confirmed: `jengo-llm-router`, task 752) inherits the
  identical gap verbatim, since scaffolding just copies the starter's files.
- This is a DIFFERENT mechanism than the references-only trap: there `tsc --noEmit` checks an
  effectively-empty root project; here it checks a REAL project, just one whose `include` glob
  happens to miss a real subdirectory. Both produce the identical symptom (a "clean tsc" claim that
  covers less than claimed), so both are worth checking with the same instinct: confirm what a
  green `tsc` result actually covered before trusting it, via `--listFiles`.

## Key Relations
- `npx tsc --noEmit` exits 0 whether or not `scripts/**` compiles — TypeScript's project mode only
  ever type-checks files matched by `include`/`files`, silently ignoring everything else on disk.
- A temporary `tsconfig.json` extending the real one with `"include": ["src/**/*.ts",
  "scripts/**/*.ts"]`, run once via `tsc --noEmit -p <temp-file>`, safely type-checks the excluded
  directory without touching the committed config — cheap and non-destructive.

## Architecture / Mechanism
On task 752 (jengo-llm-router PR #1): the PR added `scripts/register-project.ts` (46 lines — CLI
arg parsing, Prisma calls, API key generation, real logic worth checking) to the exact directory
the inherited starter tsconfig already excluded. `npx tsc --listFiles` confirmed zero matches for
that path. A one-off extended tsconfig confirmed the file itself compiles cleanly (no latent bug
this time) — but the PR's own "tsc clean" claim and this task's own How-to-test line
(`npm install && npx tsc --noEmit` exits 0) never actually exercised it either way. The gap is
pre-existing in the starter template, not introduced by this PR — but this PR is the first to add
non-trivial logic to the directory the gap affects.

## Implications for Jengo
- Whenever a diff adds a new `.ts` file OUTSIDE the project's own `src/` (a `scripts/` directory, a
  top-level tool, a migration script), check the project's `tsconfig.json` `include` array for that
  path BEFORE trusting a "tsc clean" claim covers it — don't assume `include: ["src/**/*.ts"]` is
  universal just because it's common.
- File a follow-up on `jengo-components/starters/node-api` itself to fix `tsconfig.json`'s
  `include` to also cover `scripts/**/*.ts` — this same gap will recur in every future repo
  scaffolded from this starter until the template itself is fixed.

## Connections to Existing Knowledge
- [[tsc-noemit-root-project-references-silent-noop-869egbcc1]] — sibling trap, different root
  cause (references-only root config vs. a real config's incomplete include glob), same review
  instinct (verify coverage via `--listFiles`, don't trust a bare exit-code-0 claim).

## Actionable Takeaways
- Add `--listFiles` (or a temporary extended tsconfig) as a standard step whenever reviewing a PR
  that adds a `.ts` file outside a project's obvious `src/` tree, on ANY TypeScript repo, not just
  ones scaffolded from this starter.
- Open a small fix task against `jengo-components/starters/node-api`'s `tsconfig.json`.
