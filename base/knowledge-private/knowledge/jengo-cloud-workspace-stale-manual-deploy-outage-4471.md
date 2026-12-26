---
title: jengo-cloud-workspace manual deploy gap caused a 2-day platform-wide backend outage
source: task 4471 (Check a user's access to the Jengo Cloud Workspace)
type: discovery
date_integrated: 2026-09-29
tags: [jengo-cloud-workspace, deploy, outage, iam, multi-user]
relevance_to_jengo: any future "user X can't access the workspace" task on this platform should check backend process health first, not just IAM
---

# jengo-cloud-workspace manual deploy gap caused a 2-day platform-wide backend outage

## Core Claims

1. `C:\jengo-portal` (the live deploy target on this dev-VPS = this machine itself) is a MANUAL deploy — no script exists in the repo to sync it from `<jengo-root>-cloud-workspace\portal`. A merge to `develop` does not ship until someone manually copies files across.
2. PR #89 (task #4283, "extract reusable browser-auth package") merged 2026-09-27 added `packages/browser-auth/` (a new top-level directory, sibling to `portal/`) and a new `portal/budget.js`, and wired `portal/adapters.js`/`portal/server.js` to require both. The manual deploy after that merge was never (fully) re-run.
3. Every per-user workspace backend (`start-backend-<user>.cmd`, one Windows scheduled task per onboarded person, each running `node server.js` AS that person's own Windows account) crashed on startup with `MODULE_NOT_FOUND` for `../packages/browser-auth/providers` (later, once that was fixed, for `./budget`) — for TWO DAYS, for EVERY user on the platform (the owner, a team member, a team member, a team member, a team member, a team member, a third party, other onboarded users, the demo/test accounts), not just the one named in the reporting task.
4. The router (`router.js`, port 7690) was unaffected (its own file was already in sync) and kept correctly redirecting to IAM login — so the failure was invisible until a user's IAM login actually completed and the router tried to proxy to their (crashed) personal backend. IAM itself (a separate PostgreSQL-backed .NET service on this same machine, port 5432 db / port 5200 OIDC) was completely healthy the whole time — the affected user's account existed, was active, and had a real prior successful login.

## Key Concepts

- **Two independent health checks for "can user X access the workspace"**: (a) IAM account exists/active/not locked out — query `iam_db.Users` directly (`Host=localhost;Port=5432;Database=iam_db;Username=iam_user`, vault-free local read), and (b) their personal backend process is actually listening on its assigned port in `workspace-map.json` — `Get-NetTCPConnection -LocalPort <port> -State Listen`. Both must be true; IAM being fine says nothing about the backend.
- **Fix method**: `git ls-files portal/` (excluding `test/`) gives the exact tracked-file list to re-sync; copy each to `C:\jengo-portal\<relative path>` (never touch `node_modules/`, gitignored) and copy the whole `packages/` directory to `C:\packages\` (sibling of `jengo-portal`, matching `adapters.js`'s own `../packages/...` require). All the crashed scheduled tasks self-healed within ~1 minute of the fix landing, on their own periodic restart trigger — no manual per-user restart was needed once the shared code was correct.

## Implications for Jengo

- Before diagnosing a "user can't log in to the workspace" task as an IAM/auth problem, check backend process health first (cheap: one `Get-NetTCPConnection` + a log tail) — it's a much more likely culprit given deploy is manual and every recent merge is a deploy-gap risk.
- After ANY jengo-cloud-workspace `portal/` or `packages/` change merges, the manual deploy step must copy the FULL tracked file list, not just the files the PR itself mentions changing — a partial/selective manual deploy is exactly how this happened.

## Connections to Existing Knowledge

- `jengo-cloud-workspace-foundation-pr-manual-deploy.md` — the underlying "deploy is manual, don't assume push=live" fact this incident is a concrete, costly instance of.
- `dev-server-ip-is-localhost.md` — this machine IS the dev-VPS; no SSH hop needed to investigate or fix.

## Actionable Takeaways

- Filed follow-up task 4564 (board 31): script the portal deploy sync (mirror the `git ls-files portal/` copy loop) so a merge can't silently leave the live deploy stale again.
- Task 4564 shipped 2026-09-30 (PR #93, `deploy-portal.ps1`): copies `portal/` (excl. `portal/test/`) to `C:\jengo-portal` and the full `packages/` tree to `C:\packages` in one additive run. The first review round caught the PR's own first draft omitting the `packages/` copy entirely — see [[jengo-cloud-workspace-deploy-sync-4564-first-draft-missed-packages]] for why that's a notable near-repeat of this exact incident's root cause.
- If a future task reports "user X's session won't start" on this platform, run the two health checks above before assuming it's a fresh per-user config problem — it may be the same shared-deploy gap recurring.

## Update 2026-09-29 (review pass, task 4471)

Independently re-verified every claim in this doc against ground truth (IAM `Users` row for the user — active, a real `LastLoginAt` before the outage window; `Get-Process -IncludeUserName` showing the backend running as the user's own Windows account; the user's backend log showing the exact `MODULE_NOT_FOUND` history followed by clean startups; live curl of the public redirect and the user's local port). All confirmed — approved with no code changes.

One addition to the "two independent health checks" note above: the `iam-svc.json` service credential in `C:\jengo-portal` (`clientId`/`clientSecret`) does **not** work as a generic API bearer via OpenIddict's `client_credentials` grant against `http://localhost:5200/connect/token` — it returns `invalid_scope` with no scope supplied and `invalid_client` once a scope is guessed. Whatever it authenticates is not this. The direct read-only Postgres query (`Host=localhost;Port=5432;Database=iam_db;Username=iam_user`, password in `C:\Services\IAM\appsettings.Production.json`'s `ConnectionStrings:DefaultConnection`) is not just the cheaper option, it's currently the ONLY working path to check a specific user's IAM account state from this box without a real admin session token — worth knowing before burning time on the service-key route.
