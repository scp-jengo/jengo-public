---
name: shared-repo-git-add-specific-paths-still-sweeps-preexisting-staged-files
description: In jengo's shared (non-worktree) repos, `git add <your-files>` followed by a bare `git commit -m` still commits ANY file a concurrent session already staged before you ran `git add` - specific-path add is not enough protection by itself
metadata:
  type: project
---

The existing hard rule ("NEVER `git add -A` in shared repos like jengo-identity-private/
jengo-system-private/jengo-knowledge-private/jengo-world-private/jengo-registry-machine -
a concurrent session's stray file will ride along") is necessary but not sufficient.

`git commit -m "..."` with no pathspec commits the ENTIRE INDEX, not just the files your own
`git add` call just touched. If a concurrent session in the same shared clone had already run
its own `git add` on different files (staged but not yet committed) before your `git add
<your-3-files>` + `git commit -m "..."` ran, those already-staged files ride along into YOUR
commit too - even though you never touched them and your `git add` command listed only your
own paths. `git status --short` right before committing would have shown them as already `A`
(staged) rather than untracked/modified, which is the tell, but easy to miss in a busy status
listing with 40+ unrelated modified/untracked entries (this repo's normal steady-state, since
every concurrent orchestration session writes to it).

Confirmed 2026-09-09, task 1449 (SEO God review-platform draft review): ran
`git add logs/reflection.log.md logs/session-counter.txt events/session.jsonl` then
`git commit -m "reflection + session event: task 1449 ..."` - the resulting commit
(ec3d6018) also included `events/clickhub-coder.jsonl` (3 new lines, task 3058's own
clickhub-coder started/pr_opened/completed events) and a brand-new knowledge doc file
(`a client-collection-page-cta-dedupe-...-3058.md`), both already staged by a different,
concurrently-running clickhub-coder session before this session's `git add` ran. No content
was lost or corrupted - the swept-in files were complete and correct - but they landed under
this session's unrelated commit message/attribution instead of their own.

**Why:** `git add <paths>` only adds those paths to whatever is already in the index; it does
not scope a subsequent `git commit` to just those paths. The index is a single shared file per
clone (`.git/index`), so two concurrent sessions writing to the same non-worktree clone are
mutating the same staging area.

**How to apply:** in any shared (non-worktree-isolated) jengo repo, prefer
`git commit -m "..." -- <path1> <path2> <path3>` (pathspec ON THE COMMIT ITSELF) over
`git add <paths>` + bare `git commit -m "..."` - the trailing pathspec scopes the commit to
exactly those paths regardless of what else is sitting staged in the shared index. If you
already ran the unscoped form and discover extra files in the resulting commit via
`git show --stat HEAD`: do not force-push or rewrite history to fix the attribution - if the
swept-in content is complete, correct, and belongs to real work (not a half-written file), it
already landed safely; splitting it out after the fact via `git reset`/rebase risks colliding
with the other session's own in-flight work on that same clone. Just verify with
`git show HEAD:<path>` that nothing is truncated or corrupted, and use the pathspec-on-commit
form going forward.

See [[jengo-identity-repos-shared-across-concurrent-sessions]] for the base rule this refines.
