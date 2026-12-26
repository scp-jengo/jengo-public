---
title: A .ps1 extracted into a shared library passes on pwsh 7 and dies on Windows PowerShell 5.1 - git's informational stderr becomes a terminating error under ErrorActionPreference=Stop, AFTER the side effect already happened
source: task 723 review (<github-org>/jengo-components PR #45, scripts/ps/worktree-allocate), 2026-10-12
type: pattern
date_integrated: 2026-10-12
tags: [powershell-5.1, powershell-7, erroractionpreference, git, native-command, review, jengo-components, shared-library]
relevance_to_jengo: any reviewed PR that extracts or adds a .ps1 which calls git/nssm/msdeploy under `$ErrorActionPreference = 'Stop'` and may be launched by `powershell.exe` on Server 2022
---

# What was found
- `worktree-allocate.ps1` (genericized from jengo-system-private/tools) sets `$ErrorActionPreference = "Stop"` and calls
  `git worktree add <path> -b <branch> 2>&1`, `git checkout <base> 2>$null` and `git rev-list ... @{u} 2>$null`.
- On PowerShell 7.6 (the shell the implementer tested in) all of that is fine: native stderr is just text.
- On Windows PowerShell 5.1 (`powershell.exe`, the OS default here) any stderr line from a native command is raised as a terminating error under `Stop`,
  even for success chatter and even with `2>$null` on some commands:
  - `git worktree add` -> `[FAIL] Preparing worktree (new branch 'x')` - the worktree and branch EXIST, but the script aborts before the pool row flips to BUSY
    and before the activity log line. The user sees a "failure" with a half-done allocation and a misleading message.
  - `git checkout develop` -> `[FAIL] Switched to branch 'develop'`.
  - `git rev-list --count HEAD..@{u}` on a repo with no upstream -> `[FAIL] fatal: no upstream configured`.
- The original source script has the identical pattern, so it was effectively pwsh-7-only; the genericization inherited that without saying so.

# Fix that worked (2 lines + comment)
Set `$ErrorActionPreference = "Continue"` as the first statement INSIDE each function that shells out to git (`Test-BaseRepoState`, `New-Worktree`).
Function-scoped, restored on exit, and the script-level `Stop` still governs `throw`s and the file operations. Success is judged by `$LASTEXITCODE`
(New-Worktree already did that) or by explicit checks, never by stderr. Re-ran the whole scratch suite on both shells: identical results.

# How to catch it in review
1. For any PR that adds a `.ps1`: run the end-to-end scratch scenario with BOTH `pwsh` and `powershell.exe -NoProfile -ExecutionPolicy Bypass -File`.
   A green run on only one shell proves nothing here.
2. Grep the script for `ErrorActionPreference = "Stop"` plus a native command (`git`, `nssm`, `msdeploy`, `dotnet`) with `2>&1` or `2>$null`.
3. Include a base repo WITHOUT an upstream and one on a different branch in the scratch matrix - those are the paths that print to stderr.
4. Look for the side effect-then-abort shape: the failure message is the first stderr line, the state on disk says the command succeeded.

# Smaller things from the same review
- A `[hashtable]` parameter cannot be passed through `pwsh -File script.ps1 -RepoMap ...` (arrives as a string: "Cannot convert System.String to Hashtable").
  Test explicit-parameter scenarios by calling the script in-process (`& $script -RepoMap $map`), and keep a JSON `-ConfigPath` as the command-line route.
- `-Seat <not in pool>` creates the git worktree first and only then fails on the pool update (orphan worktree). Validate the seat row before the side effect.
- Appending a new review entry to AGENT_PROGRESS.md after a merge conflict of two pure appends: keep both blocks, main's first, then the PR's own.

# Related
- [[passwordmanager-publish-script-ps51-trap]] (msdeploy stderr under Stop)
- [[nssm-stop-on-stopped-service-throws-under-ps51-stop-breaks-redeploy-and-rollback-5217]] (nssm stderr under Stop, same root cause, service-install context)
