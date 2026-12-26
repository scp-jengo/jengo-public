---
title: "git stash mid-merge drops .git/MERGE_HEAD; the stash ref is shared across all worktrees of a repo"
source: "a client-platform task 869egbcc1 / PR #895, 2026-08-10"
type: discovery
date_integrated: 2026-08-10
tags: [git, worktree, merge, stash, tooling-gap, a client-platform, review-protocol]
relevance_to_jengo: "Jengo works almost exclusively out of per-task git worktrees; this is a real trap that can silently degrade a resolved 10-commit merge into an unrecorded single-parent commit, and the shared-stash-ref half applies to every concurrent multi-worktree session on this repo, not just the one that ran the stash."
---

# git stash mid-merge drops .git/MERGE_HEAD; the stash ref is shared across all worktrees of a repo

## Core Claims

1. `git stash` only captures and restores the working tree + index, diffed
   against `HEAD` — it has no concept of an in-progress merge
   (`.git/MERGE_HEAD`, `.git/MERGE_MSG`, etc). Running `git stash` while a
   conflicted merge is in progress — even AFTER every conflict has already been
   resolved and `git add`-ed — silently drops that merge-in-progress state.
2. After the drop, `git status` reports plain `modified:` files instead of
   `both modified:` / "Unmerged paths", and there is no `.git/MERGE_HEAD` file
   anymore. A subsequent `git commit` creates an ORDINARY single-parent commit
   — it does NOT record that this branch now contains the other branch's
   commits, even though the working tree content is fully correct.
3. Consequence: a service like GitHub, computing PR mergeability by comparing
   ancestry, will NOT see the target branch's tip as an ancestor of the new
   commit, and will recompute the same merge conflict from scratch on the next
   mergeability check — even though the working tree was already correctly
   resolved.
4. `.git/refs/stash` lives in the repository's common git directory, not inside
   an individual worktree's private git-dir portion. In a repo with many
   concurrent worktrees (this is Jengo's default working pattern — one worktree
   per ClickUp task), **the stash ref is shared across all of them.** A
   `git stash` / `git stash pop` in one worktree operates on the SAME stack
   every other worktree of that repo would see via `git stash list`.

## Key Concepts

- **`.git/MERGE_HEAD`**: the marker file that tells `git commit` to create a
  2-parent merge commit instead of an ordinary 1-parent commit. Only
  merge-specific commands (`git merge`, `git merge --continue`, `git merge
  --abort`) manage it. `git stash` neither reads nor preserves it.
- **Common git directory vs. worktree-private git directory**: `git worktree
  add` gives each worktree its own `HEAD`, index, and a few other per-worktree
  files, but most of `.git/` — including `refs/stash` — is shared across every
  worktree of the same repository.

## Architecture / Mechanism

```
repo/.git/                          ← common; refs/stash lives here (SHARED)
repo-worktree-A/.git → repo/.git/worktrees/A/   ← private: HEAD, index, MERGE_HEAD
repo-worktree-B/.git → repo/.git/worktrees/B/   ← private: HEAD, index, MERGE_HEAD
```

`git stash` in worktree A pushes onto the shared `refs/stash` stack and, as a
side effect of resetting the working tree to `HEAD`, worktree A's own
`MERGE_HEAD` (which was never part of what stash saves) is left behind/orphaned
by the subsequent reset-to-HEAD step stash performs internally — it isn't
carried in the stash entry, and isn't restored by `git stash pop` either.

## Recovery

If `.git/MERGE_HEAD` is already gone but the working tree is in the fully
resolved state you want (all conflicts fixed, files staged or stageable):

```bash
git add -A
TREE=$(git write-tree)
NEWCOMMIT=$(git commit-tree $TREE -p HEAD -p origin/<base-branch> -m "Merge remote-tracking branch 'origin/<base-branch>' into <branch>")
git reset --soft $NEWCOMMIT
git merge-base --is-ancestor origin/<base-branch> HEAD && echo "OK: base is now an ancestor"
```

This hand-builds the exact 2-parent merge commit `git merge --continue` would
have made, without needing `MERGE_HEAD` to still exist. Verify ancestry before
pushing.

## Implications for Jengo

- **Never run `git stash` while a merge conflict is in progress**, even after
  resolving and staging every conflict — the resolved-but-uncommitted state
  should just be left in the working tree/index until the merge commit lands.
- For a read-only "let me quickly compare against develop" check mid-merge
  (e.g. "is this error pre-existing?"), use `git diff <ref> -- <path>` or
  `git show <ref>:<path>` instead — both are genuinely non-destructive and
  don't touch the working tree or any merge state at all. (This is the same
  instinct — "I just want to look" — that the existing
  `git-checkout-other-ref-path-overwrites-worktree-during-diff-verification.md`
  gotcha warns about for `git checkout <ref> -- <path>`; `git stash` mid-merge
  is a third variant of the same "read-only comparison isn't actually
  read-only" trap.)
- Because the stash ref is shared across a repo's worktrees, avoid `git stash`
  in these multi-worktree repos generally, not just mid-merge — a concurrent
  session's own stash entry can be sitting on the same stack, and a `git stash
  pop` without first checking `git stash list` risks popping the wrong entry.

## Connections to Existing Knowledge

- Sibling trap to [[tsc-noemit-root-project-references-silent-noop-869egbcc1]]
  — found in the same session, both are "the tool silently didn't do what its
  name implies" traps.
- Extends jengo-integration.md's existing destructive-git-command warnings
  (`git reset --hard`, `git checkout <ref> -- <path>`, `git clean`) with a
  fourth case that isn't obviously destructive on its face — `git stash` reads
  as "safely set this aside," not as something that could silently corrupt
  merge bookkeeping.

## Actionable Takeaways

1. Treat `git stash` as off-limits during any conflicted-merge resolution,
   full stop — not even for a "quick, temporary" check.
2. If `MERGE_HEAD` is found missing mid-resolution, don't panic-reset — use the
   `write-tree` + `commit-tree -p HEAD -p <other>` + `reset --soft` recovery
   above to reconstruct the proper 2-parent commit from the current (correct)
   working tree.
3. Before any `git stash pop` in a repo known to have multiple active
   worktrees, run `git stash list` first and confirm the top entry is actually
   yours (matches the branch/message you expect).

## Convergent Discovery

A concurrent sibling session (task 869egbchf, same repo, same day) independently
hit a DIFFERENT variant of the same "git stash near a merge is dangerous" class
of bug on the SAME repo while resolving conflicts on a sibling homepage PR: their
`git stash` correctly REFUSED (unmerged paths still present, not yet `git add`-ed)
but a chained `git checkout origin/develop -- .` right after it didn't check
whether the stash actually succeeded, and silently overwrote several already-
resolved, already-staged files with `origin/develop`'s content. See
`a client-platform-tsc-project-references-silent-noop-plus-git-stash-mid-merge-danger.md`
for that variant's full detail and recovery (`git merge --abort` + redo, staging
each file immediately after resolving it). Both sessions also independently hit
the identical `tsc --noEmit` no-op AND the identical `data.closing.chatUrl` bug in
`HomePage.tsx` — unsurprising, since both PRs merged through the same develop
history where a third sibling PR had removed the `closing` field. Net takeaway
combining both incidents: near an in-progress merge, `git stash` is unsafe both
when it silently succeeds (this doc) and when it silently fails but a subsequent
command doesn't check for that (the sibling doc) — the safe pattern is to avoid
`git stash` near merge conflict resolution entirely, and to `git add` each file
immediately after resolving it rather than batching resolve-then-stage.

## Incident Detail

Confirmed 2026-08-10, task 869egbcc1 / PR #895 (a client-platform, homepage
photo lightbox, review round 3). Mid-merge, ran `git stash` to temporarily
check out `origin/develop`'s copy of a file and confirm a suspected TypeScript
error was pre-existing rather than introduced by the merge. The stash
succeeded and later popped cleanly (content-wise) — but `.git/MERGE_HEAD` was
gone afterward, confirmed via `ls .git/MERGE_HEAD` failing and `git status`
showing plain `modified:` instead of `both modified:`. Recovered via the
write-tree/commit-tree/reset --soft sequence above; verified
`git merge-base --is-ancestor origin/develop HEAD` returned true before
pushing, and `gh pr view` correctly showed `MERGEABLE` afterward. The repo's
shared `git stash list` at the time showed 10+ entries from unrelated
concurrent sessions' worktrees on the same repo, confirming the shared-stash
mechanism in practice.
