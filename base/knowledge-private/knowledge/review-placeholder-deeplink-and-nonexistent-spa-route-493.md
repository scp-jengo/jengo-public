---
title: A feature that finishes an earlier task's placeholder flow must repoint that task's deep link; emailed links must hit a route the SPA really has
source: task 493, PR #88 (owner/passwordmanager, credential rotation tracking), review 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [code-review, deep-link, spa-routing, email-links, playwright, passwordmanager, local-verification]
relevance_to_jengo: recurring review check for any PR that completes a flow an earlier PR stubbed with a "does not exist yet" comment, and a ready-made local browser-verification recipe for the vault (passwordmanager)
---

# Placeholder deep link survives the PR that was supposed to replace it

## What happened

Task 497 (breach monitoring) shipped a "Rotate now" button that navigates to
`/projects/:id?credentialId=<id>`. `Credentials.tsx` handled it with a second `useEffect`
that auto-selected the credential **and called `enterEditMode()`**, with the comment
"task 493's dedicated guided-rotation flow doesn't exist yet, so this just opens the existing
edit form".

Task 493 then built the guided flow (Rotation panel: flag exposed, rotate-by date, Rotate now,
version history) and a new dashboard widget whose "Rotate now" reused the same deep link. The
PR never touched that effect, so the dashboard's main action landed in the old edit form:
no Rotation panel, a password change there skips the history, leaves the exposed flag on and
does not reset rotate-by. Every test was green (unit tests cover the service, nothing covers
the deep link), and the PR's own verification was "frontend build clean, UI not verified in a
browser". A Playwright click-through found it in the first run.

Second finding, same PR: the reminder email linked to `{AppUrl}/rotation`. The SPA has no such
route and no catch-all, so React Router renders an empty page. The widget actually lives on
`/dashboard`. (Different bug from `review-spa-basename-email-link-double-prefix-869ec3dn6.md`:
there the path prefix was duplicated; here the path was invented.)

## Review checks

1. When a PR's description or an old code comment says "X doesn't exist yet, so Y for now",
   grep for that comment (`git grep -n "doesn't exist yet"`) and for the entry point it
   describes. The PR that builds X owns updating Y. Test the entry point (the button the user
   actually clicks), not only the new screen.
2. For every URL an email builds (`$"{_appUrl}/..."`), grep the SPA router for that exact path.
   `grep -n 'path="' App.tsx` is enough; no route and no `*` catch-all means a blank page.
3. A UI feature is not verified until a real browser clicked the primary path. Playwright for
   Python is installed on the orchestration host (`python -c "import playwright"`).

Small and mechanical (delete one effect, change one constant): fix it in the review and merge,
add a regression test where one is cheap (`RotationReminderEmailTests` asserts the href).

## Local browser-verification recipe for the vault (passwordmanager)

Scratch run on this host, ~5 minutes, nothing touches the live vault:

- Build once (`dotnet build --no-incremental` on the test project also builds the API), then run
  `dotnet PasswordManager.API.dll` from `backend/PasswordManager.API/bin/Debug/net8.0`.
- **`ASPNETCORE_ENVIRONMENT=Staging`, not Development.** Development turns on DI scope
  validation and the pre-existing `WebhookDeliveryWorker` (singleton consuming a scoped
  `IEncryptionService`) aborts startup.
- Test baseline (corrected after a second look): the "16 known host-gap failures" are two
  different things. The 7 `TenantIsolationIntegrationTests` only fail under
  `DOTNET_ROLL_FORWARD=Major` (see `net8-testserver-breaks-under-net10-rollforward-use-dotnet-root-dotnet8-runtime-4367.md`);
  with `DOTNET_ROOT='C:\dotnet8-runtime'` and no roll-forward they pass. The 9
  `ApiKeySystemIntegrationTests` still fail there (HTTP 405 in their own setup) and fail the same
  way on unmodified develop, so compare against a develop worktree run on the same runtime
  before calling a failing set "known".
- Keys: set BOTH `JWT_SECRET_KEY` and `JwtSettings__Key` (login reads the config key), and
  `ENCRYPTION_KEY`/`EncryptionSettings__Key`. `ConnectionStrings__DefaultConnection` points at a
  scratch SQLite file; `ASPNETCORE_URLS=http://localhost:<free port>`;
  `RotationReminders__StartupDelaySeconds=86400` keeps the daily worker quiet so you can call
  `POST /api/rotation/reminders/run` yourself.
- No SMTP configured = every mail is printed to stdout as `[EMAIL] To/Subject/Body`; grep the
  backend log to read reminder mails and their links.
- Register through `POST /api/auth/register`, then flip the row in SQLite
  (`update AspNetUsers set EmailConfirmed=1, IsGlobalAdmin=1`), then log in.
- Frontend: `VITE_API_URL=http://localhost:<port>/api npx vite --port <free port> --strictPort`
  (CORS allows any `http://localhost:*`). On localhost the SPA otherwise talks to :5076.
- A full page load (`page.goto`) of a protected route such as `/projects/1` ends on
  `/dashboard` in this app; navigate inside the SPA (click the nav/project links) in Playwright,
  and treat a full load only as the "email link" test.
- Copying a live SQLite file with `cp` while the app runs gives a stale snapshot (WAL); use
  `sqlite3.connect(src).backup(dst)`. To prove the additive self-heal, drop the new columns and
  table from the copy (`ALTER TABLE ... DROP COLUMN`, SQLite 3.35+), start the app on the copy
  and check the columns come back.
- Kill only your own processes: the PID Git Bash gives for `&` is an MSYS pid (use `kill`, not
  `taskkill //PID`); the vite child (`node ... vite.js`) outlives its npx wrapper, so find it via
  `netstat -ano` for your port and check its command line before `Stop-Process`.

## Related

- `review-spa-basename-email-link-double-prefix-869ec3dn6.md` (emailed link, prefix duplicated)
- `passwordmanager-vault-cli-and-sdks-487-pr86-name-based-env-injection-live-verification-recipe.md`
  (live-read recipe for the same app)
- Stacked-PR note: when a task's own PR has a stacked draft on top (here #94, task 494),
  squash-merge without `--delete-branch` so the dependent PR's base survives.
