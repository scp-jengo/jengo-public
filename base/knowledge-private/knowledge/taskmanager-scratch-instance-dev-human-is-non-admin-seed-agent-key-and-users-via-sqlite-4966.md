---
title: TaskManager scratch instance - the dev-login human is NOT admin; seed an agent API key and people straight into the scratch SQLite (and a Playwright locator trap)
source: JengoWork task 4966 (responsibility roles, <github-org>/taskmanager PR #280), 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [taskmanager, scratch-instance, playwright, dev-login, admin, api-key, verification]
relevance_to_jengo: Corrects a claim in the 4773 live-verification recipe and gives the cheapest way to exercise admin-only and owner-only UI paths on a scratch instance without any credentials.
---

# TaskManager scratch instance: who the dev login actually is, and how to get an admin

The recipe in [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]] says
`GET /api/auth/login` signs in the Development `Auth:DevUser` "(a human, admin)". On this build it is **not admin**:
`/api/auth/me` returns `{"userId":1,"name":"the owner","iamRoles":[]...}`, `IamAuthorization.IsAdmin` is false for it, and
the browser gets `403 GET /api/approvals` on every page load (harmless, but it is the tell). The API tests say the
same ("The dev-bypass human is a NON-admin"). Anything admin-only (or "admin or scope owner") therefore cannot be
driven from the dev-login cookie alone.

## What worked (all on the scratch DB, nothing shared)
1. Boot the DLL on a free port with `ConnectionStrings__Default=Data Source=C:/temp/<id>/scratch.db`, log in once with
   curl (`-c jar`) so the schema + user 1 exist, then **seed with Python sqlite3 directly into the scratch file**:
   - People: `insert into Users (Subject,Email,Name,IamRoles,IsAgent,ProvisionedFromIam,IsActive,FirstSeenUtc,LastSeenUtc,Language)`.
   - An admin-acting key: an agent user (`IsAgent=1`) + `ApiKeys` row with `TokenHash = SHA256(token).hexdigest().upper()`
     (== `ApiKeyAuthHandler.Hash`, token starts with `tm_`, `Prefix = token[:10]`). A request with
     `Authorization: <token>` is the "agent acts as admin" transport shortcut the API tests use.
2. Use the key (urllib/curl) for setup and for the "owner" step (make the dev human an operational owner via the API),
   and the **cookie browser session** for the human. That gives both sides of a permission check in one run:
   read-only dialog for the non-owner human, then edit controls after they become owner.
3. Kill only the PID you launched (`Start-Process -PassThru`, write the id to a file).

## Playwright trap (cost one failed run)
A locator such as `rows.filter(has=page.locator('input[value=Acceptance]'))` is **re-evaluated lazily at action time**.
After `.fill('Acceptance testing')` React syncs the `value` attribute, so the same locator no longer matches and the
following `Save` click times out with "waiting for locator". Resolve the row once to an index (or `nth`) *before*
editing and reuse that. Same for any locator that selects by the field you are about to change.

## Also seen on this task (adopting a dead session's worktree)
- The abandoned WIP **commit** had CRLF in two files (`Program.cs` 2371 lines, a new 93-line helper) while the working
  tree was already LF - the known 4376 pattern. `git diff HEAD --stat` showed 2575+/2371- for 8 files; `git diff
  origin/develop --stat` was a clean 735+/0-. Count `\r\n` with Python, not `grep`.
- The prior session's own AGENT_PROGRESS entry was honest except one number (348 vs 337 passing vitest tests): re-run
  the suites yourself and correct the entry rather than inheriting counts.
- A same-set comparison beats a count: the 33 `AppSidebar.test.tsx` and 4 API failures were confirmed pre-existing by
  running the identical test names on a throw-away clean `origin/develop` worktree (junction `node_modules` into it,
  and remove the **junction** with `cmd /c rmdir` before `git worktree remove` so the real folder is never touched).

## Connections
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]],
[[taskmanager-resumed-wip-pr-head-has-crlf-working-tree-lf-grep-cr-false-negative-4376]],
[[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]] (todo -> review needs busy and a comment after busy; hit again here),
[[live-concurrent-worktree-detection-via-repeated-diff-growth]].
