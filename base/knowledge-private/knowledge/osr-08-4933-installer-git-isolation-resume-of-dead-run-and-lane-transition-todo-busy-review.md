# OSR-08 (task 4933): installer hardening - git isolation, resume of a dead run, lane transition via busy

Repo: owner/jengo (private, trunk-only: `main`, no `develop`). PR #8, worktree `<jengo-root>-dist-4933`
(a `git worktree` of `<jengo-root>-distribution-4927`, which is the base clone for the OSR series).

## What the task really was
v0 of `installer/install.ps1` was already on main and verified (5 Oct). The remaining value was robustness on a
stranger's machine. Three reproducible defects, all caused by the installer inheriting the INSTALLING USER's git setup:
- global gitignore with `logs/` -> `knowledge/logs/reflection.log.md` silently missing from the first commit, install
  still reports success (validation only counted commits);
- global `commit.gpgsign` or a rejecting global pre-commit hook -> install aborts, half-built folder remains, and the
  installer refuses a non-empty folder so a retry is blocked;
- PS 5.1 under `$ErrorActionPreference = "Stop"` turns ANY native stderr line into a terminating NativeCommandError.

Pattern that fixed all three: one `Invoke-Git` wrapper (relaxes the preference around the native call, returns
Code+Text), a fixed `-c core.excludesFile= -c commit.gpgsign=false` set on every instance-repo call, `--no-verify` on
the commit, validation that checks `git status --porcelain` is empty (catches ignored files), and a rollback that only
deletes what this run created (armed AFTER the non-empty-folder refusal; keeps a pre-existing empty folder).
Regression test = `tools/verify/installer-robustness-test.py` (108 checks, PS 5.1 + PS 7; 23 of 82 fail on old main).

## Resuming a dead run (second occurrence of the 4b pattern)
The earlier run (`run-5a85d1f70ebc`) had finished code, tests, docs, AGENT_PROGRESS entry and pushed, then died before
`gh pr ready`, the ClickUp comment and the status move. The only trace on the task was a "Started: draft PR #8" comment.
What worked: `git worktree list` + `git status -sb` showed a clean tree equal to origin; re-ran the test myself (73 s),
did one hand install, compared `check-docs` against main (same 2 failures = not this PR), then only finished the
paperwork. Do not redo or "improve" finished work; re-verify and ship it.

## Traps hit this session
1. **Lane transition**: `PUT status=review` from `todo` on board 87 returns a body `{"err":"transition from 'todo' to
   'review' is not in the allowed transitions configured for this lane"}` (no HTTP error). Fix: `PUT busy`, post the
   comment, then `PUT review`. The `implementation_confidence` sent in the rejected PUT DID persist (78) - the score
   is saved even when the status part is refused. Always read `err` and re-GET.
2. **Bash eats backslashes**: `powershell ... -InstallDir C:\\temp\\x` from the Bash tool arrived as `C:tempx`, a
   drive-relative path, and the installer happily created the instance INSIDE the worktree (cwd of drive C:). Use the
   PowerShell tool (or forward slashes / single quotes) for Windows paths. Same family as
   `bash-tool-windows-backslash-path-mangled-as-python-argv-task2216.md`. Side finding: an instance nested inside the
   distribution worktree still gets its own `.git` (1 commit) - the isolation holds.
3. `gh pr edit` can fail with the classic PAT lacking read:org; `gh api -X PATCH repos/<o>/<r>/pulls/N -F body=@file`
   works, and `gh pr ready N` still worked with the vault PAT.

## Still open (owners)
PS 5.1 UTF-8 mojibake in generated files = task 5200; docs reconciliation after PRs #6/#7 = task 5201; PRs #6, #7 and
5200 also edit `installer/install.ps1`, expect conflicts. Not verified anywhere: a real Claude Code launch and a host
with no PowerShell 7.

Related: [[osr-07-4932-generic-tooling-extraction-hooks-off-by-default-live-checked-claude-code-hooks]],
[[osr-11-4936-optional-remote-lives-in-git-config-not-tracked-files-single-commit-invariant]],
[[documentation-acceptance-claim-by-claim-rerun-plus-fresh-reader-agent-and-vendor-cli-flag-drift-osr-14-4939]].
