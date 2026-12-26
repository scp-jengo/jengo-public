---
title: TaskManager 5523 - the build agent now syncs the /mcp sidecar (PR #443), but only main is deployed so it is not live until the next release; plus a no-Node live-MCP check and a scratch-board recipe
source: JengoWork task 5523 (board 3), TESTING dispatch 2026-10-16
type: pattern
date_integrated: 2026-10-16
tags: [taskmanager, mcp-server, build-agent, deploy, testing-lane, verification, scratch-fixture]
relevance_to_jengo: supersedes the central claim of the 4435 sidecar note ("the build agent never deploys mcp-server/") and gives every future testing-lane agent a Node-free way to prove a live /mcp change plus a clean place to create throwaway tasks.
---

# 5523: sidecar sync is in the pipeline code, not yet in the running pipeline

## Core claims
1. **Superseded fact.** Before PR #443 (squash 5d53c3a, merged to `develop` 2026-10-16) the hourly build agent never touched the `/mcp` Node sidecar, so every MCP schema change needed a manual `_deploy_mcp.py` (see [[taskmanager-mcp-sidecar-deploy-and-live-verify-4435]]). Now `scripts/server/build-agent.py` runs `_deploy_mcp.py` after a verified deploy: non-fatal, recorded as `mcpSidecar` in `build-status.json`, retried on the next no-change run, opt-out `TASKMANAGER_SKIP_MCP_SIDECAR=1`, own bounded runner (`run_bounded_step`, because `run_step`'s timeout is not enforced). `_deploy_mcp.py` now exits 1 unless NSSM says running AND `/health` answers ok.
2. **Merged is not live.** The build agent deploys `main`. At test time `C:\buildagents\taskmanager` was on main `51f10c3` with zero `mcpSidecar` occurrences, and the PR sits only on `develop`. The first real unattended sync happens on the hourly run after the next develop -> main release (see [[taskmanager-release-runbook-develop-to-main-plus-buildagent-ssh-maxstartups-redeploy-3757]]). A tester can prove the code (17/17 tests, py_compile, read-only `--check`) but not the end-to-end behaviour; that stays a human check on `build-status.json`.
3. **The user-visible bug (quoted_cost missing on /mcp) was already fixed by a manual sidecar deploy** before the pipeline work: live `update_task` schema has `quoted_cost`; develop registers 94 tools and live serves the same 94 (name-level drift probe, regex over `mcp-server/*.js` vs live `tools/list`).

## Recipe A - prove a live /mcp change with plain Python (no node_modules)
The 4435 note says a Node SDK client inside `mcp-server/` is the only way. Not true: `POST <internal-url>` with `Authorization: Bearer tm_...`, `Content-Type: application/json`, **`Accept: application/json, text/event-stream`** (needs both), body `initialize` (protocolVersion 2025-03-26), then `notifications/initialized`, then `tools/list` / `tools/call`. Reply is JSON or SSE `data:` lines; read the `Mcp-Session-Id` header and send it back. About 40 lines of `urllib`. Trap: I printed `json.dumps(out)[:4000]` and piped it into `json.loads`, which died on "Invalid control character" and looked like a server fault; never truncate before parsing.

## Recipe B - scratch task without polluting a monitored board
`create_board` (new boards come up "AGI monitored: no", so nothing dispatches) -> `create_task` (code boards start it in "prioritization backlog") -> `update_task {quoted_cost: 42.5}` -> independent REST `GET /api/v2/task/{id}` shows `quoted_cost 42.5, quote_status valid, quote_version 1`; re-quote 60 -> v2; -5 is refused by the schema ("expected number to be >=0"). Clean up with `archive_board {board_id, confirm:true}` (nothing deleted, `unarchive_board` reverses, permanent delete is deliberately not in MCP). Residue: one archived board with one task.

## Recipe C - live read-only `--check` with the develop script, secrets untouched
Load `_deploy_mcp.py` via `importlib`, point `module.SECRETS_FILE` at the build agent's existing secrets file, call `check_mode()`: returns True (exit 0 equivalent) with the service running and `{"status":"ok","mode":"http"}`. The secrets file is read in place by the script, never copied or printed. nssm prints UTF-16, so the status shows as `S E R V I C E _ R U N N I N G`; `service_healthy()` strips that.

## Routing note
All three upstream confidences were present but `implementation_confidence` was 78 (< 80), so even a perfect pass could not go to acceptance; test_confidence was set to 62 because done-when 3 was only checkable at stub/read-only level. Task left in testing with one comment.

## Connections
- [[taskmanager-mcp-sidecar-deploy-and-live-verify-4435]] (now carries an update pointer to this note)
- [[taskmanager-mcp-http-caller-key-asynclocalstorage-4282-dup-of-4196]] (why the caller key is forwarded as a Bearer tm_ key)
- [[taskmanager-4083-mcp-task-fields-stacked-pr-autoclose-replacement-number-throwaway-api-smoke]] (older throwaway-API approach for MCP changes)
