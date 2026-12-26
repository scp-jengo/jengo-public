---
title: Add/add conflict on ComponentName.test.tsx from two sibling feature PRs — split into two files, don't concatenate
source: seo-god PR #747 (task 805, dashboard workflow FAQ/publication/monitoring Skip/Next buttons) review session 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [merge-conflicts, add-add, vitest, vi-mock, sibling-prs, test-files, mechanical-resolution]
relevance_to_jengo: Distinct from test-scaffolding-add-add-conflict-feature-prs-shipping-infra.md — that pattern is about testing INFRASTRUCTURE (vitest.config.ts/setup.ts) drifting between a dedicated infra PR and feature PRs, routed to feedback because reconciling scope requires human judgment. This pattern is about two ORDINARY feature-test files for the SAME source component, independently authored by two unrelated bugfix tasks, and it IS mechanically auto-resolvable — no feedback bounce needed.
---

# Add/add conflict on `ComponentName.test.tsx` — split into two files, don't concatenate

## Core Claim

When two sibling PRs each add a brand-new `describe` block testing the SAME source component (e.g. `DashboardPage.test.tsx` for `DashboardPage.tsx`) but for genuinely disjoint behavior, and both land on develop/gets merged into a branch that already has its own new test file at that exact path, git reports an `add/add` conflict. Unlike the testing-infrastructure variant (route to feedback, needs human judgment on canonical scope), this shape is **mechanically resolvable in-session**: split the conflicted file into two separate, distinctly-named test files, one per originating task. Do NOT try to concatenate both `describe` blocks into one file — if both sides independently call `vi.mock('axios', ...)` (or `vi.mock('../stores/websiteStore', ...)`, or any other shared dependency) with different mock shapes, a single merged file ends up with two `vi.mock()` calls for the same module path. Vitest/`vi.mock` hoists mock factories to the top of the file; two competing mocks for the same module in one file is a correctness hazard (whichever resolves last silently wins, invalidating the other suite's assumptions) even when it doesn't hard-error.

## Concrete Case (PR #747, task 805, 2026-08-28)

Task 805 (`fix/805-workflow-faq-skip-next`) added `frontend/src/pages/DashboardPage.test.tsx` with 4 new tests covering the FAQ/publication/monitoring step Skip/Next/Complete buttons. While the PR sat in review, task 806 (health-score-toast race-condition fix, PR #744) merged to develop and independently created its OWN `frontend/src/pages/DashboardPage.test.tsx` with 3 tests covering an unrelated bug (toast visibility gated on stale `onboardingCompleted` closure).

`git merge origin/develop` produced:
```
CONFLICT (add/add): Merge conflict in frontend/src/pages/DashboardPage.test.tsx
```

Both sides had incompatible `vi.mock()` calls for the same two modules:
- `vi.mock('../stores/websiteStore', ...)` — HEAD (805) returned a fixed `{ selectedWebsiteId: 1 }`; develop (806) returned a mutable `currentWebsiteId` variable defaulting to `9999`.
- `vi.mock('axios', ...)` — HEAD mocked only `{ get, post }`; develop mocked `{ get, post, put }` plus `isAxiosError`.

Concatenating both blocks into one file would have produced two `vi.mock('axios', ...)` factory calls in the same module — a real hazard, not just an aesthetic one, since which one vitest actually applies is not something to leave to chance.

## Resolution (mechanical, no feedback bounce)

1. Identify the `<<<<<<< HEAD` / `=======` / `>>>>>>> origin/develop` boundaries.
2. Extract any content OUTSIDE the markers (a shared first line like `// @vitest-environment jsdom`, or shared trailing closing braces if git's diff3 happened to treat them as common context) — this belongs in BOTH resulting files.
3. Write HEAD's block (common-before + head-only lines + common-after) back to the ORIGINAL filename.
4. Write develop's block (common-before + develop-only lines + common-after) to a NEW, distinctly-named file (e.g. `DashboardPage.healthscore-toast.test.tsx` — task/feature-scoped suffix, matching this repo's own existing convention of `FAQPage.generate-all-label.test.tsx` / `FAQPage.sync-counter.test.tsx`).
5. `git add` both files, commit the merge, rebuild + rerun the full test suite on the merged head (not just the new file) to confirm no cross-file interference.

A small Python script (not manual copy-paste) is the reliable way to do step 2-4 correctly — manually eyeballing conflict-marker boundaries in a 456-line diff risks dropping a line or misplacing the common-after trailer (which, in this case, was the closing `})\n})\n` of the LAST test in develop's block — easy to mistake for HEAD's own closing braces since both files end in structurally identical syntax).

## Recognition Signature (contrast with the infra-PR pattern)

| Signal | Infra-PR pattern (route to feedback) | This pattern (mechanical) |
|---|---|---|
| File type | Config/setup/convention file (`vitest.config.ts`, `setup.ts`) | An ordinary `*.test.tsx`/`*.test.ts` file for one specific component |
| What each side represents | One canonical/comprehensive version, one minimal/stopgap version — asymmetric, one side should "win" | Two symmetric, independently-complete, disjoint-behavior test suites — neither should be discarded |
| Correct outcome | Pick the superset (usually the dedicated infra PR's version), possibly losing the other side's additions | Keep BOTH suites, as two files |
| Judgment required | Yes — verify no feature-side property/test gets silently dropped by picking one side | No — splitting is content-preserving and mechanical once the marker boundaries are correctly parsed |

**Fast filter:** `add/add` on a `*.test.{ts,tsx,js,jsx}` file whose name matches an existing SOURCE component (not a shared config file) is almost always two independent, complete feature-test suites — split, verify both suites still pass post-split, done in-session. `add/add` on a shared config/setup file is the other pattern — route to feedback per that doc.

## Connections to Existing Knowledge

- `test-scaffolding-add-add-conflict-feature-prs-shipping-infra.md` — sibling `add/add` pattern at the config-file level; opposite routing decision (feedback vs. mechanical).
- `stacked-pr-base-deleted-auto-close-recovery.md` and the STOWAWAY-SEMANTIC-DUPLICATE / SIBLING-SAVE-PATH review checks in the ClickUp review protocol — same family of "two sibling PRs touch overlapping ground while both are individually correct" problems; this is the test-file-specific instance.

## Actionable Takeaway

On any `add/add` conflict on a `ComponentName.test.tsx` path during a develop-merge inside a review session: before assuming this needs a feedback bounce, check whether both sides are ordinary, symmetric feature-test additions for the same component (not a shared infra/config file). If so, split mechanically into two distinctly-named files (task/feature-scoped suffix) rather than trying to reconcile `vi.mock()` calls for the same module into one file, then re-verify the FULL suite on the merged head before pushing.
