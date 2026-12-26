---
type: hazard
date_integrated: 2026-08-08
relevance_to_jengo: base-repo checkouts are supposed to stay clean (worktree-first rule) — this repo's base checkout does not, and a session that doesn't check `git status` first could build/test against the wrong tree or destroy unlanded work
---


## Core Claim

~6099 insertions **staged but never committed** directly on local `main`, which itself is 17
commits behind `origin/main`. This includes a live SQLite file
(`data/tenants/<tenant>/coach.db` + `-shm`/`-wal`) and a large slice of backend/frontend feature
code (Tenant system, Admin/Categorie/Instellingen endpoints, several deploy tools). This is
**not** related to any currently-open PR or worktree — none of the 4 other active worktrees for
this repo (`869e7ngbn`, `869e7nge6`, `869e8wk2c`, `869eed8g4`) match this content, and it predates
the task 869eej1z6 work entirely.

## What To Do About It

- **Do not build or test against the base repo checkout.** Always locate the task's own worktree
  (`git worktree list` in the base repo) and work there — this is standard practice already, but
  this repo is a concrete case where skipping it would silently test against unrelated, half-baked
  state.
- **Do not run `git checkout`, `git reset`, `git clean`, or `git stash drop` on the base repo** to
  "clean it up" — the staged content could be unlanded work from an interrupted session and this
  memory doc does not establish it is safe to discard. Flag it to the owner instead.
- If a future session needs the base repo checkout clean (e.g. to create a new worktree branch from
  a known-good `main`), check `git status` first; if it's still dirty, use `git worktree add` from
  `origin/main` directly rather than touching the dirty local `main`.

## Detection Method

`git status` on a repo's base checkout (not a worktree) showing large `Changes to be committed`
with no corresponding recent commit message, combined with `git worktree list` showing the content
doesn't match any live worktree's branch — that combination means the base repo was worked on
directly at some point, violating the worktree-first rule, and the work was never committed or
cleaned up.

## Proportionality

Not investigated further this session (out of scope for a review-only task on 869eej1z6, and
touching another session's possibly-unlanded work is a destructive-action risk). Flagged here so
a future session doesn't build against it by accident, and flagged to the owner as a project note.
