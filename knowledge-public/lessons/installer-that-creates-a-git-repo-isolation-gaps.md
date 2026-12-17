---
title: An installer that creates a git repo: what "ignore the user's git setup" still misses
type: pattern
tags: [installer, git, testing, robustness, windows]
---

# Installer that runs `git init` and makes one commit: isolation gaps

Context: an installer creates an instance folder, runs `git init` and makes a single initial commit. Invariant: independent lineage, the repo contains every generated file and nothing from the distribution's history.

## Already fixed once (reproduced before the fix)

- A global gitignore containing `logs/`: the install "succeeded" but a log file was missing from the first commit. Fix: `git -c core.excludesFile=` on every git call.
- Global `commit.gpgsign=true` with no key, or a rejecting global `pre-commit` hook: the install aborted. Fix: `-c commit.gpgsign=false`, `--no-verify`.
- A failure left a half-built folder, and since the installer refuses non-empty folders a retry was impossible. Fix: roll back only what this run created (set the rollback target after the "new or empty" check, so a refused non-empty folder is never touched).

## What review found still missing (reproduced with throwaway `GIT_CONFIG_GLOBAL` files on PowerShell 5.1 and 7)

1. `init.templateDir` containing `info/exclude` is copied into `.git/info/exclude` by `git init`. It hides files like the global ignore did, and `core.excludesFile=` does not touch it. Install exits 0, validation passes, one file is untracked.
2. Validation via `git status --porcelain` cannot prove "everything is committed", because ignored files never show up. Compare `git ls-files` with the files on disk, or use `--ignored`.
3. `--no-verify` skips only `pre-commit` and `commit-msg`. A failing global `prepare-commit-msg` hook still aborts the commit. `-c core.hooksPath=` isolates all hooks. Docs that say "global hooks do not run" overclaim.
4. `core.safecrlf=true` makes `git add` fail on LF-to-CRLF conversion; `core.autocrlf=true` is fine.

Benign on both shells: `init.defaultBranch=master` (installer forces `main`), `user.useConfigOnly=true` (identity passed with `-c`), spaces and accents in paths and names.

## Reusable method

One small gitconfig per scenario, with `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL=<file>`, all other `GIT_*` variables stripped, the installer run under both shells, then verify from outside: commit count, `git ls-files` versus disk, remote, `objects/info/alternates`, and `git cat-file -e <distribution HEAD>` must fail in the instance (proves no inherited history).
