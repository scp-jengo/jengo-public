---
title: Copying a git worktree directory does NOT create an isolated repo — it shares the same gitdir and leaks commits/tags onto the real branch
source: task 839 (leadmanager), 2026-08-27
type: discovery
date_integrated: 2026-08-27
tags: [git, worktree, verification, concurrency, orchestration]
relevance_to_jengo: Jengo routinely wants a disposable "scratch copy" to test a script that mutates files/commits/tags (e.g. a version-bump script) without touching the real branch. Copying a worktree directory with Copy-Item/cp -r looks like exactly that — but it is NOT an isolated copy, and running git commands in it silently mutates the real repo's shared state.
---

# Copying a git worktree directory is not isolation

## Core Claims

1. A `git worktree add` checkout's `.git` entry is a **file**, not a directory — it contains a
   single line `gitdir: <main-repo>/.git/worktrees/<name>` pointing back at the main repository's
   shared object/ref database. The worktree's own working directory only holds the checked-out
   files; almost all real git state (objects, refs, tags, and — critically — which branch this
   worktree's `HEAD` points at) lives in the shared `.git` the pointer resolves to.
2. `Copy-Item -Recurse` (or `cp -r`) on a worktree directory copies that `.git` POINTER FILE
   verbatim, byte-for-byte. It does not detect that the source is a worktree and does not
   materialize an independent `.git` database at the destination.
3. Any git command run inside the resulting "scratch copy" resolves `gitdir:` to the SAME
   `<main-repo>/.git/worktrees/<name>` path as the original worktree. Commits, tag creation, and
   `HEAD` ref updates made in the copy are therefore made directly against the real worktree's
   branch and the repo's real (shared) tag namespace — not against any independent history.
4. This is silent. `git commit`/`git tag` in the scratch copy both report normal success. Nothing
   distinguishes this from a genuinely isolated clone until you check `git log`/`git tag --list`
   back in the ORIGINAL worktree and find the "test" commit/tag sitting there too.
5. The failure surfaced specifically when verifying a version-bump script (bump VERSION file +
   csproj `<Version>`, commit, `git tag vX.Y.Z`) by running it in a `Copy-Item`'d scratch directory
   to avoid dirtying the real feature branch before it was ready. The scratch run's
   `chore: bump version to v1.0.1` commit landed as the real worktree's HEAD, and `v1.0.1` appeared
   in `git tag --list` run against the ORIGINAL (non-worktree) base repo clone too — tags are
   repo-wide, so they leaked past even the worktree boundary into the base repo's own tag list.

## Key Concepts

- **Worktree `.git` file vs. `.git` directory:** a normal clone has a real `.git` directory holding
  the object database. A worktree checkout has a `.git` FILE that is just a redirect — the actual
  administrative data lives under the main repo's `.git/worktrees/<name>/`.
- **What IS isolated per worktree:** working directory contents, the index, and which ref `HEAD`
  points to (each worktree can be on a different branch simultaneously).
- **What is NOT isolated, confirmed across this doc and its siblings:** `git stash` (repo-wide ref,
  see `[[git-stash-shared-across-worktrees-cross-session-collision]]`), tags (repo-wide namespace,
  confirmed here), and — the finding unique to this doc — the entire underlying git database when
  the worktree directory itself is filesystem-copied rather than created via `git worktree add`.

## Architecture / Mechanism

Confirmed sequence this session (leadmanager, worktree `C:\projects\leadmanager-839` on branch
`feature/deploy-version-tracking-839`):
1. Edited VERSION, the API csproj, and Program.cs directly in the worktree — correct, per the
   mechanical worktree gate.
2. Wanted to verify `scripts/bump-version.ps1` end-to-end (bump, commit, tag, `git describe`
   resolving the tag) WITHOUT committing a throwaway "test bump" onto the real feature branch.
3. Ran `Copy-Item -Path C:\projects\leadmanager-839 -Destination C:\temp\leadmanager-839-scratch
   -Recurse -Force -Exclude @('bin','obj')` — reasoned this was equivalent to a disposable clone.
4. Ran `./scripts/bump-version.ps1` inside the scratch copy. It reported success: "Bumped version:
   1.0.0 -> 1.0.1", committed, tagged `v1.0.1`.
5. Deleted the scratch copy, satisfied it was disposable.
6. Went to stage the REAL intended files and found `git status` in the original worktree showed
   `git log` at `eb27e13 chore: bump version to v1.0.1` — the scratch run's commit — sitting as
   HEAD of the real branch, with the intended edits now appearing as an uncommitted diff on top of
   it. `git tag --list | grep 1.0.1` in the base repo (`C:\projects\leadmanager`, a completely
   different directory) also showed `v1.0.1`.
7. Recovery: `git tag -d v1.0.1` (run against the base repo — tags are shared, so deleting it
   there removed it everywhere) then `git reset --soft <parent-commit>` in the worktree, which
   un-committed the leaked commit while leaving the working tree (which already held the CORRECT
   final edits, since those were written after the scratch test) completely untouched. Verified
   file contents were exactly the intended 1.0.0 baseline (not the leaked 1.0.1), rebuilt clean,
   then committed properly.

## Implications for Jengo

- **Never `Copy-Item`/`cp -r` a worktree directory expecting an isolated git sandbox.** The `.git`
  file makes this fundamentally different from copying a normal repo clone.
- **A genuinely isolated scratch copy needs a REAL independent git database.** Either:
  (a) `git clone <worktree-path> <scratch-path>` — clones the worktree's checked-out state into a
  brand-new `.git` directory, fully independent; or
  (b) copy the files but explicitly delete/replace the copied `.git` pointer file and run
  `git init` if git operations in the scratch copy don't need real history; or
  (c) simplest and safest for "does this script work" verification: just don't copy at all — run
  the script for real in the worktree, inspect the result, then `git reset --soft <original-HEAD>`
  (which is always safe in a worktree holding only your own uncommitted work, per
  `[[git-reset-hard-in-worktree-destroys-own-uncommitted-edits]]`'s sibling guidance about testing
  destructive operations) if the test commit needs to be un-done afterward.
- **After ANY scratch/disposable git experiment that used a copied worktree, sanity-check the
  REAL worktree's `git log`/`git tag --list` before trusting it reflects only your intentional
  commits.** A clean `git status` in the real worktree does not rule out a leaked commit already
  sitting at HEAD — check `git log --oneline -3` specifically.
- **Tag leakage crosses even the worktree boundary into the base repo clone**, since tags are a
  repo-wide (not worktree-wide, not even copy-wide when the `.git` pointer is preserved) namespace
  — deleting a leaked tag must be done once, from any checkout sharing that gitdir, and it disappears
  everywhere, including the base repo's own `git tag --list`.

## Connections to Existing Knowledge

- `[[git-stash-shared-across-worktrees-cross-session-collision]]` — same root cause class (git
  state assumed worktree-local that is actually repo-wide), but that doc concerns two DIFFERENT
  real worktrees of the same repo colliding via the shared stash ref. This doc concerns a single
  session's own COPIED worktree turning out not to be a distinct repo at all — a self-inflicted
  variant with no other session involved, closer in spirit to
  `[[git-reset-hard-in-worktree-destroys-own-uncommitted-edits]]`'s "you are your own victim"
  framing.
- `[[git-checkout-other-ref-path-overwrites-worktree-during-diff-verification]]` — another case in
  the same family of "an action taken purely for verification/comparison purposes turns out to
  mutate real state," underscoring that verification steps deserve the same git-safety scrutiny as
  implementation steps.

## Actionable Takeaways

- Default to verifying scripts that mutate git state (commit, tag, branch) IN PLACE in the real
  worktree, then `git reset --soft` to undo if needed — do not reach for a filesystem copy as a
  faster-feeling shortcut to "isolation."
- If a true isolated copy is needed, use `git clone <worktree-path> <dest>`, never `Copy-Item`/
  `cp -r`, specifically because of the worktree `.git`-file redirect mechanism.
- Immediately after any scratch-copy git experiment (even one believed already deleted/cleaned
  up), re-check the real worktree's `git log -3` and, for anything involving tags, the base repo's
  `git tag --list` — both are cheap, and this is the only reliable tell that leakage happened.
