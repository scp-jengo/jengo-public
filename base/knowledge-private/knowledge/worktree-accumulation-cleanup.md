---
id: worktree-accumulation-cleanup
domain: worktree
---
# Worktree Accumulation & Cleanup

## Pattern

Jengo's WORKTREE-FIRST rule creates one worktree per task. Over time these pile up under `/c/projects/` as directories named `<repo>-<taskid>[-suffix>`. They are **git-tracked** — not plain folders — so `rm -rf` alone corrupts git state.

Additionally, some directories can be **orphaned**: they appear in `ls /c/projects/` but are absent from `git worktree list` because a previous `git worktree remove` deleted the git registration but left the folder (or the folder was created outside normal flow).

## Cleanup Decision Tree

```
for each seo-god-*/simple-translation-manager-* folder under /c/projects/:

  1. Is it in `git worktree list`?
     NO  → orphaned dir → rm -rf directly (no git state to corrupt)
     YES → continue

  2. Does it have uncommitted changes? (git status --short)
     YES → check step 3 before deciding
     NO  → safe to remove via git worktree remove

  3. Does its branch have an OPEN PR? (gh pr list --state open --head <branch>)
     YES → KEEP (active work in progress)
     NO  → check step 4

  4. Does its branch have a MERGED PR? (gh pr list --state all --head <branch>)
     YES → safe to remove; work is already in develop
     NO  → warn user; changes may be lost
```

## Commands

```bash
# See all registered worktrees for a repo
git worktree list

# Remove a worktree (also deletes the directory)
git worktree remove --force /c/projects/<dir>

# Windows path-too-long fallback (when git worktree remove fails with "Invalid argument")
# The git registration is already gone at this point; just nuke the dir:
Remove-Item -Recurse -Force "C:\projects\<dir>"

# Remove orphaned dirs (not in worktree list)
rm -rf /c/projects/<dir>

# Prune stale git refs (run after bulk removal)
git worktree prune
```

## Bringing Stale Branches Up To Date

When a branch is far behind develop (e.g., 194 commits) before merging:

```bash
# From inside the worktree
git merge origin/develop --no-edit
# Resolve conflicts if any, then:
git push origin <branch>
# If remote diverged (e.g., after an accidental rebase attempt):
git push origin <branch> --force-with-lease
```

### Conflict resolution heuristics
- **Blank line vs. added code** → take the added code (develop wins)
- **Feature hook in HEAD vs. absent in develop** → keep HEAD (feature is the PR's point)
- **Infrastructure registration in develop, absent in HEAD** → take develop

## Windows-Specific Gotcha

`git worktree remove` on Windows can fail with `"Invalid argument"` for long paths. The git registration is removed successfully; only the directory deletion fails. Use PowerShell `Remove-Item -Recurse -Force` as a fallback — no git state is lost at that point.
