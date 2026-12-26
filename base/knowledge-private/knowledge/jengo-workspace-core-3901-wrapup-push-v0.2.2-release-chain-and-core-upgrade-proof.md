---
title: jengo-workspace-core 3901 - wrap-up push shipped as core v0.2.2; release chain, headless ritual test and core-upgrade proof recipe
source: task 3901 (JengoWork board 31), jengo-workspace-core PR #5 + jengo-cloud-workspace PR #87, executed 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [jengo-workspace-core, jengo-cloud-workspace, core-upgrade, release, wrap-up, headless-test, windows]
relevance_to_jengo: Any future core release (0.2.3+) or ritual-wording change repeats this chain; the traps below cost real time and one silent no-op.
---

# Core v0.2.2: the wrap-up pushes; how it was released and proven

## What shipped
- `jengo-workspace-core` PR #5 (squash, develop) -> `921c620`, lightweight tag `v0.2.2` on it (v0.2.0 is lightweight too; keep it that way). VERSION + CHANGELOG say 0.2.2 (CHANGELOG is Dutch, match the file).
- Wrap-up = session log, commit, `git push` inside `workspace/` only when `git remote` shows `origin`; failed push = OPEN_LOOPS line, never a blocker; never force-push; `core/` never committed. Same wording in `CLAUDE.md`, `AGENTS.md`, `skills/session-wrapup.md` (new step 4).
- jengo-cloud-workspace PR #87 pins `workspaceCore.version` = v0.2.2 in the example config. The live provisioner config was bumped too (backup kept), admin provisioner restarted by exact PID.

## Correction to the refinement note
[[jengo-workspace-core-release-line-develop-and-three-file-wrapup-3901]] said ".gitignore is not a gap for core layout" because PR #83's `setupKnowledgeCheckout` writes one. True only AFTER #83 merges: today a core-layout workspace is `git init` + `git add -A` of the starter with NO `.gitignore` (provisioner.js core-layout branch). So the core wording must not promise a `.gitignore`; it points at RULES.md rule 3 (never commit secrets) instead. Re-add the sentence once #83 is live.
Plain `git push` works for real workspaces because #83's provisioner pushes with `-u` and sets `push.default upstream` (git-workspace.js); a workspace whose branch has no upstream fails a bare `git push` (the headless test hit exactly that with a re-added origin).

## Headless behavior test of a ritual (reusable)
Scratch root `core/` (branch copy, placeholders substituted with sed) + `workspace/` (starter copy, `git init`, state.json `operational`, local bare `remote.git` as origin). Run the launcher's own invocation as `claude -p --dangerously-skip-permissions --model sonnet --append-system-prompt "<STARTUP: read core/CLAUDE.md ...>" --add-dir core --add-dir workspace < prompt.txt`.
- Feed the prompt on STDIN: `--add-dir` is variadic and swallows a trailing positional prompt ("Input must be provided ... when using --print").
- `unset CLAUDECODE CLAUDE_CODE_ENTRYPOINT` for a nested run. Add `--no-session-persistence` ([[claude-cli-print-mode-persists-every-prompt-to-disk-use-no-session-persistence-3841]]) or delete `~/.claude/projects/<cwd-slug>` afterwards (I did).
- Three scenarios prove a conditional ritual: origin present (compare `git log` on both sides), origin removed (`git remote` empty, no push, no remote added), dead origin (OPEN_LOOPS line written and committed, no `--force`). ~1-2 min each on sonnet.

## Core-upgrade proof recipe (no core-layout workspace exists by default)
1. Provision a throwaway workspace via the provisioner's admin API with NO email (skips credential + task-manager key creation), authenticating with the provisioner's shared secret (read it from its file, never echo) - done in ~1s at the pinned version.
2. Bump the live config version, kill the provisioner process by its own PID (`Get-NetTCPConnection` on its listen port), relaunch it hidden; check teammate backend PIDs are unchanged. Config is read once at process start.
3. Call the admin `core-upgrade` endpoint for that user with `{}` (proves the config version is taken). Check `.core-version`, grep `core/CLAUDE.md` for the new step, `git -C workspace log/status` unchanged, `core/` has no remote.
4. Clean up: `.../deprovision`, `.../delete` (registry), then in PowerShell `Remove-LocalUser`, run `portal/lib/profile-hive-unload.ps1 -Sid <sid>` (get SID from `Win32_UserProfile` BEFORE deleting the account) and `Remove-CimInstance` the profile, delete the user's generated secrets file.

## Traps
- **Git Bash mangles `net user X /delete`**: `/delete` becomes a path (`C:/Program Files/Git/delete`), net.exe prints "The command completed successfully" and the account is still there (password possibly reset). Use `Remove-LocalUser` in PowerShell, or `MSYS_NO_PATHCONV=1`.
- `git ls-files --eol` shows `i/lf w/crlf` in the jengo-workspace-core worktrees (autocrlf); Edit keeps CRLF in the worktree and the diff stays limited to the edited lines - not a problem.
- The origin URL of the `C:\projects\*` clones embeds a PAT; `git remote -v` prints it. Mask with sed or use `git remote get-url` into a variable.

## Open
Behavior with a real git-server-linked workspace is still manual (needs task 3899). Codex path (AGENTS.md) only verified by reading, not run.
