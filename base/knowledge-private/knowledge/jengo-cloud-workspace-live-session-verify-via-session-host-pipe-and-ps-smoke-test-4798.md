---
title: Verifying a JCW per-user session live (pipe-driven prompt) and testing a PowerShell smoke check against fake servers
source: task 4798 (jengo-cloud-workspace PR #95), 2026-10-03
type: tool
date_integrated: 2026-10-03
tags: [jengo-cloud-workspace, verification, session-host, powershell, smoke-check, false-green]
relevance_to_jengo: any task that must prove a JCW session starts and answers, or adds/changes an ops smoke check
---

# Live session verification + smoke-check regression test (JCW 4798)

## Core Claims

1. **`workspace-cli.js` can start/list/stop sessions but has no way to type into one.** To prove "a session starts AND answers", start via `POST /api/sessions` on the per-user backend (<ip-address>:<port>, NO_AUTH loopback, the session runs as that backend's Windows user), then connect to the session-host named pipe `\\.\pipe\jengo-workspace-session-<id>` and send `session-protocol` frames: `writeFrame(sock, TYPES.DATA, text)` then a separate DATA frame `"\r"`; incoming DATA frames are the pty output. Read the output BEFORE stopping: `DELETE /api/sessions/<id>` removes the `.log` file under `C:\Users\<u>\.jengo-workspace\sessions\`.
2. **Backends of kind `jengo` start in `~\jengo` (trust pre-accepted); kind `claude` starts in the bare user profile and shows Claude Code's folder-trust prompt with "No, exit" as the default.** Enter alone closes Claude. State lives in `~/.claude.json` `projects["C:/Users/<u>"].hasTrustDialogAccepted`. Use `jengo` kind for an automated "does it answer" probe; do not flip another user's trust flag from an agent.
3. **A Claude reply of "You've hit your weekly limit" proves session start + prompt acceptance + Claude Code round trip, but not a model answer.** the owner (m.dejong) and a team member are both Claude Max 20x and both hit it (resets 2026-10-06 18:00 Europe/Berlin). Do not use a teammate's personal Pro account (a team member, a team member) as a quota workaround.
4. **A PowerShell smoke check must be regression-tested against fake servers, not just eyeballed on live.** `portal/test/watchdog-smoke.test.js` runs the real `watchdog-workspace.ps1 -SmokeOnly -PortalDir <tmp> -BaseUrl http://<ip-address>:<port>/workspace` against two `http.createServer` fakes (backend `/api/providers`, public `GET /workspace/` 302 + `POST /workspace/mcp` 401). Windows PowerShell 5.1 returns a JSON array from `ConvertFrom-Json` as ONE nested `Object[]`, so `-not $_.installed` over `[true,false]` reads "all installed" (false-green). Fix: unwrap with `ForEach-Object { $_ }` and test `-ne $true`. Mutation-check it: reverting the unwrap makes 2 of 5 tests fail.
5. The live `-SmokeOnly` run is read-only (no restart, no log write) and exits 1 on a FAIL, so it is safe to run from any session before a demo.

## Implications for Jengo

- When a task says "start a session and expect a reply", the evidence is the pty output, captured before stop, plus the fact which Claude account answered; say plainly when the answer is a quota notice.
- A smoke check that can only be seen green on live is unproven: build the failing case with fakes and mutate the check once.
- JengoWork lane path was needed again (todo to review is rejected; busy, then a comment AFTER the busy move, then review with `implementation_confidence`): see [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]. This TODO prompt did not mention it.

## Connections

- [[jengo-cloud-workspace-4798-connected-but-failing-claude-installed-false-all-backends]] (cause, fix, status)
- [[jengo-cloud-workspace-stale-manual-deploy-outage-4471]] (manual deploy to C:\jengo-portal)
