# Installer that creates a git repo: what "ignore the user's git setup" still misses (task 4933, OSR-08)

Context: `installer/install.ps1` of the Jengo distribution (owner/jengo, PR #8, merged ae39ffe on 2026-10-13) creates an
instance folder, runs `git init` and makes ONE commit "Initial Jengo installation". Hard invariant: independent lineage, the
instance repo must contain every generated file and nothing from the distribution's history.

## What PR #8 fixed (reproduced on main before)
- Global gitignore with `logs/`: install "succeeded" but `knowledge/logs/reflection.log.md` was not in the first commit.
  Fix: `git -c core.excludesFile=` on every git call against the instance.
- Global `commit.gpgsign=true` with no key, global rejecting `pre-commit` hook: install aborted. Fix: `-c commit.gpgsign=false`, `--no-verify`.
- Failure left a half-built folder and the installer refuses non-empty folders, so a retry was impossible. Fix: roll back only what this run created
  (rollback target is set AFTER the "new or empty" check, so a refused non-empty folder is never touched).

## What review found it still misses (all reproduced with `GIT_CONFIG_GLOBAL` files, PS 5.1 and PS 7)
1. `init.templateDir` containing `info/exclude` is copied into `.git/info/exclude` by `git init`. It hides files exactly like the global
   gitignore did, and `-c core.excludesFile=` does not touch it. Install exits 0, validation passes, one file is untracked.
2. The validation used `git status --porcelain`. Ignored files never show up there, so "everything is committed" cannot be proven that way.
   Correct check: compare `git ls-files` with the files on disk (excluding `.git/`), or `git status --porcelain --ignored`.
3. `git commit --no-verify` skips ONLY `pre-commit` and `commit-msg`. A global `prepare-commit-msg` hook that exits non-zero still aborts the commit
   (clean `INSTALL FAILED` with the hook's text, but docs that say "global commit hooks do not run" overclaim). `-c core.hooksPath=` would isolate all hooks.
4. `core.safecrlf=true` makes `git add` fail ("LF would be replaced by CRLF"); `core.autocrlf=true` (the Git for Windows default) is fine.

Checked and benign on both shells: `init.defaultBranch=master` (installer forces `main`), `user.useConfigOnly=true` (identity is passed with `-c`),
spaces and accents in path and owner name (author and `jengo.yaml` keep the exact text).

## Reusable method
Probe harness = one small gitconfig per scenario, `GIT_CONFIG_NOSYSTEM=1` + `GIT_CONFIG_GLOBAL=<file>`, strip all other `GIT_*` env vars, run the
installer under `powershell.exe` and `pwsh.exe`, then verify from OUTSIDE: commit count, `git ls-files` vs disk, remote, `objects/info/alternates`,
`git cat-file -e <distribution HEAD>` must FAIL in the instance (proves no inherited history). The PR's own `tools/verify/installer-robustness-test.py`
already does the first half; add the missing scenarios there when the hardening follow-up is built.

## Related
- PRs #6, #7, #9, #10, #11 of the same repo conflict with #8 only in `AGENT_PROGRESS.md` and docs, never in `installer/install.ps1`.
- Task 5200 (PS 5.1 UTF-8 mojibake in generated files) is separate: with a non-ASCII OWNER name both shells wrote correct UTF-8 in my probe.
- GitHub auth on this host for owner repos: vault PAT (see memory `gh-merge-owner-repos-needs-vault-pat...`).
