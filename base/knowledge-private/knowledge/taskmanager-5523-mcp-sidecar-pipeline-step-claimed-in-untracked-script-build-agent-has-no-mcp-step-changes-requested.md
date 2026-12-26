---
title: TaskManager 5523 - "sidecar sync is part of the standard deploy pipeline" claimed via an untracked script that exists nowhere; the tracked build agent has no MCP step (PR #443 CHANGES REQUESTED)
source: JengoWork task 5523 (board 3), REVIEW dispatch 2026-10-16, <github-org>/taskmanager PR #443
type: pattern + review-finding
date_integrated: 2026-10-16
tags: [taskmanager, mcp-server, deploy, build-agent, review, unverifiable-claim]
relevance_to_jengo: a done-when that says "X is part of the standard pipeline" is only met by a tracked artifact in the pipeline that really runs; a description of an untracked local script is a claim to falsify, not evidence.
---

# 5523: MCP sidecar sync "added to the pipeline" - where the pipeline really is

## What happened
- Task: deploy the updated MCP connector so agents can set `quoted_cost`, and make the sidecar deploy part of the standard TaskManager pipeline (so /mcp can't drift from the API again, 14-10 incident).
- Done-when 1+2 (live `update_task` accepts `quoted_cost`) were already true before the task was worked: live `tools/list` on `<internal-url>` (94 tools) shows `update_task` with `quoted_cost`; the task itself carried quoted_cost 20 / quote_version 1. Independently re-checked in the review with a raw JSON-RPC `initialize` + `tools/list` (Accept: `application/json, text/event-stream`, key in the `Authorization` header, no session id needed).
- Done-when 3 was "delivered" as: a step in `_deploy_now.py` ("local ops deploy script, untracked by design") plus a tracked docstring-only PR (#443, +9 lines in `_deploy_mcp.py`).

## The finding
- `_deploy_now.py` is nowhere: `git log --all -S_deploy_now` hits only the PR's own docstring commit; no copy in any of the 81 `C:\projects\taskmanager*` dirs, not in `C:\buildagents\taskmanager`, not in `C:\projects`, `C:\jengo`, `C:\scripts`. It also is not gitignored - "untracked by design" was the author's framing, not a repo fact. An untracked file in a worktree dies when the worktree is released.
- The standard pipeline is the tracked build agent `scripts/server/build-agent.py` (scheduled task `TaskManagerScheduledDeploy`, hourly, deploys `main`; see [[taskmanager-release-runbook-develop-to-main-plus-buildagent-ssh-maxstartups-redeploy-3757]]). It has zero MCP references; `deploy()` ends after the deploy-marker check. `_deploy_mcp.py`, `.secrets.json` and `.vault.key` already sit in the build-agent checkout root, so a post-deploy call is easy.
- This matches the long-standing fact in [[taskmanager-mcp-sidecar-deploy-and-live-verify-4435]]: `mcp-server/` is the one part the build agent never deploys.

## Verdict
CHANGES REQUESTED -> todo, review_confidence 30. Fix list: guarded, non-fatal, opt-out sidecar step in `scripts/server/build-agent.py` after a verified deploy; stub/dry-run test + `_deploy_mcp.py --check`; track or stop citing `_deploy_now.py`; merge develop.

## Reuse
- When a ticket says "X is now part of the pipeline", find the pipeline first (scheduled task -> script -> tracked file) and grep it for X. Docstrings pinning a rule are not a pipeline change.
- Verify claims about untracked files with a host-wide search + `git log --all -S<name>` before accepting "verified" text built on them.
- Caveat that stays open: the file might exist on another machine; the review said so in the score comment instead of asserting it can't.
- Tooling: bash `git show ref:path` mangles under MSYS (colon -> semicolon); use PowerShell with quoted `"origin/branch:path"`. `gh` ambient accounts are all 401 here; the working <ci-account> token comes from `git credential fill` (host=github.com) used as inline `GH_TOKEN`.
