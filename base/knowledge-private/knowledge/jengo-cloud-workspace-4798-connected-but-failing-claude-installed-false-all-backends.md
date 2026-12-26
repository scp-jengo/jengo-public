---
title: JCW "connected but not working" (4798) - every backend reports claude installed=false
source: task 4798 (backlog refinement), live checks 2026-10-03
type: discovery
date_integrated: 2026-10-03
tags: [jengo-cloud-workspace, provider-detection, path, diagnosis]
---

# JCW 4798: connected but failing

- Live state 2026-10-03: router (7690), IAM (5200) and all 14 per-user backends up; watchdog restarted them after the 2026-10-02 12:08 crash reboot (Kernel-Power 41 occurs about daily, backends are down ~4 min each time). The outage was not a plain "down".
- Every backend log says `[provider] claude: installed=false - authenticated=true`. `isInstalled()` (packages/browser-auth/providers.js, identical to develop) resolves `claude.cmd` via the process PATH; the only npm dir on the machine PATH is the Administrator profile's, which per-user accounts likely cannot read, and per-user npm dirs (e.g. C:\Users\<user>\AppData\Roaming\npm, which holds claude.cmd) are not on the user PATH. UNCONFIRMED hypothesis: the portal shows "connected" (credentials exist) while sessions cannot spawn claude.
- the owner's workspace is info@ -> m.dejong:7704 (task JengoWorkspaceBackendthe owner is Disabled, replaced).
- The ChatGPT connector was never activated, see [[jengo-cloud-workspace-team-session-4799-chatgpt-connector-never-activated-nathan-no-workspace]].
- Related: [[jengo-cloud-workspace-stale-manual-deploy-outage-4471]].
- Reuse: for any "JCW broken" report check, in order: listening ports vs workspace-map, backend log `[provider]` lines, process owner, /workspace/ 302 and /workspace/mcp 401, mcp-clients.json.

## Update 2026-10-03 (implementation, PR #95 <github-org>/jengo-cloud-workspace, task in review)

- Hypothesis CONFIRMED: `server.js` only added `%APPDATA%\npm` / `.local\bin` to the `SHELL_ENV` copy used for session spawn, never to `process.env`, which is what `providers.isInstalled()` reads. Fix = `portal/lib/tool-path.js` (`applyUserToolDirs(process.env)` before `SHELL_ENV = {...process.env}`); only the running user's own dirs, appended, idempotent, no NTFS change. Live after restart: all 13 backends `installed=true` (claude 2.1.288).
- Three separate things were stacked, only the first is a code bug: (1) detection PATH, (2) `claude`-kind session in an untrusted folder (`C:\Users\<u>`, `~/.claude.json` `projects[...].hasTrustDialogAccepted=false`) opens the trust prompt with "No, exit" preselected, `jengo` kind roots in `~\jengo` which is pre-trusted, (3) the owner's (m.dejong) and a team member's Claude Max account answer "You've hit your weekly limit - resets Oct 6, 6pm (Europe/Berlin)": the most likely reason the 2 Oct demo actually failed, and not fixable in code. A genuine model reply cannot be proven before that reset.
- Smoke check lives in `portal/watchdog-workspace.ps1` (5-min SYSTEM watchdog): port, installed, portal-302, mcp-401, connector (WARN). Logs `SMOKE FAIL|WARN|OK` to `C:\jengo-portal\watchdog.log`, state in `smoke-status.json`; `-SmokeOnly` = read-only, exit 1 on FAIL (run before a demo). The production run already caught a not-yet-restarted backend (`installed:plane-e2e` 05:12 FAIL, 05:17 recovered).
- ChatGPT connector activation (key in `mcp-clients.json`, `JENGO_MCP_APPROVAL_VAULT=`, router restart) was deliberately left as a human step: secret handoff + live multi-user router restart. See [[jengo-cloud-workspace-live-session-verify-via-session-host-pipe-and-ps-smoke-test-4798]] for how it was verified.
