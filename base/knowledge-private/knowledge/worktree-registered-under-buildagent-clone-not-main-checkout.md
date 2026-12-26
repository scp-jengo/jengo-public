---
title: Worktree pool entries can be registered under a build-agent clone, not the main checkout
source: task 763 (seo-god, example.com homepage title tag), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [git, worktree, seo-god, buildagent, review-session]
relevance_to_jengo: prevents a false "worktree missing/orphaned" diagnosis when releasing a worktree after a PR merges
---

# Worktree pool entries can be registered under a build-agent clone, not the main checkout

## Core Claims

1. `worktrees.pool.md` lists a worktree path (e.g. `C:/projects/seo-god-763`) without saying
   which git clone it's a worktree *of*. For seo-god, that clone is not always
   `C:/projects/seo-god` — it can be `C:/buildagents/seo-god`, the dev-server build agent's
   own clone.
2. Running `git -C C:/projects/seo-god worktree list` does NOT show a worktree that was
   actually created against `C:/buildagents/seo-god`. It looks orphaned/missing even though
   the directory is present, has real content, and `git status` inside it works fine.
3. The real owning clone is recorded in the worktree directory's own `.git` file (a plain
   text file, not a directory, for any worktree): `gitdir: C:/buildagents/seo-god/.git/worktrees/seo-god-763`.
4. `git worktree remove` must be run against the OWNING clone, not whichever clone happens
   to be handy — `git -C C:/buildagents/seo-god worktree remove C:/projects/seo-god-763 --force`
   worked cleanly; the equivalent command against `C:/projects/seo-god` would have found
   nothing to remove (git worktree metadata isn't shared between separate clones of the same
   remote).

## Key Concepts

- A **git worktree** is only known to the specific clone (`.git` directory) it was created
  from — `git worktree add` run inside `C:/buildagents/seo-god` registers the new worktree's
  metadata under `C:/buildagents/seo-god/.git/worktrees/`, invisible to any other clone of
  the same remote, including `C:/projects/seo-god`.
- seo-god has (at least) two independent local clones on this dev server: the ordinary
  `C:/projects/seo-god` orchestration checkout, and `C:/buildagents/seo-god`, the scheduled
  build-agent's own clone (used for CI/deploy automation). Both point at the same GitHub
  remote but are unrelated as far as git worktree bookkeeping is concerned.

## Implications for Jengo

- Before concluding a worktree pool entry is stale/orphaned because it's absent from
  `git worktree list` on the "obvious" base repo, `cat` the worktree directory's own `.git`
  file to find its real `gitdir:` — then run `worktree remove` against that clone.
- This is a one-line check (`cat <worktree>/.git`), cheap enough to always do before deciding
  a worktree needs manual `rm -rf` cleanup instead of a clean `git worktree remove`.

## Connections to Existing Knowledge

- Related to the general worktree-pool hygiene guidance in `worktrees.pool.md` itself and
  `skills/worktree-cleanup.md` — this is a specific gotcha within that broader workflow,
  specific to repos (like seo-god) that also have a build-agent clone on the same host.

## Actionable Takeaways

- When releasing a worktree during a review/merge session, don't assume `C:/projects/<repo>`
  is the owning clone — check `<worktree>/.git`'s `gitdir:` line first, especially for repos
  known to have a `C:/buildagents/<repo>` build-agent clone (seo-god confirmed; check others
  case-by-case).
