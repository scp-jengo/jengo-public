---
title: Verify against repo default_branch, not assumed main
source: task 869cy8amh (Evaluate & merge: Dashboard FAQ navigation fix)
type: ops pattern
date_integrated: 2026-04-18
tags: [orchestration, evaluate-merge, git, github, verification]
relevance_to_jengo: Every evaluate-merge task checks "is this shipped?" — wrong branch assumption produces a false-negative that looks like a regression and can trigger needless re-implementation.
---

# Verify against repo default_branch, not assumed main

## Core Claims

1. When evaluate-merge or "already-shipped" verification runs, the relevant shipping branch is the repo's `default_branch`, not the literal name `main`.
2. `seo-god` (and likely other Jengo-owned repos) uses `develop` as its default branch. `main` is stale or a slower-moving release pointer.
3. A prior agent's comment on this task said "merged into main as PR #434." PR #434's `baseRefName` was `develop`. Checking `main`'s DashboardPage.tsx showed the broken code still present — which looked like a regression but was just the wrong branch.

## Mechanism

`GET /repos/{owner}/{repo}` returns `default_branch`. PRs carry `baseRefName` explicitly.
If an agent hardcodes `--ref main` into `gh api .../contents/...` or `git log main`, the answer is authoritative *for main*, not for "what's live." When main lags develop by dozens of commits, the file read can return pre-fix code even though the fix is merged.

## Implications for Jengo

- Verification protocol must fetch `default_branch` once per repo before reading files.
- For `gh pr view <N>`, trust `baseRefName` as the shipping target for that PR.
- `gh api repos/OWNER/REPO/compare/main...<merge-sha>` giving `status: diverged` is a clue, not a regression — translate to "wrong branch, try default."

## Actionable Takeaways

1. In Bash snippets used by orchestration prompts, replace `ref=main` with `ref=$(gh api repos/OWNER/REPO --jq .default_branch)` OR read the PR's own `baseRefName` first.
2. When prior comments say "merged into main," don't trust the branch name — re-derive it from the PR.
3. When verification appears to show the fix reverted, first re-check on `default_branch` before concluding regression.

## Connections to Existing Knowledge

- `orchestrator-review-status-reque-loop.md` — same task class (evaluate-merge re-queue). This pattern refines the verification step.
- Feedback memory `feedback_evaluate_merge_already_shipped.md` — scope diff should be file-by-file on the correct branch.
