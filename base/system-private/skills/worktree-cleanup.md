# Skill: worktree-cleanup

Audits and cleans up accumulated git worktrees for a repository.

## When to use

- User asks to clean up `<repo>-*` folders under `/c/projects/`
- Periodic maintenance (worktrees pile up over time from WORKTREE-FIRST rule)
- Before a major merge sprint to reduce noise

## Protocol

### Step 1 — Inventory

```bash
ls /c/projects/ | grep <repo>
git -C /c/projects/<repo> worktree list
```

Cross-reference: folders in `ls` but absent from `worktree list` = orphaned (rm -rf safe).

### Step 2 — Triage each worktree

**For a large backlog (>20 worktrees), pre-filter before the per-branch `gh` sweep below —
it's rate-limit-sensitive and slow run cold.** `git branch --merged` badly undercounts on
squash-merge repos (a squash commit is never an ancestor of the original branch — on a real
74-worktree seo-god backlog it caught only 7). A much stronger, near-free signal: diff the
local worktree branches against the CURRENT remote branch list — a branch with no remote
counterpart usually means it was deleted on PR merge/close (GitHub's "delete branch on merge"
or a manual close), and flagged 51/74 on the same backlog for two total `git` calls:
```bash
git worktree list --porcelain | grep "^branch" | sed 's#branch refs/heads/##' > local.txt
git ls-remote --heads origin | sed 's#.*refs/heads/##' > remote.txt
comm -23 <(sort local.txt) <(sort remote.txt) | grep -v "^<default-branch>$"
```
This is a priority filter, not a verdict — every flagged candidate still needs the real
`gh pr list --head <branch> --state all` check below before removal (a branch can be deleted
without ever merging). Branches that DO still have a remote counterpart are the ones most
likely to be live/open work — check those last. See
`jengo-knowledge-private/knowledge/worktree-prune-remote-branch-diff-fast-filter-1100.md`.

For each registered worktree (excluding the base repo):

```bash
# Dirty check
git -C <path> status --short

# PR status
gh pr list --state open --head <branch>
gh pr list --state all --head <branch>

# Ahead-of-merge check (only when the most recent PR for this branch is MERGED)
gh pr view <PR#> --json mergeCommit
git -C <path> log --oneline <mergeCommit.oid>..<branch>
```

Classify as: **KEEP** (open PR) | **SAFE** (merged PR AND branch HEAD == that PR's merge commit / mergeCommit..branch is empty, OR clean+no PR ever) | **WARN** (dirty+no PR+no merged PR, OR branch has commits beyond the merged PR's mergeCommit)

**Do not classify "merged PR" as SAFE by itself.** A worktree can be `git status --short`-clean (nothing uncommitted) yet still hold genuine unshipped work if a session already made one or more commits on the branch *after* that PR merged — e.g. a follow-up round addressing new "testing failed" feedback on the same task, before it has pushed/opened the next PR. Clean-worktree + merged-PR is not sufficient evidence of "nothing left to lose" by itself; the `mergeCommit..branch` diff is the actual test. Confirmed incident 2026-07-15 (task 869e4yp46): a worktree was force-removed mid-session right after a `git merge origin/develop` commit, while its already-merged PR (#526) was the only PR the naive check would have seen — destroying no data (the branch ref itself survives in the base repo's `.git`, so `git worktree add <path> <branch>` recovers it), but interrupting the live session and forcing a worktree re-creation. See `jengo-knowledge-private/knowledge/worktree-cleanup-removes-active-session-worktree-mid-edit.md`.

### Step 3 — Remove safe worktrees

```bash
git -C /c/projects/<repo> worktree remove --force <path>
# Windows fallback if "Invalid argument":
Remove-Item -Recurse -Force "<path>"
```

### Step 4 — Handle WARN cases

Report to user: show dirty files, ask whether to discard or create a PR first.
If user says "create PR": commit changes, push, open PR, then remove worktree.

### Step 5 — Remove orphaned dirs

```bash
rm -rf /c/projects/<orphaned-dir>
```

### Step 6 — Prune git refs

```bash
git -C /c/projects/<repo> worktree prune
```

### Step 7 — Report

List what was removed, what was kept (with reason), and any WARN cases resolved.

### Own-session end-of-task cleanup — never skip triage on someone else's worktree

This full skill is for a deliberate, dedicated cleanup pass. A much narrower but more frequent
case: a single task session removing just the ONE worktree it created for itself when the task
finishes. If `git worktree remove --force` fails ("Device or resource busy" / "Invalid
argument"), the fix is to find and kill the SPECIFIC PID still holding the directory open
(`Get-CimInstance Win32_Process -Filter "Name='dotnet.exe'"` or equivalent, matched by exact
command line — never a broad image-name kill) and then `rm -rf` + `git worktree prune`.

That recovery is safe **only for the path this session itself passed to `git worktree add`.**
`git worktree list` in a shared base repo (a repo not worktree-isolated per task, e.g. one
cloned once and reused by many review sessions) shows every OTHER session's active worktree
too — it is not a personal to-do list. Never `rm -rf` a worktree directory this session did not
create, even when it looks orphaned/stray, without going through Steps 1-2 above (inventory +
triage: dirty check, PR status, process handle check) first. A stale worktree costs nothing to
leave for the next dedicated cleanup pass; a live one destroyed mid-use costs a sibling
session's uncommitted work. `git worktree prune` alone (no `rm -rf`) is always safe to run on
its own — it only clears registry entries whose directory is already gone.

Confirmed near-miss 2026-08-16, JengoWork task 396 (coachingplatform): recovering a busy
own-worktree correctly, then also `rm -rf`-ing an unrelated stray worktree (`cp-task411`, never
created by this session) spotted in the same `git worktree list` output — a different task's
status flipped at a timestamp ~8 seconds from this session's own actions, suggesting a
concurrent session was actively using it. See
`jengo-knowledge-private/knowledge/review-worktree-cleanup-must-not-touch-unowned-worktree-directories.md`.
