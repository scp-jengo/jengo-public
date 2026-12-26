---
title: Verify a PR's new regression test actually catches the bug by temporarily reverting the fix
source: task 869ej9r51 (a client Insights, PR #1047 — search island never mounts after soft-nav)
type: pattern
date_integrated: 2026-08-15
tags: [code-review, verification, regression-test, react, flushsync, a client-platform]
relevance_to_jengo: Closes a gap in the review protocol's verification gate — "tests pass" alone doesn't prove a new regression test is meaningful.
---

# Verify a regression test isn't vacuous by reverting the fix it claims to cover

## Core Claims
1. A PR's own claim of "N/N tests pass" (even independently re-run and confirmed) does not prove
   its NEW regression test actually exercises the bug it claims to guard against — a test can pass
   trivially regardless of the fix (wrong assertion, mocked-away dependency, event never actually
   racing in the test harness) and a green run looks identical either way.
2. The cheap, definitive way to prove a regression test is real: in an isolated worktree, temporarily
   revert JUST the production code fix (not the test), re-run that one test file, and confirm it now
   FAILS. Re-apply the fix (or just discard the worktree) afterward.
3. This is distinct from "does the diff match the described root cause" (a static/manual check) —
   it's a live, falsifiable confirmation that the test would have caught the regression on the
   pre-fix code.

## Key Concepts
- **Vacuous regression test:** a test added alongside a fix that passes both with and without the
  fix present, giving zero actual protection against the bug recurring.
- **Temporary revert-to-verify:** the specific technique — isolate in a disposable worktree, revert
  only the fix lines, run only the new test, observe red, then discard the worktree (never commit
  the reverted state).

## Architecture / Mechanism
Applied to PR #1047 (a client-platform): the fix wraps `mountOwnedContent`'s `ownedRoot.render(...)`
call in React 18's `flushSync`, so the owned-page DOM commits synchronously before
`bi:content-swapped` dispatches (main.tsx's `mountAll()` listens for that event to find island mount
points like `#bi-search-root`). The PR's own new test
(`pageSwap.mountTiming.test.tsx`) asserts an island node exists at the moment the event fires.

Verification sequence used:
1. `git worktree add ../a client-platform-verify-<task> origin/develop --detach` (isolated, disposable,
   never touches the dirty base checkout or any other session's worktree).
2. `npm install` (no `package-lock.json` present in this repo, so `npm ci` fails with
   "loadVirtual requires existing shrinkwrap file" — use `npm install` instead).
3. Run the full frontend suite (`npx vitest run`) — confirmed 9/9 passing, matching the PR's own
   claim, plus `npm run build` clean.
4. **The key step:** Edit `pageSwap.ts` in the worktree to remove the `flushSync` wrapper (revert to
   plain `ownedRoot.render(...)`), then `npx vitest run src/router/pageSwap.mountTiming.test.tsx`
   again. It failed (`expected false to be true`) — proving the test is real, not vacuous.
5. `git worktree remove <path> --force` to discard (no commit ever made in the worktree).

Also separately confirmed the `tsconfig.json` in this project has the `"files": []` +
`"references"` shape (see `tsc-noemit-root-project-references-silent-noop` finding) — used
`npx tsc -p tsconfig.app.json --noEmit` rather than a bare `npx tsc --noEmit`, which found 2
pre-existing, unrelated errors in `ProposeForm.tsx` (confirmed unrelated: PR #1047's file list is
only `pageSwap.ts` + the new test file).

## Implications for Jengo
When reviewing an already-merged PR (or any PR) whose acceptance evidence rests on a NEW test file,
add the revert-and-rerun step whenever the fix is cheap to isolate (a single wrapped call, a single
conditional, a single guard) — it costs one extra `vitest run`/`dotnet test` invocation and turns
"the test passes" into "the test would have caught the bug." Skip it only when the fix is too
entangled to cleanly revert in isolation (in which case, say so and rely on the static
diff-matches-root-cause check alone).

## Connections to Existing Knowledge
- Complements `knowledge/tsc-noemit-root-project-references-silent-noop-869egbcc1.md` (same repo,
  same tsconfig gotcha, confirmed again here).
- Sibling to the NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS CHECK already in the review protocol
  (verifies a new test file's PROJECT builds/runs at all) — this technique goes one step further and
  verifies the new test's CONTENT is meaningful, not just that it executes and passes.
- General class: anti-sycophancy applied to a PR's own verification claims — "tests pass" is a claim
  to falsify, not a fact to inherit, same spirit as the NO-PR ground-truth verification checks.

## Actionable Takeaways
- Add this as a standard step for any review where the PR's evidence is "N/N new+existing tests
  green" and the fix is a small, cleanly-revertible code change: revert fix → rerun the new test →
  confirm red → re-discard the worktree.
