---
title: Testing-Failed scope rescue — when "Fix this 1 commit" becomes "Fix the whole suite"
source: Task 869cg2t3h (client-manager PR #961), 2026-04-24
type: pattern
date_integrated: 2026-04-24
tags: [testing, ops, orchestrator, triage, scope, vitest]
relevance_to_jengo: Recurrent mode when Testing-Failed retests blow open a much wider problem than the task description described. Default path is a 40h sprint PR; correct path is triage + narrow fix + backlog task.
---

# Testing-Failed scope rescue

## The pattern

1. Branch-audit creates a task like "Review and merge: X" pointing at a branch with N small commits.
2. A placeholder-only PR is merged (no real fix).
3. A human retests and reports `npm test` is red across many unrelated suites.
4. Orchestrator routes the task back to TODO with the retest comment as the new spec.
5. An agent fires. The scope is now "make the whole test suite green", which can be 10x–100x the size of the original branch.

## Signals this is what's happening

- Original "recent commits" list is 1–3 commits of mundane cleanup.
- The merged PR body says "PLACEHOLDER IMPLEMENTATION" or similar (no actual diff).
- The retest comment names **categories** of failures (auth, login, modal, …) rather than a specific regression.
- Running the suite on clean develop shows dozens of failures that predate the branch.

## The correct protocol

1. **Don't** attempt to fix every red test in one PR. That becomes the 40h audit-sprint pattern and the PR becomes unreviewable.
2. **Do** triage by root cause. Each failure generally falls into one of:
   - **Test harness drift** (vitest config picks up Playwright specs; mis-named `.test.tsx` demo files; misleading dependency globals).
   - **Component API drift** (placeholder text changed, buttons conditionally rendered on `__CONFIG__`, icon class renames in lib upgrades, method signatures changed).
   - **Library upgrade compat** (lucide-react renames `AlertTriangle` → `TriangleAlert`; focus-trap-react needs a tabbable child that jsdom can't provide).
   - **Service contract change** (graceful-degradation in auth.status(); store `isLoading` no longer toggled by login).
   - **Structural obsolescence** (tests asserting an old component public API that has been fully refactored; giant integration-test files whose MSW harness no longer matches the App).
3. **Green what you can green** with drift fixes. These are cheap, verifiable, and reviewable.
4. **Skip with inline TODO + file a backlog task** for the structural-obsolescence bucket. Don't rewrite a 600-LoC integration test to "make it green" — that's a separate, deliberate piece of work.

## Concrete tricks that came up in 869cg2t3h

- **Exclude `e2e/` from vitest** via `test.exclude` — Playwright specs detonate under jsdom.
- **Rename misnamed demo files**: `ConfirmationAction.test.tsx` with no `describe` blocks fails vitest. Rename → `ConfirmationActionDemo.tsx`.
- **Per-test `window.__CONFIG__`** mock in `beforeEach` for components that gate OAuth buttons on config presence.
- **Mock `focus-trap` children**: focus-trap-react's jsdom mount fails without a tabbable child — mock the wrapper component, not the whole modal.
- **Grapheme counting**: use `Intl.Segmenter` (Node 16+) for correct ZWJ emoji counting instead of `Array.from(text).length`.
- **Scope selectors by role** when a text like "Schedule Post" appears as both heading and button (`getByRole('button', { name: /schedule post/i })`).
- **Seed future dates** on components with past-date validation so button clicks actually reach the API mock.

## Expected outcome

Small, tight PR (typically <20 files) that gets the suite from N red → 0 red + M skipped, with a single backlog task capturing the structural rewrites. Reviewable, safe, and leaves the codebase better than a team member left it.

Memory anchor: `feedback_audit_tasks_are_findings_plus_backlog.md` + `feedback_testing_failed_todo_with_legit_scope.md`.
