---
title: Shared C:/Temp base clone deleted mid-session orphans a worktree's .git pointer
source: JengoWork task 653 (jengo-desktop D4, PolicyEngine escalation-flow fix), 2026-08-23
type: pattern
date_integrated: 2026-08-23
tags: [git-worktree, shared-host, c-temp, orchestration-host, concurrency]
relevance_to_jengo: this orchestration host runs many concurrent agent sessions that all read/write C:/Temp as a shared scratch area; a worktree's git plumbing can be silently destroyed mid-session by unrelated cleanup
---

# Shared C:/Temp base clone deleted mid-session orphans a worktree's .git pointer

## Core Claims
1. `git worktree add <path> <branch>` creates a linked worktree whose `.git` file is just a
   pointer (`gitdir: <base-repo>/.git/worktrees/<name>`) — all real git plumbing (refs, objects,
   worktree admin dir) lives in the BASE clone, not in the worktree directory itself.
2. On this host, `C:/Temp` is used as a general scratch area by many concurrent orchestration
   sessions (and possibly scheduled housekeeping). A base clone placed there for convenience
   (e.g. `C:/Temp/jengo-desktop-review`, made because the repo had no existing checkout under
   `C:/projects`) can be deleted in its entirety by something else on the host mid-session, with
   zero warning.
3. When that happens, every worktree created from that base clone instantly breaks: any `git`
   command inside the worktree fails with `fatal: not a git repository: (NULL)`, even though the
   worktree directory and its working-tree FILES (including uncommitted edits) are completely
   intact on disk — only the `.git` plumbing pointer target is gone.
4. This is recoverable with zero data loss: the working-tree files are untouched, so a fresh
   clone + `git worktree add` + reapplying the (already-made, already-verified) edits restores
   full git functionality. Nothing needs to be re-diagnosed, only re-committed.

## Key Concepts
- **Linked worktree fragility**: a worktree is only as durable as its base clone's `.git`
  directory. Two directories that look independent on disk (`C:/projects/repo-taskid` vs
  `C:/Temp/repo-review`) are actually a single point of failure.
- **Shared scratch volatility**: `C:/Temp` is NOT append-only/durable the way `/tmp/` staleness
  warnings elsewhere assume — it can also be actively deleted-from, not just polluted with stale
  files from a previous session.

## Implications for Jengo
- When a repo has no pre-existing checkout under `C:/projects/<repo>` and a base clone must be
  made to seed a `git worktree add`, prefer a path OUTSIDE the general `C:/Temp` scratch sprawl —
  or accept the risk and be ready to recover cheaply per the recipe below.
- If any git command in a worktree suddenly reports `fatal: not a git repository: (NULL)`
  mid-session, do NOT assume corruption or panic-recreate everything from scratch. First:
  1. `cat <worktree>/.git` to read the `gitdir:` pointer target.
  2. Check whether that base-clone path still exists.
  3. If gone: your worktree's actual FILES (including uncommitted edits) are still on disk —
     confirm with a plain file read/grep before doing anything destructive.
  4. Re-clone the repo fresh to a new base-clone path, `git worktree add <same-worktree-path>
     <same-branch>` (this will fail with "already exists" — `rm -rf` the orphaned worktree dir
     FIRST, but only after step 3 confirmed you've captured the edit content).
  5. Reapply the captured edits (Read the file content you saved before the rm, Write/Edit it
     back into the freshly-created worktree) and continue normally — build, verify, commit, push.
- No data was ever at risk in the confirmed occurrence (edits existed only in the working tree,
  never in an uncommitted git object) — this is a mechanical, not epistemic, gap.

## Connections to Existing Knowledge
- Distinct from `write-tool-tmp-vs-bash-tmp-divergence.md` (MSYS `/tmp/` path-mangling — that's
  about wrong-path reads returning stale/different data, not deletion) and from
  `shared-repo-append-races-concurrent-full-file-rewrite.md` (concurrent truncation of a tracked
  log file inside a shared meta-repo clone) — this is specifically about a whole base-clone
  DIRECTORY vanishing out from under a linked worktree on a shared scratch volume.

## Actionable Takeaways
- Treat `C:/Temp/<anything>` used as a git base clone as ephemeral — don't be surprised if it's
  gone, and don't lose time diagnosing "corruption" before checking whether the base clone
  directory itself still exists.
- Prefer seeding worktrees from a base clone under a repo-stable location when one already
  exists (e.g. reuse `C:/projects/<repo>-<other-task-id>`'s underlying clone rather than making a
  fresh throwaway one in `C:/Temp`), only falling back to `C:/Temp` when no stable base exists at
  all.
