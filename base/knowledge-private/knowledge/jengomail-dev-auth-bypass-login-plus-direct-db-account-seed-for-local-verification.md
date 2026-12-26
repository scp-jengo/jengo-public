---
title: JengoMail local verification - dev-auth cookie bypass + direct-DB MailAccount seed
task: 1465
date: 2026-09-09
---

## Context
JengoMail's API requires an authenticated cookie session on every `/api/*` route
(`app.MapControllers().RequireAuthorization()`), and `POST /api/accounts` performs a real
`VerifyLoginAsync` IMAP handshake before it will insert a `MailAccount` row - neither is
satisfiable from an isolated worktree with no real IMAP server reachable.

## Pattern
1. Auth: run the API with `ASPNETCORE_ENVIRONMENT=Development` and
   `appsettings.Development.json`'s `Auth:DevUser` (already set to `"jengo"` in this repo).
   This makes `GET /api/auth/login` sign in via a cookie with no OIDC round-trip. Use a curl
   cookie jar: `curl -c cookies.txt .../api/auth/login` once, then `-b cookies.txt` on every
   subsequent call.
2. Account-scoped features (snippets, rules, proposals, etc. that need a real `MailAccount.Id`
   to filter on): don't go through `POST /api/accounts` (needs live IMAP creds). Seed the row
   directly with `python -c "import sqlite3; ..."` against the scratch SQLite file
   (`Data:Dir` env var override, e.g. `Data__Dir=C:/temp/<scratch>`, then the DB is at
   `<dir>/jengomail.db`). Any placeholder IMAP host/user/password string satisfies the
   NOT NULL columns since nothing actually connects.
3. Isolate: always point `Data:Dir` at a scratch temp folder and a non-default
   `ASPNETCORE_URLS` port - this is a shared orchestration host and the repo's default port
   5240 / `App_Data` may collide with another concurrent session. Note `dotnet run` (no
   `--no-launch-profile`) still reads `Properties/launchSettings.json` and can override an
   `ASPNETCORE_URLS` env var with the profile's `applicationUrl` - verify the actual bound
   port via `netstat -ano | grep LISTENING` rather than assuming your env var won.
4. Cleanup: kill by the PID `netstat` reports for the bound port, not the `dotnet run` shell
   job PID (that's the wrapper, not the child process actually holding the port/DB file
   handles) - killing the wrong PID leaves the DB file locked and `rm` fails with "Device or
   resource busy".

## Reuse
Any future JengoMail task needing a live functional/API-level check that touches
account-scoped data (snippets, rules, style profiles, proposals) can skip provisioning a real
IMAP mailbox entirely - this combination (dev cookie + direct SQLite seed) gets a fully
authenticated, account-aware live server running in under 10 seconds.

## Related
[[jengomail-drafts-folder-read-only-no-send-path-3009]]
