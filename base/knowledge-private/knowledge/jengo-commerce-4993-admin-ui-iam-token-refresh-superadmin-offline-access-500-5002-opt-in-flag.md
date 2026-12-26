---
title: Jengo Commerce admin UI 4993 - IAM token refresh is built but opt-in, because a SuperAdmin asking for offline_access is a 500 at IAM (task 5002)
source: JengoWork task 4993 (board 68, <github-org>/jengo-commerce PR #22), TODO dispatch 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [jengo-commerce, iam, openiddict, offline_access, refresh-token, spa, feature-flag, playwright, dotnet8, superadmin]
relevance_to_jengo: any SPA that signs in through IAM (Commerce admin, other admin UIs) and wants to survive the 15-minute access token. Shows what is safe to ship now, what is blocked by IAM 5002, and how to verify a login flow you cannot actually log in to.
---

# What happened

Task 4993: the Commerce admin UI (`wwwroot/admin/index.html`) reused a saved IAM access token after its 15 minutes were up, so every call 401'd while the page looked signed in. Fix directions: handle 401, use the refresh_token grant, check `exp` on load. I built all three, then found (late, by grepping the knowledge base for `offline_access`) that **an IAM defect (task 5002) breaks code redemption for a user with the SuperAdmin role who requests `offline_access`** (a claim-destination conflict from a claims transformation). The Commerce admin UI is used by SuperAdmins, so asking for `offline_access` unconditionally would have broken every IAM sign-in. Source note: [[iam-5000-deploy-develop-model-vs-live-schema-diff-found-missing-column-event-log-latent-500]] (A/B on the live binaries proved it pre-existing).

# What shipped (PR #22)

- Always on: expiry check on page load (`expires_in` stored at sign-in, JWT `exp` fallback, 30 s skew), and any bearer 401 returns to the login view with "Your session expired. Please sign in again." One shared refresh + one replay if a refresh token exists.
- Behind a per-deployment setting `Iam:AdminRefreshTokens` (default false, `GET /admin/auth/config`): `offline_access` in the authorize scope, `POST /admin/auth/refresh` proxy (400/401/403 from IAM pass through = sign in again; IAM down/5xx = 502 = keep the session). Follow-up 5180 turns it on after 5002 is deployed. Rollback = set it back to false, no release.

# Lessons worth reusing

1. **A probe that passes at the authorize step proves nothing about the token step.** `GET /connect/authorize?...scope=...offline_access` returned the same 302-to-login with and without the scope, which looked like "IAM accepts it". The 500 only happens after login, at code redemption. Before enabling a new scope or grant on an IAM client, grep the knowledge base and open IAM tasks for it (`grep -il offline_access knowledge/*.md`), and treat "needs a real login to prove" as unverified.
2. **OpenIddict treats `openid` and `offline_access` as protocol scopes**: a client does not need a `scp:offline_access` permission, only the `refresh_token` grant permission (the `jengo-commerce` seeder has it). So the seeder gives no hint that the scope is unusable for some users.
3. **Rotating refresh tokens need single-flight refresh in the browser**: parallel 401s must share one in-flight refresh promise (the token is single use; OpenIddict reuse detection can revoke the chain), always store the newest refresh token, and `api()` should compare the token it sent with the current one so a call that lost the race just replays.
4. **Distinguish "sign in again" from "try again"**: a refresh that IAM rejects (400/401/403) ends the session; a refresh that fails because IAM is unreachable must keep it. The proxy encodes this in its status codes.
5. **Config flags from env vars: use `bool.TryParse(cfg[key], out var on) && on`.** `IConfiguration.GetValue<bool>` throws `FormatException` on an empty string (an unset-but-present env var), which the first test run caught.
6. **Fail the flag closed on the client too**: if `/admin/auth/config` errors or is unreachable, do not request `offline_access`.

# How it was verified without a real login

- Playwright (Python, `page.route`) against the real page served by the real app, API and refresh routes mocked: expired / rejected / no refresh token / 401-then-replay / IAM down / network error / 4 parallel 401s = 1 refresh / admin-key unchanged / flag off, on, failing / callback / sign-out (27 checks). A negative control served the old `develop` HTML through `page.route` and showed the bug (app visible, "Unauthorized" in the table, no login view).
- Real proxy against live IAM with a bogus refresh token: `400 invalid_grant`, so the CORS-bypass round trip works.
- Static files: `dotnet run` from `bin/Debug/net8.0` does not find `wwwroot` (content root = cwd, wwwroot is not copied to bin). Launch with `ASPNETCORE_CONTENTROOT=<project dir>` and `C:\dotnet8-runtime\dotnet.exe <bin>\JengoCommerce.Api.dll`; set every env var in the same PowerShell call (each call is a fresh process) and kill by PID.

# Workflow friction (known, but cost two extra calls)

On board 68 the `todo` lane cannot go straight to `review` (403 "transition not in the allowed transitions"): `todo -> busy -> review`, and the review move needs a comment posted after `busy` (422 gate "comment"). Already documented in [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]; the TODO prompt does not mention it.

# Connections

[[jengo-commerce-source-repo-exists-<github-org>-pricing-engine-4367-pr15]] (repo, SQLite heal, net8 test recipe), [[net8-testserver-breaks-under-net10-rollforward-use-dotnet-root-dotnet8-runtime-4367]], IAM task 5053 (prompt=none refinement: IAM.Session is SameSite=Strict, so a cross-site app cannot rely on the IAM cookie, which makes a forced re-login every 15 minutes more painful than it sounds).
