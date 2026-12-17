---
title: Recursive removal of data on Windows can erase the tracked Data/ source folder
type: pattern
tags: [windows, git, safety, bash, case-insensitivity]
---

# A lowercase recursive remove of `data` erased the tracked `Data/` source folder

## Core claim

While preparing a throwaway git worktree, the intent was to clear an untracked runtime data directory `data/` before a fresh run. A forced recursive remove of `data` (Git Bash) instead matched the tracked C# source folder `Data/` (database contexts, seed code), because NTFS is case-insensitive by default and Git Bash follows that. `git status` showed the files as deleted. There was no error and the exit code was 0.

## Why it is dangerous

- The build had already succeeded and `dotnet run --no-build` used the compiled DLLs, so the app kept working and masked the loss.
- In a throwaway worktree `git checkout -- <paths>` recovered everything; in a worktree with uncommitted implementation work it could have destroyed unstaged changes.
- It is not limited to `data`: scratch names like `temp`, `logs`, `build`, `out`, `cache` collide with differently-cased tracked directories (`Temp/`, `Logs/`, `Build/`, ...).

## Prevention

- Run `git status --short` right after any recursive forced remove inside a worktree. Do not trust exit code 0.
- Check `git ls-files` or `ls -la` for a differently-cased sibling before removing anything.
- To reset generated runtime state, use `git clean -fdx -- <path>` on a known-untracked path. Git refuses to remove tracked paths, and it reads the index case-correctly.
