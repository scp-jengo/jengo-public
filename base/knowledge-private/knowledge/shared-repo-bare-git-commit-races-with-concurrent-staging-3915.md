---
title: A bare `git commit` (no pathspec) in a shared clone can sweep in a concurrent session's staged files even when your own `git add` named exact paths
source: JengoWork task 3915 (TaskManager) refinement, jengo-knowledge-private wrap-up commit
type: pattern
date_integrated: 2026-09-22
tags: [git, shared-repo, concurrency, commit-discipline]
relevance_to_jengo: Closes a gap in the existing "never git add -A in shared repos" guidance - the same risk exists even WITHOUT -A.
---

# Bare `git commit` races with concurrent staging in shared repos

## Core Claim

The existing rule ("never `git add -A` in a shared repo like jengo-knowledge-private/-system-private/-identity-private - a concurrent session's stray file rides along") is necessary but not sufficient. On task 3915, `git add logs/reflection.log.md logs/session-counter.txt events/session.jsonl` (three exact paths, no `-A`) followed by a bare `git commit -m "..."` still pulled in three unrelated files (`insights/insights.jsonl`, `logs/harness-evolution.log.md`, a new `knowledge/*.md` file) that a DIFFERENT concurrent session had staged with its own `git add` in the gap between this session's `git status` check and its `git commit` call. `git commit` with no pathspec commits the ENTIRE index at the moment it runs, not just the paths a prior `git add` in the same shell named.

Confirmed non-destructive this time: the swept-in content was complete, valid, unrelated refinement work from other sessions (tasks 3913/3917/3925-3926), not truncated or corrupted - so no data was lost, only misattributed into a commit whose message doesn't describe it.

## Implications for Jengo

In any shared (non-worktree) repo, prefer `git commit -- <exact paths>` (pathspec ON THE COMMIT ITSELF) over `git add <paths> && git commit` - the pathspec form only ever commits the named paths regardless of anything else sitting in the index at commit time, closing the race entirely. `git add <paths>` alone is not a sufficient guarantee in a repo multiple concurrent sessions write to.

## Connections

- General shared-repo hygiene already in `CLAUDE.md` Step B/C/E ("NEVER `git add -A` here").
