---
title: jengo-mcp "deploy" tasks — merged-to-main is not deployed; live build dir carries real uncommitted WIP; therealm DNS outage misread as server-down
date: 2026-09-19
task: JengoWork task 3166 (jengo-mcp PR #3 deploy), follow-up task 3759 filed
category: ops-pattern
status: active
---

## What happened

Task 3166 asked to "merge and deploy PR #3" (<github-org>/jengo-mcp infra hardening: loopback
bind, restricted AllowedHosts, FivePrincipleEnforce flag). PR #3 and its stated dependency PR #4
were both already MERGED to `main` on GitHub since 2026-09-10 — the code side was already done,
nine days before this dispatch.

"Merged" turned out to be nowhere near "deployed":

- This orchestration host **is** <dev-host> (<dev-server-ip> — see
  [[dev-server-ip-is-localhost]]). Its running `JengoVPSMCPServer` service
  (`C:/Services/JengoVPS/JengoVPS.dll`) was built **2026-06-12** — three months stale, missing
  not just PR #3/#4 but ~30 other merged commits (OAuth 2.1, IAM federation, etc). Its live
  `appsettings.json` still has `Urls: http://<ip-address>:5100`, `AllowedHosts: "*"`, no
  `FivePrincipleEnforce` key at all — none of the hardening is live.
- The real build/deploy source on this box is **`C:/jengo/jengo-mcp`** (not `<jengo-root>-mcp`,
  which is an empty clone with no checkout — see gotcha below). It was 31 commits behind
  `origin/main` and, critically, had **real uncommitted work sitting directly in the working
  tree**: an OAuth `password` grant type in `TokenEndpoint.cs`, a new untracked
  `ConnectorEndpoint.cs`, a route change in `RequireAuthMiddleware.cs`, and a `Program.cs` wire-up
  for it — none of this exists on GitHub anywhere. A naive `git pull`/checkout to bring in the
  hardening would have silently required reconciling with (or worse, risked clobbering) that WIP.
- Rebuilding and restarting a live, security-relevant service is exactly what the orchestration
  identity's own Hard Rule 6 gates ("never rebuild/redeploy without explicit user permission").
  The task prompt's own PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE CHECK applies here too. Routed to
  `needs input` instead of doing the rebuild myself.

## Gotcha: two same-named checkouts, only one is live

`<jengo-root>-mcp` (the "normal" per-repo location this orchestration host usually uses) is
an **empty** clone for this repo — `git status` reports "No commits yet", HEAD unborn. The actual
deploy source is `C:/jengo/jengo-mcp` (note: different parent, `C:/jengo/` not `C:/projects/`).
Don't trust the conventional path for this repo specifically — `find /c -maxdepth 3 -iname
"*jengovps*"` is what actually surfaced it (matching the compiled binary name, not the repo name).
The registry (`jengo-registry-machine/services-registry.json`, `jengo-vps-mcp-*` entries) lists
`repository: <jengo-root>/jengo-mcp` — also stale/wrong for this host; the live path is the
`C:/jengo/jengo-mcp` one confirmed by the actually-running service's binary timestamps matching
files there.

## Gotcha: a "server unreachable" symptom can be a DNS problem, not a server problem

While checking the production side (<prod-host>, <server-ip> — also referenced
this session as a failed "claude.ai Production Server" MCP connector, 502/connect error), `curl`
to the hostname failed outright (exit, not even an HTTP status). The instinctive read is "server
down." It wasn't:

- All of ports 80/443/3389/22 on <server-ip> were **open**.
- `curl -H "Host: <prod-host>" https://<server-ip>/ -k` returned a normal IIS
  301 redirect to `/jengo/` — the box and site are fully healthy.
- `nslookup <prod-host>` against **both** <ip-address> and <ip-address> (not just this host's
  own resolver) returned NXDOMAIN. The DNS A record is genuinely gone from the zone, globally —
  not a local resolver cache issue. `<dev-host>` (same domain) resolves fine for
  comparison.

Diagnostic order that would have wasted time in the wrong direction: don't jump to "service
crashed, go SSH in and check logs" on a bare connection failure — first confirm DNS resolves
(`nslookup <host> <ip-address>`), and if not, test the IP directly with a `Host:` header before
assuming anything about the app/service itself. Filed as its own task (3759) rather than folded
into the deploy task, since it's a distinct fix (a Cloudflare DNS record — token in the vault) requiring its own human call (was therealm intentionally being retired, or is this
an accidental record loss?) — shared external DNS infra changes aren't something to restore
unilaterally even though the fix itself is technically cheap and reversible.

## Reusable takeaway

For any "merge and deploy" task on jengo-mcp (or likely other repos with the same "manual local
rebuild on the target box" deploy model, no CI/CD pipeline): treat "merged" and "deployed" as two
separate, independently-verifiable facts. Check the merge via `gh pr view --json state,mergedAt`;
check the deploy via the *actual running binary's* build timestamp and live config values on the
target host, never by inference from the PR being merged. If the deploy step requires a rebuild
in a directory that already carries uncommitted changes, treat that as a red flag requiring human
sign-off before touching anything — the changes may be real in-progress work with no PR or commit
anywhere to protect them.

## Connections

[[dev-server-ip-is-localhost]]
[[maendeleo-meeting-502-two-webconfigs-and-unregistered-service]] — same host, same "502/unreachable
looks like an app crash but isn't" failure shape (there: nothing listening behind ARR; here: DNS
record gone). Both point at the same lesson: verify the actual failure layer (DNS / TCP listener /
app) before assuming which one broke.

## Update 2026-09-24 - the premise expired: a "go ahead" can arrive after a sibling already deployed

the owner answered the needs-input with "go ahead" four days later. By then the deploy was already
done: sibling task 3165 (PR #4 deploy) had built `main` from its own worktree (branch
`build/3165-deploy`, later PR #5 rate-limiter fix) and deployed to maendeleo on 2026-09-19 ~21:57
local. `main` already contained PR #3, so the loopback bind, restricted `AllowedHosts` and the
`FivePrincipleEnforce` code all went live with it. The NSSM service `JengoVPSMCPServer` now runs
`C:\jengo\jengo-mcp\JengoVPS.exe` (the service was restarted 2026-09-23).

Do NOT rebuild on a go-ahead without re-checking live state first. Cheap proof of "already
deployed", all read-only, ~2 minutes:
1. runtime `appsettings.json` values (`Urls`, `AllowedHosts`, `Policy:FivePrincipleEnforce`);
2. `netstat -ano | grep :5100` shows `<ip-address>` not `<ip-address>`;
3. search the deployed DLL for the feature's strings **as UTF-16** - .NET string literals live in
   the `#US` heap, so `"Policy:FivePrincipleEnforce".encode("utf-16-le") in dll_bytes` is True while
   the ASCII search is False (a naive ASCII grep gives a false "not deployed");
4. process `StartTime` is later than the DLL mtime (running the new binary, not a stale one);
5. behavior: wrong `Host` header -> 400, allowed host -> 200, unauthenticated `/mcp` -> 401, and with
   the API key `tools/list` + one harmless tool call succeed with enforcement off.

Other findings:
- The live folder's own git state is misleading: its `origin/main` ref was frozen at 2026-06-17 and
  its HEAD `a6baa3f` "31 commits behind", because real deploys are built elsewhere and copied in.
  `git status` there shows a stale base plus the WIP, not what is running. The embedded PAT in its
  `origin` URL is dead (`Invalid username or token`); fetch/push over the `github.com-<github-org>` SSH
  alias instead.
- The running build comes from `main`, so the WIP `/connector/oauth/*` endpoint is NOT served
  (401 on `/connector/oauth/authorize`). Whether it was live before 09-19 is unknown.
- WIP preservation done without touching the live folder's git state: worktree of the base repo
  from the WIP's true base commit (`a6baa3f`), copy the 6 files over unmodified, secret-scan, commit,
  push to `wip/live-folder-oauth-password-grant-connector-3166`. Snapshot only, no PR - it predates
  PRs #3/#4/#5 and its OAuth `password` grant needs a security review before anyone adopts it.
  Never commit the untracked `cert.pem`/`key.pem` that sit in the same folder.
- therealm was left untouched: task 3759 (DNS record) was set to `obsolete` by a human, and a deploy
  to <server-ip> was outside what the go-ahead named.
