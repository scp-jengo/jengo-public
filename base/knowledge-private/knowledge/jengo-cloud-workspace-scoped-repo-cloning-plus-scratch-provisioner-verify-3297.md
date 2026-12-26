---
title: jengo-cloud-workspace — responsibility-scoped repo cloning; verifying a real-Windows-account provisioner without touching live accounts
source: JengoWork task 3297 (Lango board 64, cross-repo premise — actually about jengo-cloud-workspace), PR #51
type: pattern
date_integrated: 2026-09-16
tags: [jengo-cloud-workspace, provisioner, git, credential-scoping, headless-verification, scratch-instance]
relevance_to_jengo: reusable security pattern (command-scoped git credential) plus a reusable
  verification technique for any future TODO/review session touching a provisioner-style service
  whose normal code path creates real OS accounts/state on this shared orchestration host
---

# jengo-cloud-workspace: scoped repo cloning + scratch-provisioner verification

## Core Claims

1. **`-c http.extraHeader=AUTHORIZATION: basic <base64>` passed on the `git clone` command line
   is command-scoped, not persisted.** Unlike embedding a token in the remote URL
   (`https://[email removed]/...`, which lands permanently in `.git/config`), a `-c` override
   only applies to that one invocation. Verified empirically (not just by reading the git docs):
   cloned a real repo with a fake token via this mechanism and confirmed (a) GitHub's server
   actually received and rejected the header — proving it reaches git's HTTP transport — and (b)
   the resulting `.git/config` contains zero trace of the token or the header. This is the
   correct building block whenever a Jengo-built system needs to hand a workspace a *temporary*
   credential for one clone without leaving standing access to whatever else that credential can
   reach.
2. **A provisioner service whose normal code path creates real Windows accounts/scheduled
   tasks/NTFS ACLs (jengo-cloud-workspace's `portal/provisioner.js`) cannot be safely exercised
   end-to-end by just calling its real HTTP handlers against the live instance** — this
   orchestration host IS the shared dev-VPS serving 9 real teammates' backends (see the dev-server-is-localhost note), so a live `POST /admin/api/users` call is a real,
   consequential mutation, not a test. The fix: stand up a fully isolated **scratch instance** of
   the exact same `provisioner.js` — its own port, its own `provisioner-config.json` (own
   `tenantsFile`/`secretsDir`/`auditDir`/`logFile`, all under a scratch temp dir), its own fake
   `tenants.json` seeded with a fake user — and drive the REAL HTTP handlers against it. This
   proved the actual add/update/remove diffing logic (real `git clone`/`fs.rmSync`/`icacls`
   calls, not mocks) without ever touching a real account, by pointing the catalog at small
   public GitHub repos (`octocat/Hello-World`, `octocat/Spoon-Knife`) instead of real project
   repos. Always resolve the actual listening PID via `netstat -ano | grep <port>` before
   killing it — bash `$!` is unreliable on this host for a backgrounded node process (recurring
   finding, already documented for other services on this box) — and clean up every artifact
   (spawned PID, scratch temp dir, any stray `C:\Users\<fake-name>\repos` directory the test
   created) before finishing.
3. **A pure UI/admin.html change on this same class of service is verifiable with Playwright
   without ever standing up the real provisioner** — serve the static HTML via a bare
   `python -m http.server`, then use `page.route("**/api/state", ...)` (and `/api/health`,
   `/api/publications`) to fulfill with hand-built fixture JSON matching the real shape. This
   sidesteps the fact that the admin page's own `fetch()` calls carry no auth
   themselves (the router adds it when proxying in production, not the browser JS) — hitting the real provisioner directly from a browser would just 401
   on every data call. Route-interception fixture is strictly better here: it proves the actual
   shipped JS/DOM logic (columns render, modal fields pre-fill, hints populate) with zero
   assumptions about server plumbing.

## Implications for Jengo

- Any future "give a workspace/tenant/user scoped access to repo X" feature anywhere in the
  Jengo ecosystem should default to the command-scoped `-c http.extraHeader` clone pattern over
  embedding a token in a URL or writing a credential helper — it is the difference between "this
  credential touched the clone" and "this credential now lives readably on the target's disk."
- When a task's own "how to test" step names an action that mutates real, shared infrastructure
  (creating a Windows account on this same host, restarting a service 9 real people depend on),
  it is legitimate — and often correct — to implement + verify everything possible through a
  scratch/isolated instance and explicitly hand off just the live mutation step to the
  PR reviewer/human, rather than either skipping verification entirely or running the risky step
  unsupervised. State plainly in the PR/ClickUp comment exactly which slice was verified this way
  and which slice is deferred and why.
- The "isolated scratch instance of the real service, own config/port/data, no mocking of the
  core logic" technique is the same family as the already-documented isolated-Kestrel-harness
  pattern for jengo-agi and the isolated-provisioner-config pattern here — worth reaching for on
  ANY Node/​.NET service in this ecosystem whose real code path has an OS-level side effect that
  makes hitting the live instance unsafe for testing.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — same repo, deploy/PR
  conventions (`feature/foundation` stacking is now retired; `develop` is the real trunk as of
  this task).
- the dev-server-is-localhost note — why a live provisioner call here is a live
  production mutation, not a safe test.
- `jengo-knowledge-private/knowledge/jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`
  — sibling isolated-harness verification pattern for a different service class (in-process
  .NET singleton vs. this task's standalone Node HTTP service).
- `jengo-knowledge-private/knowledge/headless-orchestration-no-browser-mcp-transient-playwright-install.md`
  — the transient-Playwright availability check this task also relied on.
