---
title: OSR-11 optional user-owned remote - the choice lives in .git/config, never in a tracked file
source: task 4936 (board 87, Jengo Open Source Release), PR owner/jengo#6
type: discovery
date_integrated: 2026-10-09
tags: [jengo-distribution, installer, git-remote, credentials, osr, powershell]
relevance_to_jengo: any later change to the distribution installer or its tests has to respect the single-commit instance invariant and the closed file lists in the clean-env test
---

# OSR-11: optional user-owned remote

**What shipped (PR #6, branch `osr-11-user-owned-remote`, task moved to review, implementation_confidence 74):**
`installer/templates/connect-remote.ps1` is copied by the installer into every instance as `system/tools/connect-remote.ps1`. Menu: GitHub / GitLab / custom URL / local-only (default). `install.ps1` gained `-Remote`, `-RemoteUrl`, `-RemoteRepoName`; bad requests are validated with `connect-remote.ps1 -ValidateOnly` before anything is created. `tools/verify/remote-config-test.py` has 98 checks, run on PowerShell 5.1 and 7.

## The design decision that is easy to get wrong

OSR-08's validation requires **exactly one commit** in a fresh instance. The remote step runs after that commit. So the choice (provider, URL) must **not** be written into `jengo.yaml` or any tracked file - that would force a second commit and break the invariant. The remote lives only in `.git/config` (`git remote`), which is also where a credential would leak if a URL carried one. `jengo.yaml.template` only gets a comment pointing at the script.

## Credential rules, and how they were enforced
- Jengo never prompts for or handles a password/token; auth is ssh-agent, Git Credential Manager, or `gh`.
- Refused URLs: userinfo on http(s)/git (any, including token-only `https://tok@host`), ssh with `user:pw@`, secrets in the query string, `scheme::` transport helpers, leading `-`, `http://` and `git://` (unless `-AllowInsecureTransport`), other schemes. Error messages never repeat the rejected URL (the test plants a secret and asserts it is not echoed).
- Never `--force`, never overwrite an existing remote (different URL refused, same URL idempotent).
- Scripted runs: `GIT_TERMINAL_PROMPT=0` so a missing login fails fast instead of hanging; installer exits **2** when the remote step fails after a complete install (interactive runs exit 0 with a warning).
- Best-effort public-repo guard for GitHub via `gh repo view <slug> --json isPrivate -q .isPrivate` (prints `true`/`false`; exit 1 when the repo does not exist or gh is not signed in).

## Traps hit while building it
1. **Python non-raw strings eat Windows paths.** Writing `system\tools\connect-remote.ps1` inside a normal Python string (heredoc, `str.replace`) turned `\t` into a TAB - twice in one session (`jengo.yaml.template`, `docs/INSTALL.md`). The Edit tool even matched a literal tab in `old_string`. After any scripted doc edit run `grep -nP '\t'` on the touched files; build the backslash with `chr(92)` or use raw strings.
2. **`tools/compile/privacy-scan.py` flags `git@host` as an email address.** Use `@example.com` hosts in docs, comments and tests (`user@example.com:o/r.git` passes through the allow-list); never write a real-looking host after an `@`.
3. **`license-inventory.py --check` fails as soon as a new file imports a stdlib module or calls `Get-Command <cli>`** - run `--write` and commit `docs/INVENTORY.md`. A new external CLI needs adding to `EXPECTED_CLI` (done for `gh`, optional, MIT).
4. **PowerShell 5.1 + native stderr:** keep `$ErrorActionPreference = "Continue"` in scripts that call git, never redirect `2>&1` on a native command, and check `$LASTEXITCODE` instead.
5. **The distribution repo is checked out as a separate clone per task** (`<jengo-root>-dist-<task>`), not a `git worktree`; `git worktree list` in another clone will not show it. PR/merge token comes from the vault.
6. **Never `sed -i` a timestamp across the append-only event/insight files.** I fixed my own guessed `ts` with a bulk replace and it also rewrote 15 other sessions' lines that carried the same string (another session had guessed the same value). Caught in the commit diffstat (16 deletions where 1 was expected), repaired in a follow-up commit. Take the real time from `date -u` first, and only ever append your own lines.

## Cross-PR coordination
OSR-13 (PR #4) `tools/verify/clean-env-test.py` has a closed `GENERATED_FILES` set and checks "nothing but baseline + generated files". Whoever merges second must add `system/tools/connect-remote.ps1` to it (comment left on PR #4). `install.ps1` auto-merges between #4 and #6; only `AGENT_PROGRESS.md` conflicts.

## Not verified
A real push over ssh/https to GitHub or GitLab, and the real `gh repo create` (stub `gh` only, to avoid creating repositories on a real account). The task text cites "DoD 18-19", which was not readable from the orchestration host; the acceptance line was used instead.

Related: [[osr-03-4928-review-<github-org>-jengo-name-is-taken-transfer-not-trivial-verify-deliverable-on-github]]
