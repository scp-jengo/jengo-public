---
name: jengo-components-shared-worktree-base-clone-deleted-breaks-all-worktrees-682
description: jengo-components' real git repository lives in one task-ID-named directory (e.g. jengo-components-679) that every other jengo-components-<taskId> directory is a `git worktree add` link back to. That base directory looks identical to an ordinary worktree by name alone; when it gets deleted (by a cleanup pass, another session, or anything else), EVERY linked worktree breaks with "fatal: not a git repository: (NULL)" with no warning, including ones from other concurrent sessions' still-open work.
metadata:
  type: project
  task: 682
  date: 2026-09-29
---

# jengo-components: deleting the "base" worktree directory silently breaks every sibling worktree

## What happened

Mid-session (task 682, jengo-components extraction cluster), two worktrees this exact session
had created earlier the same day (`jengo-components-723`, `jengo-components-678`) both failed
with `fatal: not a git repository: (NULL)` on a plain `git status`. Their `.git` files (worktree
links are a text file, not a directory, pointing at `gitdir: <base>/.git/worktrees/<name>`) both
resolved to the same base: `<jengo-root>-components-679/.git/worktrees/...`. That base
directory — `jengo-components-679` — no longer existed on disk at all. Checking every other
`jengo-components-*` directory on the host (`jengo-components-3515`, `-3521`, `-4162`, `-687`,
`-719`, etc.) found the identical problem: all of them were `git worktree add` links back to the
SAME now-deleted `jengo-components-679` base, so all of them were simultaneously broken.

## Why this is easy to miss

Every `jengo-components-<N>` directory on this host is named after a JengoWork task ID, exactly
like an ordinary worktree — nothing in the directory name (or in `ls`) distinguishes "the one
real clone with an actual `.git` directory" from "a worktree link whose `.git` is a one-line text
file pointing elsewhere." A cleanup pass (or a session finishing task 679's own work and treating
its own worktree as safe to remove, per the existing rule in
[[review-worktree-cleanup-must-not-touch-unowned-worktree-directories]]) has no visual signal
that THIS particular directory is load-bearing for every other worktree of the same repo, not
just its own task's work. Deleting it doesn't error at delete time either — `git worktree list`
run from the base itself would have shown every linked worktree, but nothing forces that check
before an `rm -rf`.

## The blast radius

Every jengo-components worktree on the host breaks at once, including ones belonging to OTHER
concurrent sessions with real uncommitted or unpushed work in them — this is strictly worse than
the single-worktree deletion risk the existing knowledge doc covers, because one deletion takes
out an unbounded number of unrelated sessions' working directories simultaneously, not just the
one directory that was (wrongly) targeted.

## Recovery used here (no data lost, but also nothing recoverable)

For THIS session's own two affected worktrees (723, 678), both already had their work fully
committed AND pushed to GitHub (PRs #45, #46) before the base was deleted — so nothing was lost,
the local directories were simply unusable garbage afterward. Recovery was just: don't try to fix
the broken worktree, do a plain `git clone` into a brand-new directory for the current task (682)
instead of reusing the git-worktree-linked-to-a-shared-base pattern, and leave the orphaned
directories alone (they cost nothing left in place; deleting them yourself risks the exact
same mistake in reverse if another concurrent worktree happens to link to whichever one you pick
next as "the real one").

## Actionable takeaways

- Before deleting ANY `jengo-components-<taskId>` (or any git-worktree-repo's) directory as part
  of "my own task's cleanup," run `git worktree list` from inside it FIRST. If it lists MULTIPLE
  worktrees (not just itself), this directory or one of its siblings is the shared base — do not
  delete the base under any circumstances, and don't delete a sibling either without confirming
  via the same ownership checks [[review-worktree-cleanup-must-not-touch-unowned-worktree-directories]]
  already established.
- If a worktree you need is found broken (`fatal: not a git repository: (NULL)`), don't try to
  repair it in place — the base is gone, there is nothing to point a `.git` link back at. Fastest
  safe recovery: a plain `git clone` into a fresh directory for your own task. Do not attempt to
  `git worktree add` from any of the other now-equally-broken sibling directories.
- Consider this a structural argument for jengo-components (and any other repo using the shared
  git-worktree-add pattern rather than one full clone per task) to prefer full clones per task
  instead — a full clone has no shared single point of failure, at the cost of more disk space
  per task. Not changed here (out of scope for a components-extraction task), but worth raising
  if this recurs.

## Connections

- [[review-worktree-cleanup-must-not-touch-unowned-worktree-directories]] — the narrower, already
  documented risk (deleting a single unowned worktree); this doc is the "the directory you delete
  can itself be the shared base other worktrees depend on" variant, a strictly larger blast
  radius.
- [[jengo-components-extraction-cluster-hard-predecessor-676]] — the wider extraction cluster this
  session's task (682) belongs to; several siblings' worktrees were among the ones found broken.
