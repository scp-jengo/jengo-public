---
title: git add/commit with an explicit multi-path pathspec aborts entirely if one path is invalid
source: task 555 (SEO God, brand-vs-link authority risk check, PR #679 round 4 fix)
type: discovery
date_integrated: 2026-08-22
tags: [git, pathspec, shared-repo-safety, staging, gotcha]
relevance_to_jengo: jengo-integration.md's own Phase 7 (and this same file's shared-repo-safety
  guidance) repeatedly mandates staging and committing with an explicit multi-path pathspec
  ("git add path/to/file1 path/to/file2", "git commit -- path/to/file1 path/to/file2") as the
  fix for concurrent-session index/commit contamination in shared clones. That exact pattern has
  a silent failure mode this session hit directly.
---

# git add / git commit with a multi-path pathspec is all-or-nothing

## Core Claims

1. `git add -A -- <path1> <path2> <path3> ...` (or the plain `git add <path1> <path2> ...` form)
   validates every listed pathspec BEFORE staging anything. If any single path in the list does
   not currently exist in the working tree, the entire command aborts with
   `fatal: pathspec '<path>' did not match any files` — and **none** of the other, valid paths in
   that same invocation get staged either, not even the ones that matched fine.
2. This is easy to miss because the error message names only the one bad path, which reads like
   "that one path failed, the rest presumably went through" — the opposite of what actually
   happened.
3. The most common way to hit this in this codebase's own workflow: a file was already removed
   via a separate `git rm <path>` call (common when swapping a stub implementation for a real
   one — the stub's `.cs` file no longer exists in the working tree), and then a later `git add`
   call lists that same now-nonexistent path alongside several genuinely-modified files, intending
   to stage "everything for this fix" in one shot. The `git rm` already staged the deletion
   correctly; the subsequent multi-path `git add` fails outright because that path is no longer a
   real file to add.

## Key Relations

- `git add -A -- <paths>` != N independent single-path `git add` calls. It is validated and
  applied as one atomic pathspec resolution; one bad entry poisons the whole call.
- This directly undermines the "stage only the exact paths you changed" safety pattern this very
  system's own protocols recommend (see `jengo-system-private`'s shared-repo git-safety guidance,
  and `jengo-integration.md` Phase 7's repeated warnings against `git add -A` bare) — that pattern
  assumes listing several paths together is safe/atomic when it succeeds, but doesn't warn that
  a stale/removed path in the same list causes total silent non-staging for everyone else in the
  list too.

## Architecture / Mechanism

Git resolves the full pathspec argument list against the current working tree + index state as a
single operation before touching the index at all. This is standard git behavior (not
Windows/MSYS-specific), but it collides badly with any workflow that:
- performs a `git rm` (or otherwise deletes a file) as one step, then
- performs a broader `git add -- <files including the deleted one>` as a later, separate step
  intending to "pick up everything relevant to this change" in one command.

## Implications for Jengo

Any session doing a mixed add-modify-delete commit (very common for a "replace stub with real
implementation" fix — new file added, old file `git rm`'d, several files edited) must NOT rely on
a single `git add -A -- <all touched paths>` call to pick up everything. Either:
- Stage the deletion separately (already done via `git rm`, which stages it immediately — no
  further `git add` needed for that path), and
- Stage the remaining new/modified paths in a SEPARATE `git add` call that does not re-list any
  already-`git rm`'d path, or
- If genuinely unsure, `git add -A` with no pathspec at all handles this fine (it operates on the
  whole working tree, no path-existence validation to fail) — but that reintroduces the exact
  cross-session-contamination risk this multi-path pattern exists to avoid in shared/non-worktree
  repos. In a per-task worktree repo (the normal case for feature work) `git add -A` with no
  pathspec is safe and simplest; the multi-path form is specifically for the shared-clone repos
  (`jengo-knowledge-private`, `jengo-system-private`, `jengo-identity-private`,
  `jengo-registry-machine`) where `-A` bare is forbidden.

**Verification habit that catches this even if it happens:** always `git show --stat HEAD`
immediately after any commit intended to bundle several files, and cross-check the file list
against what you actually intended to include. A commit that's missing a file you know you
changed (especially the file that makes the fix actually WORK, not just adds a new unused class)
is the tell. This is how the gap was caught in this session — the first commit for task 555's
fix only showed 3 files (`BrandSignalStrengthProvider.cs` new, `UnavailableBrandStrengthProvider.cs`
deleted, the new test file) when the actual fix also required editing `Program.cs`'s DI
registration and `IBrandStrengthProvider.cs`'s doc comment — both silently left unstaged by the
failed `git add -A --` call, caught only by re-running `git status --short` after the commit.

## Connections to Existing Knowledge

- [[review-stub-provider-hard-dependency-not-swapped-after-predecessor-merges-555]] — the review
  finding that created the fix session where this gotcha was hit; that doc covers the "stub never
  swapped after predecessor merges" pattern itself, this doc covers a mechanical git pitfall
  encountered while executing the fix for it.
- Relates to (but is distinct from) the git-add-vs-git-commit staged-index race documented inline
  in `jengo-integration.md` Phase 7 ("`git add <exact-path>` does not make `git commit` safe by
  itself") — that one is about a concurrent session's OWN staging landing in your commit; this one
  is about your OWN multi-path add call failing to stage anything at all when one path is stale.

## Actionable Takeaways

- Never assume a multi-path `git add`/`git add -A --` call partially succeeded just because it
  printed only one error line naming one bad path — treat that error as "nothing in this
  invocation was staged" and re-run `git status --short` to confirm before committing.
- When a fix involves both deleting a file (`git rm`) and staging several other new/changed
  files, do the `git rm` and the subsequent broad `git add` as clearly separate concerns, and
  don't relist the already-`git rm`'d path in the later `git add` call.
- Always sanity-check `git show --stat HEAD` right after any multi-file commit for a fix that
  should have touched N specific files — a lower-than-expected file count is a hard signal to
  investigate before pushing.

## Confirmed again (2026-09-16, task 3544, jengomail PR #36)

Identical shape, different repo: `git rm WIP_PLAN.md` (the bootstrap draft-PR stub) staged its
deletion, then a later `git add frontend/src/App.css frontend/src/i18n/en.ts
frontend/src/i18n/nl.ts frontend/src/views/MailView.tsx WIP_PLAN.md` — re-listing the already-`rm`'d
path alongside the 4 real changed files — printed `fatal: pathspec 'WIP_PLAN.md' did not match any
files` and staged nothing. The `git commit` immediately after it silently produced a real, valid
commit containing only the `WIP_PLAN.md` deletion (`1 file changed, 12 deletions(-)`) and it got
pushed before the mistake was caught by `git show --stat HEAD` per the takeaway above — this task's
entire CSS/TSX responsive-UI fix would have been marked "ready for review" as an apparently-real PR
containing no actual fix, had that check been skipped. Recovered by staging the 4 real files alone
(without `WIP_PLAN.md`) and creating a second, separate commit with the actual changes — no
`--amend`, per this project's own commit hygiene rule, so the PR ended up with two small commits
(file removal, then the real fix) instead of one clean one, which is a fine trade for not silently
shipping an empty diff.
