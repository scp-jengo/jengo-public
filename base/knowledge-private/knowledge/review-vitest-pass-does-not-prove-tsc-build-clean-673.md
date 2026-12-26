---
title: "Review check — vitest passing does not prove npm run build (tsc -b) is clean"
task: 556 / PR #673 (seo-god, Brand Signal Dashboard)
date: 2026-08-21
---

## Pattern

In a TypeScript + Vite + Vitest frontend, `npm test` (vitest) and `npm run build` (typically
`tsc -b && vite build`) check genuinely different things: vitest transpiles-and-runs without
type-checking by default (esbuild/swc strip types, they don't validate them), while `tsc -b`
does full type-checking across the project's referenced tsconfigs. A PR's own new test file can
have a real, build-breaking TypeScript error and still show 100% green under `npm test` — the
error only surfaces under the actual production build command.

This is a *different* failure mode from the already-documented
`tsc-noemit-root-project-references-silent-noop` gotcha (that one is about invoking `tsc` wrong
— a bare `tsc --noEmit` against a root `tsconfig.json` with `"references"` + `"files": []` is a
silent no-op). Here, `tsc -b` was invoked *correctly* via the project's real `npm run build`
script and caught a genuine error; the trap is that the implementer's own "frontend: build
clean, N/N tests pass" claim was very likely derived by running `npm test` alone and never
running `npm run build` at all — the two commands sound redundant ("of course a passing test
suite means the code compiles") but are not.

## Confirmed instance

Task 556 / PR #673 (owner/seo-god, Brand Signal Dashboard): implementer's PR comment
claimed "Frontend: build clean, 70/70 tests pass." Independent review-session verification in a
clean worktree at the PR head:
- `npx vitest run BrandSignalsPanel.test.tsx` → 3/3 passed, no errors.
- `npm run build` (`tsc -b && vite build`) → real `TS2322` error: `mockResponse` (typed
  `typeof fullResponse | typeof notConnectedResponse`) was reassigned to `notEnoughDataResponse`,
  a third object literal with an incompatible inferred shape (`changePercent: null` vs.
  `fullResponse`'s inferred `changePercent: number`) that was never part of the declared union.

Backend was fully verified clean in the same session (dotnet build 0 errors, 344/344 tests
including the PR's own new hand-computed click-preference fixture) — so this was not a case of
the implementer skipping verification altogether, just skipping the one frontend command that
would have caught this specific class of bug.

## Detection rule

Whenever a PR's own claim is "frontend build clean" and its diff adds/edits a `.test.tsx`/
`.test.ts` file, do not accept a passing `npm test`/vitest run as proof — independently run the
project's actual `npm run build` script (read `package.json`'s `"build"` script, don't assume
`tsc -b && vite build`; some repos wire it differently) against the PR head. This is now part of
the general **NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS CHECK** review pattern (previously
documented only for the .NET solution-vs-project-build gap) — same root cause (a broad "green"
signal masking a narrower real failure), same fix (isolate and re-run the actual failing
command), now confirmed on the TypeScript/frontend side too.

## Cross-reference

See also `tsc-noemit-root-project-references-silent-noop-869egbcc1.md` (the inverse trap — tsc
invoked wrong reports false-clean) and the review protocol's `NEW-TEST-FILE-DOES-IT-ACTUALLY-
BUILD-AND-PASS CHECK` (task 869cmtykg / PR #70, iam-system, .NET version of this same pattern).
