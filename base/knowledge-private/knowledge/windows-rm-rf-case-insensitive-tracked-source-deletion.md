---
title: "`rm -rf data` on Windows silently deletes the tracked `Data/` source folder (case-insensitive filesystem)"
source: JengoWork task 406 (coachingplatform review), session self-caught near-miss
type: pattern
date_integrated: 2026-08-16
tags: [windows, git, worktree, safety, bash, case-insensitivity]
relevance_to_jengo: operational hazard — any lowercase `rm -rf <name>` in a Bash tool call on this host can hit an unrelated same-named-but-differently-cased tracked directory
---

# `rm -rf data` deleted the tracked `Data/` C# source folder, not the runtime data dir

## Core claim

While setting up a throwaway git worktree to isolate and test one commit
(`coachingplatform-406-review`), the intent was to clear a stale runtime SQLite data directory
before a fresh `dotnet run` (`backend/Coach.Api/data/` — untracked, generated at runtime). The
command `rm -rf data` (run from `backend/Coach.Api/`) instead matched **`Data/`** — the tracked
C# source folder containing `AdminDbContext.cs`, `CoachDbContext.cs`, `Seed.cs` — because Windows'
default filesystem (NTFS) is case-insensitive by default, and Git Bash's `rm` respects that. `git
status` afterward showed all three files as deleted (`D`). No error, no warning — the command
exited 0.

## Why this is dangerous

- The build had already succeeded via `dotnet build` **before** the deletion, and the subsequent
  `dotnet run --no-build` used the already-compiled DLLs, so the app kept running fine — masking
  the deletion for a while. Anyone who later ran `dotnet build` again (or trusted `git status`
  showing a large diff) would have hit a hard-to-explain build failure or an inexplicably large
  destructive-looking diff.
- Because this was a throwaway worktree, `git checkout -- <paths>` recovered it instantly with
  zero real loss — but the exact same command in a worktree holding uncommitted implementation
  work (mid-task-406-implementation, say) would have destroyed unstaged source changes with no
  recovery path beyond editor undo history / memory.
- This is NOT limited to `data`/`Data` — any lowercase directory name chosen for a scratch/runtime
  purpose (`temp`, `logs`, `build`, `out`, `cache`) risks colliding with a differently-cased
  tracked source directory (`Temp/`, `Logs/`, `Build/`, `Out/`, `Cache/`) elsewhere in a repo,
  silently, on this host.

## Detection / prevention

- Before any `rm -rf <name>` inside a git worktree, run `git status --short` immediately after
  (not just trust exit code 0) — a real accidental deletion shows up as `D` entries for tracked
  paths that have nothing to do with the intended target.
- Prefer more specific paths over short generic names: `rm -rf backend/Coach.Api/data` collides
  just as easily as bare `data` if a same-cased `Data/` exists nearby, so specificity alone
  doesn't fully protect — the safer pattern is to check `git ls-files` or `ls -la` for a
  differently-cased sibling BEFORE deleting, or use `git clean -fdx -- <path>` scoped to a
  known-untracked path (git's own tracked/untracked distinction is case-sensitive-correct
  regardless of the underlying filesystem, since it reads the index, not just calls readdir).
- When the goal is "reset generated runtime state before a fresh run," `git clean -fdx` (or a
  scoped `git clean -fdx -- <path>`) is strictly safer than `rm -rf` in any git worktree, because
  git will refuse to remove a path it tracks.

## Resolution used (task 406)

Caught via `git status --short` immediately after starting the throwaway worktree's dev server
(noticed `Data/` source files missing while trying to `grep` them). Recovered with
`git checkout -- backend/Coach.Api/Data/AdminDbContext.cs backend/Coach.Api/Data/CoachDbContext.cs
backend/Coach.Api/Data/Seed.cs` — zero content loss since nothing had been intentionally edited
there. The worktree was discarded (`git worktree remove --force`) at the end of the session
regardless, so no residual risk carried forward.

## Connections
- [[context-state-bypassed-by-direct-storage-write-406]]
- [[feedback-worktree-allocation-must-precede-any-file-edit]]
