---
title: TaskManager admin-only UI is self-fetched (not prop-threaded) + how to fake an admin dev-bypass session for live verification
source: JengoWork task 3217 (TaskManager, <github-org>/taskmanager)
type: discovery
date_integrated: 2026-09-15
tags: [taskmanager, verification, playwright, dev-bypass, stale-technical-notes]
relevance_to_jengo: prevents unnecessary prop-threading work on TaskManager and gives a reusable recipe for live-verifying any admin-gated TaskManager UI change
---

# TaskManager admin-only UI is self-fetched, not prop-threaded + admin dev-bypass recipe

## Core Claims
1. `TaskDetailPanel.tsx` already calls `api.me()` itself (added by task 1572, the score-gate
   override dialog) and derives `isAdmin` locally from `me?.iamRoles?.includes('admin')` — it
   does NOT need an `isAdmin` prop threaded in from `App.tsx` → `BoardView`/`BatchReview` →
   `TaskEditor`. A task's own "Technical notes" can describe an older architecture (prop
   threading) that a previous, unrelated task already made unnecessary.
2. TaskManager's local dev-bypass auth (`Auth:DevUser` in `appsettings.Development.json`,
   `/api/auth/login` in `Program.cs`) does not carry any role claims — the signed-in user's
   `iamRoles` is always `[]`. Worse: a raw SQLite edit setting `Users.IamRoles='admin'` for that
   user does NOT survive the next request — a middleware block re-derives `iamRoles` from the
   request's claims (empty, for dev-bypass) and overwrites the DB row back to `''` whenever they
   differ (`isCookieSession && user.IamRoles != iamRoles`).
3. curl's Netscape-format cookie jar file prefixes an `HttpOnly` cookie's line with
   `#HttpOnly_<domain>` — this LOOKS like a comment line (starts with `#`) but is real cookie
   data. A naive parser that skips every `#`-prefixed line (to skip the format's genuine header
   comments) silently drops every `HttpOnly` cookie, including `taskmanager_session` itself.

## Key Concepts
- **Self-fetched vs. prop-threaded admin gate:** two different, both-valid ways to get "is the
  current user an admin" into a component tree. TaskManager's `TaskDetailPanel` uses the former;
  `BoardView`/`App.tsx` mostly use the latter (App.tsx computes `isAdmin` once, passes it down).
  Both exist in the same codebase for different components — always grep the target component
  for an existing `api.me()`/`useX()`-style self-fetch before assuming a prop needs adding.
- **Dev-bypass claim reset:** the `iamRoles` computed fresh from claims each request is treated
  as authoritative and pushed back into the DB row on ANY drift, not just on first login — this
  is what makes a one-off DB edit non-durable under the dev-bypass flow specifically (a REAL OIDC
  login's claims naturally already carry the real roles, so this drift-reset never fights a real
  session).

## Architecture / Mechanism
`Program.cs`'s auth middleware, on every authenticated request: reads `taskmanager:*` role claims
off `ctx.User.Claims` → builds `iamRoles` → if `isCookieSession && user.IamRoles != iamRoles`,
overwrites `user.IamRoles = iamRoles` in the DB and saves. Dev-bypass sign-in
(`/api/auth/login` when `Auth:DevUser` is set) builds a `ClaimsIdentity` with only
`NameIdentifier`/`Name`/`Email` claims — no `Role` claim — so `iamRoles` computed from it is
always `[]`, and the middleware keeps re-flattening any manually-set DB value back to empty.

## Implications for Jengo
- Before threading a prop for "is this user an admin" into any TaskManager component, grep that
  component file for `api.me(` first — it may already self-fetch, in which case the task's own
  technical notes describing prop-threading are stale and the actual fix is smaller than
  described.
- To live-verify (Playwright) any TaskManager UI gated on `isAdmin` locally: temporarily add
  `new(ClaimTypes.Role, "taskmanager:admin")` to the dev-bypass claims list in `Program.cs`
  (mark it clearly, e.g. `// TEMP-LOCAL-VERIFY-<taskId>, revert before commit`), rebuild, restart
  the local server, hit `/api/auth/login`, confirm `/api/auth/me` shows `"iamRoles":["admin"]`,
  do the verification, then revert the Program.cs edit and rebuild again before committing
  anything — `git diff` on that file must show zero changes in the final commit.
- When loading a curl-saved cookie jar into Playwright's `context.add_cookies()`, strip only the
  `#HttpOnly_` prefix (don't discard the line) and skip genuine comment lines (`#` not followed
  by `HttpOnly_`) separately.
- Killing a `dotnet run`/backgrounded dotnet process on this shared orchestration host: bash's
  `$!` can report the wrong PID for a `nohup ... &` dotnet launch (matches a prior finding in
  `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`) — resolve the real
  PID via `Get-NetTCPConnection -LocalPort <port> -State Listen` before `Stop-Process -Id`.

## Connections to Existing Knowledge
- `taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396.md` — same class of "task's own
  file:line technical notes are stale against current code" finding on this same repo.
- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — transient
  Playwright install pattern this session reused (`python -c "import playwright"` already works
  on this host).
- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — same
  bash-`$!`-gives-wrong-PID gotcha for a backgrounded dotnet process on this host.

## Actionable Takeaways
- On any future TaskManager admin-gated frontend task: check for an existing `api.me()` self-fetch
  in the target component before planning prop-threading work.
- Reuse the temp-admin-claim-then-revert recipe for any TaskManager task needing a genuine live
  admin-session Playwright check, rather than settling for component-test-only coverage or
  skipping the live check entirely.
