# jengo-desktop: shared base-worktree clone sits on `main`, which lags `develop` by whole features

**Repo**: jengo-desktop (`C:/Temp/jengo-desktop-base`)

The shared base clone used to seed new worktrees for this repo has its own HEAD checked out
to `main`. `main` is not the trunk this project actually develops against — every task's
technical notes say "branch off develop", and `develop` is materially ahead: as of 2026-08-25,
`git diff --stat main origin/develop` showed 22 changed files including three whole source
files (`ConsentGrant.cs`, `EnvironmentManifest.cs`, `PolicyEngine.cs`) that exist only on
`develop`.

**Failure mode this causes**: a file-existence check run against the base clone's checked-out
HEAD (`grep`/`ls`/`Read` without first `git fetch` + explicitly targeting `origin/develop`)
can come back "file does not exist" for files a task description names as already present and
due for modification — reading as a task/reality mismatch when it is actually a stale-branch
artifact. Confirmed on task 658: three of the six files the task listed as needing a
constructor change were invisible on `main`, only real reason being `main` predates the D4/D5
self-configuring-node work merged to `develop`.

**Fix**: for this repo specifically, always resolve file-existence / content questions against
`origin/develop` (`git show origin/develop:<path>`, or check out a worktree from
`origin/develop` directly and read there) — never trust the base clone's own working-tree HEAD.
This is a general worktree-hygiene point (see [[iam-system-no-main-branch-develop-is-trunk]]-style
issues elsewhere) but the specific gotcha here is the inverse: `main` exists and looks like a
normal default branch, it's just stale, so there's no obvious signal (like a missing branch)
to prompt double-checking which branch is actually current.

**How to apply**: when investigating jengo-desktop before allocating a worktree, `git fetch`
the base clone and diff/read against `origin/develop`, not the clone's current branch.
