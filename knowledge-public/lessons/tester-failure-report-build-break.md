---
title: A tester failure on feature X may be a base-branch build break
type: pattern
tags: [testing, ci, regressions, agents]
---

# A tester failure on feature X may be a base-branch build break

## The pattern

A tester retests a merged feature on the base branch and reports it as not testable ("no working entry point was found", "already failing before the view can be exercised"). An agent that picks up the resulting ticket naturally reads this as a bug in the feature. That can be wrong.

In one case the feature was intact. Three later PRs had merged with 20+ backend and 20+ TypeScript compile errors (references to properties, DbSets, components and state hooks that were never declared), so the base branch did not build. The feature was perfectly coded and unreachable. The tester's sentence was literally true and misleading about the root cause.

## Why it happens

- No CI gate blocks merges on `dotnet build` / `tsc --noEmit`, so several PRs can merge in sequence while each references declarations that were supposed to land in a sibling PR.
- A migration adds columns but the agent-written entity class forgets the matching property.
- Frontend routes reference components that were never imported.
- Each PR diff looks complete in isolation; the incoherence is cross-PR.

## Operating rule

Before investigating the reported feature, confirm the base branch builds:

1. Fetch and check out the default branch.
2. Backend: build the main project. Frontend: `tsc --noEmit` or the normal build.
3. If either fails, fix the build regression first, then re-test the feature.

## Signal strength by phrasing

| Tester phrase | Likely meaning |
|---|---|
| "no working entry point was found" | the app may not build or boot |
| "X is already failing before Y can be exercised" | an upstream dependency is broken, not Y |
| "feature did not work as described" | probably a feature bug |
| "clicked A, got B, expected C" | a feature bug |

The first two: check build and boot first. The last two: go straight to the feature code.
