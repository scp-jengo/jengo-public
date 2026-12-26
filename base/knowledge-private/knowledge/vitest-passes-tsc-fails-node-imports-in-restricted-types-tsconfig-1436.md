---
title: A new vitest test file using node: imports can pass vitest but fail tsc -b when tsconfig's "types" array is restricted
task: 1436
repo: owner/seo-god
pr: 845
date: 2026-09-04
---

## What happened

PR #845 (seo-god, task 1436 — SPA soft-404 fix) added a new self-syncing
regression test, `frontend/src/webConfigSpaRoutes.test.ts`, that imports
`node:fs`/`node:path`/`node:url` to read `App.tsx` and `web.config` at test
time. The implementer's own AGENT_PROGRESS.md claimed "`tsc -b` and
`vite build` both clean" and `vitest run` reported 291/291 passing — both
true statements, and both consistent with the file being completely broken
under the project's real build pipeline.

`npm run build` in this project is `tsc -b && vite build && node
scripts/prerender.mjs`. A cold `npx tsc -b --force` (clearing
`node_modules/.tmp/*.tsbuildinfo` first) reproducibly failed with:

```
src/webConfigSpaRoutes.test.ts(2,30): error TS2307: Cannot find module 'node:fs' or its corresponding type declarations.
src/webConfigSpaRoutes.test.ts(3,31): error TS2307: Cannot find module 'node:path' ...
src/webConfigSpaRoutes.test.ts(4,31): error TS2307: Cannot find module 'node:url' ...
```

Confirmed this was present in the PR's ORIGINAL commit (before any merge),
not introduced by conflict resolution — `git show <original-head>:frontend/tsconfig.app.json`
already had the same restricted `"types"` array.

## Root cause

`frontend/tsconfig.app.json` (the project reference that owns `include:
["src"]`, i.e. every file under `src/`, tests included) declares:

```json
"types": ["vite/client"],
```

When `"types"` is explicitly set, TypeScript does NOT auto-include every
`@types/*` package found in `node_modules` — only the ones listed. `@types/node`
is a devDependency, and IS included via a separate `tsconfig.node.json`
(`"types": ["node"]`), but that project's `include` is only `["vite.config.ts"]`
— it never covers anything under `src/`.

Vitest, by contrast, transpiles with esbuild and never asks `tsc` to resolve
module types at all — it only cares whether the JS at runtime can `import
'node:fs'` (Node/Vitest's own runtime always can). So `vitest run` gives zero
signal about this class of bug, no matter how many tests in the file pass.

This is a JS/TS-specific new instance of the general principle already
documented in
[[review-verify-new-test-file-builds-and-nullable-sql-param-type]] (the
NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS review check) — that check's
prior confirmed instance was a .NET floating-package-version skew (MSB3277 to
CS1705); this is the same shape (a new test file is the first thing to
exercise a previously-dormant boundary) but the boundary here is a
`tsconfig`'s restricted `"types"` array against `node:`-prefixed imports.

## Fix used (safer than the obvious one)

The tempting fix is widening `tsconfig.app.json`'s `"types"` array to include
`"node"` project-wide — but that risks silently changing global type
resolution for the ENTIRE browser-side app (e.g. `setTimeout`'s return type
differs between DOM lib, `number`, and Node lib, `NodeJS.Timeout`; a global
`Buffer`/`process` becoming visible where it wasn't before). For a large app
this is a real, hard-to-fully-audit blast radius for a single new test file's
needs.

The narrow, file-scoped fix: add a triple-slash directive at the top of ONLY
the new file:

```ts
/// <reference types="node" />
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
```

This pulls in the `@types/node` ambient declarations for that one file's
compilation unit without touching the shared `tsconfig.app.json` at all.
Verified: `npx tsc -b --force` clean afterward, `vite build` clean, `vitest
run` still 298/298 (82/82 in the new test itself).

## How to apply

Whenever a NEW test file under a `tsconfig.app.json`-style project (one with
an explicit, restricted `"types"` array) needs a Node builtin (`node:fs`,
`node:path`, `node:url`, `node:crypto`, etc. — a common need for
"self-syncing" tests that read source files at test time, see
[[a client-i18n-cluster-testing]]-style regression-test conventions):

1. Don't trust "vitest passes" as proof the file builds — re-run the
   project's REAL build script (`npm run build`, or at minimum `npx tsc -b
   --force` after clearing `.tmp/*.tsbuildinfo`) whenever a new test file
   imports anything with a `node:` prefix.
2. Prefer a per-file `/// <reference types="node" />` over widening the
   shared tsconfig's `"types"` array, unless multiple files across the
   project already need Node types (in which case a small, test-only
   tsconfig override — a third project reference restricted to `**/*.test.ts`
   — is worth doing once rather than sprinkling triple-slash directives).

## Related

- [[review-verify-new-test-file-builds-and-nullable-sql-param-type]] — the
  general "new test file exercises a dormant boundary" review check this is
  a JS/TS variant of.
- [[tsc-noemit-root-project-references-silent-noop-869egbcc1]] — a different
  tsc/project-references trap on the same kind of split-tsconfig setup (that
  one is a false-clean SILENT no-op from a bare `tsc --noEmit`; this one is a
  real, loud failure once `-b`/`--build` mode is used correctly — worth
  reading together since both concern verifying claims against a
  `tsconfig.json` that only has `"references"` + `"files": []`).
