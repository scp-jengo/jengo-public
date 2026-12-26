---
title: Adopting a timed-out session's uncommitted worktree - settle liveness from the agent registry, checkpoint-push first, then verify instead of trusting
source: JengoWork task 5804 (IAM board 44), owner/iam-system PR #207, TODO dispatch 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [orchestration, worktree, timeout, wip-adoption, agent-registry, iam-system, verification]
relevance_to_jengo: Agent sessions have a fixed 30-minute ceiling. A big task (here a plugin, 35 files, a 157-test suite) regularly dies before its first commit, and the next dispatch lands on a dirty worktree minutes later with the same ceiling.
---

# Adopting a timed-out session's uncommitted worktree (task 5804)

## Core claims
1. The "is the diff growing?" check (several full `git status` reads over minutes) is the slow way to tell a live sibling from a dead predecessor. The coordinator already knows: `GET http://localhost:8199/api/agents` lists every agent with `state`, `spawnedAt`, `completedAt`, `errorMessage`, `currentWork`. On 5804 it showed the predecessor `agent-bea2f1` as `Failed`, `errorMessage: "Timed out after 30 minutes"`, `completedAt` 14 s before this session was spawned, and the newest file mtime 1 minute before that. That settles it in one call. Still do one `git status --short` mtime check as a cross-check (mtimes older than `completedAt` = dead).
2. The predecessor had written everything and committed nothing (35 files: token validator, bypass, CLI, role mapper, seeder, 27 .NET tests, a 157-test PHPUnit suite, zip script, install guide). The successor has the same 30-minute ceiling, so the first action after liveness is settled is `git add -A <the task's dirs>` + checkpoint commit + `git push` to the PR branch, before any verification. Losing the tree a second time would cost another full session.
3. Adopt, do not trust: re-run build + both test suites yourself, then read the security-critical files against the review's numbered findings. A predecessor's own "all six items fixed" comment is a plan, not evidence (it was posted at the start of the round, before any code existed).
4. `PkceMethodsTests` (2 failing in IAM.API.Tests) are standalone `ServiceCollection` OpenIddict-options tests that never touch `Program.cs`; they fail identically on untouched develop (AGENT_PROGRESS entries of tasks 5158/5155 say so too). Reading the test body is a cheaper A/B than building a clean develop worktree. This closes the open question left in [[wordpress-oidc-sso-plugin-review-callback-trust-gaps-stub-harness-5804]].

## Sequence that worked (about 5 minutes to a pushed, verified branch)
1. Task GET + comments; `git worktree list` showed `iam-system-5804` already on the PR branch.
2. `/api/agents` -> predecessor `Failed/Timed out`; file mtimes all older than its `completedAt`.
3. Worktree self-report POST, `git add` the task's dirs (the `.gitignore` already excluded `vendor/`, `dist/`), checkpoint commit, push.
4. `dotnet build`, `dotnet test --filter WordPressSso`, `composer test`; full IAM.API.Tests in the background.
5. Read validator, login flow, settings defaults, CLI, seeder; compare with each review item; list PHPUnit test names to make sure the PR body only claims what a test covers.
6. Zip build + listing, PR body rewrite, PR comment mapping the six findings to the fixes, zip attached to the JengoWork task (`POST /api/items/{id}/attachments`, response carries the sha256 to compare).

## Gate notes seen on this board (44, IAM)
- `todo -> review` returns 403 "transition ... not in the allowed transitions configured for this lane": hop `busy` first, then post a comment after entering `busy`, then `review` (same as the board 74/75 pattern in [[jengowork-agent-review-move-needs-busy-hop-comment-and-manually-linked-pr-evidence-gate-3833]]).
- `completion_evidence` gate (422, `evidence_unverifiable`) can answer "GitHub could not be reached... retry shortly" - a transient on the server's side, not a missing PR. One retry about a minute later passed; the PR title carried `[5804]`.
- In Git Bash, `python C:\path\vault-api.py` loses the backslashes and the "key" you capture is Python's error text (140 chars, looks plausible); the API then answers `302` to the OIDC login. Use forward slashes (see [[bash-tool-windows-backslash-path-mangled-as-python-argv-task2216]]); check the key length is the expected one before trusting any 302/HTML reply.

## Implications for Jengo
- A WIP-adoption prompt rule could say "query /api/agents before the repeated-diff liveness protocol" - not changed here (harness change needs its own experiment entry).
- A task whose first session died after 30 minutes with zero commits is itself a signal to slice the task or to commit early; the checkpoint commit rule belongs in the implementer's first 15 minutes.

## Connections
- [[wordpress-oidc-sso-plugin-review-callback-trust-gaps-stub-harness-5804]] (the review this round answered)
- [[jengo-agi-5694-fixed-30min-agent-timeout-kill-path-discards-log-progress-aware-watchdog-refined]] (why the ceiling kills uncommitted work)
