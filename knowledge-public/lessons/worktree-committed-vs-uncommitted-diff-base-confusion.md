---
title: git diff origin/develop...HEAD hides uncommitted work: use git diff HEAD
type: pattern
tags: [git, worktree, diff, investigation]
---

# `git diff origin/develop...HEAD` hides uncommitted WIP

## Core claim

When an agent finds an existing worktree for a task, the natural first move is `git diff origin/develop...HEAD`. That shows only committed history. It silently omits uncommitted working-tree changes, even large, complete, well-tested ones.

In one case this caused a roughly 15-minute misdiagnosis. The branch's only commit was a one-line "wip: plan" bootstrap commit (a common result of an "open a draft PR immediately" protocol), so the committed diff looked like a thin skeleton. The real implementation (DI registration, library configuration, migration blocks, endpoint gate logic) was sitting uncommitted in the working tree. `git status --short` had already listed those files, but the wrong diff base led to "mostly unimplemented" when the truth was "essentially complete, needs verification".

## The two questions

- `git diff origin/develop...HEAD`: what did this branch commit relative to the base? Right for finished, pushed work and for estimating a PR's size.
- `git diff HEAD` (plus `git status --short` and reading the files): what is in this checkout right now, committed or not? Right when you are about to continue work in a found worktree.

## Rule

When a worktree exists and `git status --short` shows modified or untracked files, use `git diff HEAD` to see what a previous session wrote. A worktree whose only commit is a placeholder will make the three-dot diff look almost empty even when the working tree holds a large real implementation.
