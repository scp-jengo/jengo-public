---
title: Open the draft PR before investigating, or lose a whole pass to a concurrent session
type: pattern
tags: [agents, concurrency, git, duplicate-work]
---

# Open the draft PR before investigating, or lose a whole pass to a concurrent session

## What happened

An agent picked up a task whose pre-checks (comments, PRs, worktrees) all came back empty, so it looked untouched. It did a full investigation and a complete implementation before opening the draft PR that its protocol required. About 40 minutes later, at the final `git merge origin/develop` step, it discovered that a concurrent session had already merged a byte-for-byte equivalent fix.

## Why

The protocol said to open a draft PR immediately after creating the worktree, so a second dispatch's own pre-check finds the first session's in-flight work. Deep investigation of unfamiliar code felt like the natural first move ("I need to understand the bug before I can describe a plan"), so the PR step was silently deferred past the whole implementation. The existing duplicate-dispatch checks assume the race is caught right before finalising, not that it can only surface through an unrelated merge.

## How to apply

Treat "create worktree" and "open draft PR with a link posted on the task" as one atomic step, done before the first Read or Grep of unfamiliar code. A one-line plan stub as the bootstrap commit is enough. A slightly premature draft PR costs almost nothing; a duplicate investigation, implementation and test pass costs real time.
