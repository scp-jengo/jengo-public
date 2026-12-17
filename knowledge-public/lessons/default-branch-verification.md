---
title: Verify "is it shipped" against the repo's default branch, not an assumed main
type: ops pattern
tags: [orchestration, git, github, verification]
---

# Verify against the repo's default_branch, not an assumed `main`

## Core claims

1. When verifying that a change is already shipped, the relevant branch is the repo's `default_branch`, not the literal name `main`.
2. Some repos use `develop` as default, with `main` as a stale or slower-moving release pointer.
3. A prior comment said "merged into main as PR N", but the PR's `baseRefName` was `develop`. Reading `main` showed the broken code still present, which looked like a regression but was only the wrong branch.

## Mechanism

`GET /repos/{owner}/{repo}` returns `default_branch`; PRs carry `baseRefName`. Hardcoding `--ref main` in `gh api .../contents/...` or `git log main` gives an authoritative answer for `main` only. When main lags develop by many commits, the file read can return pre-fix code although the fix is merged. A `compare` result of `diverged` is a clue to check the other branch, not proof of regression.

## Rules

- Fetch `default_branch` once per repo before reading files: `ref=$(gh api repos/OWNER/REPO --jq .default_branch)`, or read the PR's own `baseRefName`.
- Do not trust the branch name in a prior comment; re-derive it from the PR.
- If verification seems to show a fix reverted, re-check on the default branch before concluding regression.
