---
title: Reviewing "does not touch workspace-map.json" - a live runtime file the PR diff cannot vouch for; attribute its mtime to a process by matching service-log timestamps (and read the TZ abbreviation right)
source: task 4798 round 2 review (jengo-cloud-workspace PR #96, merged 78e7c0e), 2026-10-04
type: pattern
date_integrated: 2026-10-04
tags: [review, jengo-cloud-workspace, live-state, mtime, provisioner, timezone, mcp, verification]
relevance_to_jengo: a "how to review" line that forbids touching a live file outside the repo (workspace-map.json, ACLs, start scripts) cannot be checked from the PR diff; the file's mtime plus the owning service's own log can attribute a change to a process within minutes, and a wrong timezone offset turns a harmless change into a false alarm
---

# Reviewing a constraint on live files the diff cannot see (4798 / PR #96)

## Situation

Task 4798's "How to review" says: do not weaken per-user isolation, do not touch `workspace-map.json` or the start-backend scripts. Those files live in `C:\jengo-portal` (a manual-deploy target outside the repo). The PR diff (6 files) obviously does not contain them, but that proves nothing about the **live** copies, and the implementer's session also changed live state (registered a ChatGPT key in `mcp-clients.json`, copied the smoke-check script). During review the live `workspace-map.json` showed an mtime of today, inside the task's active window.

## What resolved it in minutes

1. **Match the mtime to the owning service's own log, to the millisecond.** `workspace-map.json` mtime `11:57:03.437Z` equalled the provisioner log line `2026-10-04T11:57:03.437Z [provisioner] ...` (the JengoWorkspaceProvisioner service restarting and re-saving the map on startup; the 13:57:05 local watchdog line "port down -> started" is the same event). That is ~35 minutes before the implementer's round-2 "Started" comment (12:31Z), so the change was the provisioner's, not the task's. Contents were also checked: only the entries the router needs, nothing task-specific added.
2. **Cross-check the agent's own writes the same way.** `mcp-clients.json` mtime 14:35:40 local matched the implementer's commit window (commits 14:31 and 14:36 +02:00) and the watchdog log: the 14:07 run said "mcp-clients.json missing", the 15:07 run said "gate not set" - the unattended SYSTEM watchdog saw the registration land between them.
3. **Verify a registered secret without printing it.** Hash the raw key from the vault credential and test membership against the registry's sha256 keys: `True`. Never echo the key; only ids and match booleans.

## Timezone trap that nearly made this a false alarm

Git Bash `date` printed `WEDT` ("W. Europe Daylight Time"). That is **UTC+2** (Berlin summer time), not UTC+1. Reading it as +1 put the `mcp-clients.json` mtime an hour AFTER the implementer finished, which looked like an unexplained third-party write. Fix: anchor the offset on a known event (the PR commit timestamps are ISO `+02:00`, the Jengo comment epochs convert to `Z`) before comparing a local `ls --time-style=full-iso` against UTC log lines.

## Public connector round trip - minimal and safe

`handleMcpRequest()` does `resolveClient(Authorization)` (401 if the key is unknown) then `lookup(client.email)` in `workspace-map.json` (404 `no workspace provisioned` if missing) BEFORE reading the JSON body. So `initialize` + `tools/list` with the registered key returning **200** already proves the identity resolves (the 404 gap the PR closes) without calling any tool, and certainly not a DANGEROUS_TOOLS one (`start_codex_session`, `send_instruction`, `create_workspace`, `start_session`, `send_message`). Observed: no key 401, wrong key 401, right key 200 + 16 tools.

## Edge-case matrix for a PowerShell check script

`watchdog-workspace.ps1` takes `-PortalDir`, so a scratch directory with fixture files drives the real script on Windows PowerShell 5.1 (no code edits). Nine fixtures against the connector check: quoted `set "VAR=..."` OK; key via `set VAULT__APIKEY=` OK; custom `JENGO_VAULT_KEY_FILE` OK; empty `vault.key` -> WARN; `{}` / only `_comment` registry -> WARN; empty map -> WARN. Two cosmetic quirks, both in the safe (WARN) direction: an `@set VAR=...` line is treated as unset, and a MISSING map file reports "no such user" while only a MALFORMED map reports "unreadable" (`@(...)` of a missing file is an empty array, not `$null`). Not blockers for a WARN-level check.

## Mutation check reproduced independently

Replace `if ($unmapped.Count -gt 0) {` with `if ($false) {` -> exactly the "email without workspace" test fails (8 pass / 1 fail). Same for `if (-not $hasVaultKey) {`. Restore with `git checkout -- <file>` in the detached review worktree.

## Open items left to humans (not code)

Approval gate still off (needs a router vault key scoped to a small gate-only project + `JENGO_MCP_APPROVAL_VAULT` + router restart), no real Claude reply before the weekly limit resets Oct 6 18:00 Berlin, no phone or ChatGPT-side tool call. Task 4799 stays blocked until the owner confirms.

## Connections

- [[jengo-cloud-workspace-chatgpt-connector-three-prereqs-identity-email-and-router-vault-key-4798]] (the implementer's note for the same round)
- [[jengo-cloud-workspace-live-session-verify-via-session-host-pipe-and-ps-smoke-test-4798]]
- [[review-shared-test-server-stale-deploy-live-verify-false-negative-869egkd8q]] (same family: check what the live thing is actually running before judging)
