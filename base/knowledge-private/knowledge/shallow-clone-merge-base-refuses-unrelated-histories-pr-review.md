---
title: A `--depth 1` review clone breaks `git merge-base`/`git merge` between a PR branch and the default branch, even though real ancestry exists
source: task 869ehd2cb (a client-platform, PR #963, review session)
type: pattern
date_integrated: 2026-08-12
tags: [git, shallow-clone, merge-base, code-review, pr-review]
relevance_to_jengo: review sessions routinely `git clone --depth 1` a repo for speed before fetching a PR's head to review it — this gotcha bites exactly at the "resolve the merge conflict before merging" step the review protocol already walks through
---

# Shallow clone breaks `git merge`/`git merge-base` between a PR branch and origin/<default>

## Core Claims

1. `git clone --depth 1 <repo>` followed by `git fetch origin pull/<N>/head:pr<N>` (the common
   review-session pattern for grabbing a PR's exact commits without `gh pr checkout`'s extra
   network round-trips) leaves the local clone with TWO disconnected shallow histories: the
   default branch's tip-only history from the initial clone, and the PR branch's own tip-only
   history from the pull-ref fetch. Even when the two branches share real ancestry on the actual
   remote, the local clone has no commit objects connecting them.
2. `git merge-base <pr-branch> origin/<default>` silently returns nothing (exit 1, no error text)
   in this state — it looks like "these branches share no history," which is never actually true
   for a PR opened against that repository's own default branch.
3. `git merge <pr-branch>` / `git merge origin/<default>` in this state fails loudly with
   `fatal: refusing to merge unrelated histories` — Git's own safety check for exactly this shape
   of problem, but the message reads as if the branches are genuinely unrelated (e.g. two
   different projects), not as "you have insufficient depth," which can misdirect the diagnosis.
4. The fix is a single command: `git fetch --unshallow origin` (unshallows the WHOLE remote, not
   just one branch) restores full history depth for every ref the clone knows about, after which
   `git merge-base` returns the real common ancestor and `git merge` proceeds normally, including
   surfacing genuine content conflicts (as opposed to the artificial "unrelated histories" error).

## Key Concepts

- **Shallow clone depth is per-clone-operation, not per-branch.** A `--depth 1` initial clone and
  a later `git fetch origin pull/<N>/head:pr<N>` (which itself fetches at whatever depth is
  configured, often shallow by default when the remote's own shallow settings apply) can each
  independently truncate history at a different point, with no guarantee the two truncation
  points overlap — hence "no visible common ancestor" even between siblings on the same repo.
- **`refusing to merge unrelated histories` is Git's generic guard, not shallow-clone-specific.**
  The same message appears for genuinely separate repositories being merged together
  intentionally (with `--allow-unrelated-histories` as the real fix there). In a review-session
  context (fetching a PR of the SAME repo you just cloned), seeing this message is a strong signal
  to suspect shallow-clone truncation first, before assuming a real history split.

## Architecture / Mechanism

```bash
git clone --depth 1 https://github.com/<owner>/<repo>.git review-clone
cd review-clone
git fetch origin pull/<N>/head:pr<N>
git checkout pr<N>
git fetch origin <default-branch>          # updates origin/<default>'s ref, still shallow
git merge-base pr<N> origin/<default>      # → nothing, exit 1 — looks like no shared history
git merge origin/<default> --no-edit       # → fatal: refusing to merge unrelated histories

git fetch --unshallow origin                # full history for every ref, one command
git merge-base pr<N> origin/<default>       # → real common-ancestor SHA
git merge origin/<default> --no-edit        # → proceeds normally (clean merge or real conflicts)
```

## Implications for Jengo

- Any review-session step that needs to merge the target branch into a PR branch to resolve a
  reported `CONFLICTING`/`DIRTY` merge state (the standard "merge develop into branch, resolve,
  push, re-check mergeable" flow already documented in the review protocol) should default to a
  full clone, or run `git fetch --unshallow origin` proactively the moment a merge is about to be
  attempted on a `--depth 1` clone — don't wait for the confusing "unrelated histories" error to
  diagnose it reactively.
- Because the initial `git clone --depth 1` was chosen for review-session speed (avoiding a full
  multi-thousand-commit history download just to read a diff and run a build), unshallowing only
  at the point a merge is actually needed keeps that speed benefit for the (more common) case
  where a PR merges cleanly with no conflict at all.

## Connections to Existing Knowledge

- Distinct from, but adjacent to, the family of "don't run destructive git commands in a shared
  clone" cautions in `jengo-system-private/skills/jengo-integration.md` Phase 7 — this gotcha is
  about an ordinary, disposable, single-purpose review clone (not a shared multi-writer repo), so
  none of those cautions apply here; the risk is purely "diagnosed the wrong root cause," not data
  loss.

## Actionable Takeaways

- When `git merge-base <branchA> <branchB>` returns nothing in a freshly `--depth 1`-cloned repo,
  or `git merge` reports `fatal: refusing to merge unrelated histories` against what you know is
  the same repository's own default branch, run `git fetch --unshallow origin` first — before
  concluding anything about the branches' actual relationship.
- Prefer running the unshallow step lazily (only once a real merge is attempted), not
  unconditionally on every review clone, to keep the speed benefit of `--depth 1` for the common
  no-conflict case.
