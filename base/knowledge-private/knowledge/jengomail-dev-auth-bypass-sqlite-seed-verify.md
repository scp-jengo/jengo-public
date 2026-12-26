---
title: JengoMail account-settings UI changes are headless-verifiable via dev-auth bypass + direct SQLite seed
source: task 1497 (JengoWork board 37, JengoMail)
type: pattern
date_integrated: 2026-09-09
tags: [jengomail, headless-verification, playwright, dev-auth-bypass, sqlite-seed]
relevance_to_jengo: JengoMail's account CRUD endpoints all require a real, reachable IMAP/SMTP
  server to create an account through the normal API (Create/Update both call VerifyLoginAsync /
  SmtpService.VerifyAsync before saving) — this sandbox has no such server. This pattern proves
  UI wiring (a new form field reaching the PUT payload, reaching the controller, reaching the
  verify call) end-to-end anyway, without one.
---

# JengoMail account-settings UI verification without a real mailbox

## Core Claims
1. `JengoMail.Api` has a dev-auth bypass (`Auth:DevUser` in `appsettings.Development.json`,
   already committed as `"jengo"`) — `GET /api/auth/login` signs in immediately with no OIDC
   redirect whenever `ASPNETCORE_ENVIRONMENT=Development` and that key is set, no interactive
   login needed.
2. `MailAccount` rows can be seeded directly into the local SQLite dev DB
   (`JengoMail.Api/App_Data/jengomail.db`) via `python -c "import sqlite3; ..."` — this sidesteps
   `AccountsController.Create()`'s `VerifyLoginAsync` call, which needs a real reachable IMAP host.
3. `AccountsController.Update()` only calls `SmtpService.VerifyAsync`/`MailboxService.VerifyLoginAsync`
   when the relevant fields actually changed (`smtpChanged`/`imapChanged`) — pointing a seeded
   account at a deliberately unreachable host (`imap.example.invalid`) makes any Update attempt
   fail gracefully with a 400 ("... mislukt: ..."), which is itself useful positive evidence:
   reaching that specific error message proves the new/changed field survived the whole
   frontend→payload→controller→service pipeline before failing only at the final network hop.
4. `dotnet run --no-build` under `launchSettings.json`'s default profile binds port 5240, which
   was already occupied on this shared host (2 unrelated `dotnet.exe` processes running) — pass
   an explicit `--urls "http://<ip-address>:<free-port>"` rather than trusting the default.

## Architecture / Mechanism
```
curl -c cookies.txt http://<ip-address>:<port>/api/auth/login   # sets jengomail_session cookie
python -c "sqlite3 ... INSERT INTO MailAccounts (...) VALUES (...)"  # seed, bypass Create()'s verify
# Playwright: goto /api/auth/login (own context, own cookie jar) -> goto / -> click pencil icon
#   -> assert <select> default/options -> change it -> submit -> assert graceful 400, no 500
```

## Implications for Jengo
Any future JengoMail task touching `EditAccountModal.tsx` / `AccountsController.Update` /
`CreateAccountRequest` can reuse this exact loop instead of declaring "no real mailbox available,
falling back to `feedback`". Kill the background `dotnet` process by its **specific PID** resolved
via `netstat -ano | grep <port>` (not bash `$!`, not an image-name kill — this host runs
concurrent sessions' own `dotnet.exe` processes).

## Connections to Existing Knowledge
Same family as the many `headless-verify-*` patterns already logged for other repos in
`jengo-system-private/CLAUDE.md` (dev-auth bypass, seeded-DB-instead-of-real-backend, transient
Playwright) — this is the JengoMail-specific instance of that same technique class.

## Actionable Takeaways
- Don't route a JengoMail account-settings UI task to `feedback`/unverified just because no real
  IMAP/SMTP server is reachable from this sandbox — dev-auth + SQLite seed + Playwright covers
  the whole pipeline except the final live network call.
- Always pick an explicit free port for `dotnet run` on this repo; 5240 (the launchSettings
  default) is already in use by another process on this host.
