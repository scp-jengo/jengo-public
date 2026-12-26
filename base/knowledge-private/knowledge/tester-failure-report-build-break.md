---
title: Tester failure on feature X may be a base-branch build break
source: session 2026-04-23, task 869ck3j46 (Lead Pipeline Kanban Board — leadmanager)
type: pattern
date_integrated: 2026-04-23
tags: [testing, ci, regressions, evaluate-merge, autonomous-orchestration]
relevance_to_jengo: Autonomous agents doing "testing-failed flips evaluate-merge terminal" work must not assume the tester's narrative points at the feature's own code
---

# Tester failure on feature X may be a base-branch build break

## The pattern

A human tester retests a merged feature on the base branch and reports the feature
as non-testable. The agent that picks up the resulting `todo` naturally reads the
failure as a problem with the feature's code. That read can be wrong.

In task 869ck3j46 the tester wrote:
> Retested on develop checkout cb04baef. Outcome: FAILED.
> The lead flow is already failing before a board view can be exercised,
> and no working board entry point was found in the tested flow.

The Pipeline Kanban from PR #30 was intact. The actual cause: PRs #33, #34, #35
merged afterwards with 21 backend + 22 TypeScript compile errors — references to
Lead properties, EF DbSets, UI components, and React state hooks that were never
declared in the files that used them. develop wouldn't build. The kanban was
perfectly coded and perfectly unreachable.

The tester's "no working board entry point was found" was literally true and
entirely misleading about the root cause.

## Why it happens

- The repository has no CI gate that blocks merge on `dotnet build` /
  `tsc --noEmit` failures — multiple PRs can merge in sequence while each one
  references declarations that were supposed to land in a sibling PR but didn't
- Migrations added columns but agent-authored C# forgot the matching property on
  the entity. Later agents using those columns (StaleLeadJobService, etc.) then
  fail silently at compile time.
- Frontend: routes reference components that are never imported; JSX references
  state hooks that are never declared. The files compile only if you ignore them.
- Each individual PR diff looks complete in isolation. The incoherence is
  cross-PR.

## Operating rule for evaluate-merge / testing-failed tasks

Before investigating the feature the tester reported, confirm the base branch
itself builds:

1. `git fetch origin && git checkout -B local origin/<default_branch>`
2. Backend: `dotnet build <main csproj> -c Debug`
3. Frontend: `npx tsc -b --noEmit` (or `npm run build` if tsc is project-wired)

If either fails, the tester was describing a symptom. Fix the build regression
first, under the same task (`fix: restore build so <feature> is testable
(<task-id>)`), and let the rest of the test report resolve itself.

Only after the base branch builds should you try to reproduce the tester's
specific feature failure.

## Signal strength by tester phrasing

| Tester phrase | Likely meaning |
|---------------|---------------|
| "no working entry point was found" | Base branch may not build; whole app may not boot |
| "X is already failing before Y can be exercised" | Upstream dependency of Y is broken, not Y itself |
| "feature did not work as described" | Probably feature-specific bug |
| "reproduced: clicked A, got B, expected C" | Definitely feature-specific |

First two = check build/boot before feature. Last two = straight to feature code.

## Cross-connection

Related to existing memory [Testing-failed flips evaluate-merge terminal]
(feedback_testing_failed_flips_evaluate_merge_terminal.md) — that memory routes
such tasks to `todo` with fix guidance. This pattern refines where to look for
the fix.
