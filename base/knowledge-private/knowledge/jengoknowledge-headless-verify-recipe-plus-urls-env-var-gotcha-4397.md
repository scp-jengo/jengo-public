---
title: JengoKnowledge headless live-verification recipe, plus ASPNETCORE_URLS not overriding an explicit appsettings "Urls" key
source: JengoWork task 4397, JengoKnowledge (<github-org>/jengo-knowledge)
type: pattern
date_integrated: 2026-09-29
tags: [headless-verification, jengoknowledge, aspnetcore, playwright, dotnet]
relevance_to_jengo: this repo (JengoKnowledge) is being worked on repeatedly across sessions on this board — this recipe removes real setup friction for the next one
---

# Core Claims
1. `appsettings.json`'s own `"Urls"` key wins over the `ASPNETCORE_URLS`
   environment variable for this app — setting `ASPNETCORE_URLS=http://<ip-address>:5281` before
   `dotnet run` still tried to bind the configured live port (already occupied) and
   crashed with `Failed to bind to address ...: address already in use`. The
   fix is the `--urls` command-line flag on `dotnet run` itself, which does take priority:
   `dotnet run --project JengoKnowledge.API/JengoKnowledge.API.csproj --no-launch-profile --urls "http://<ip-address>:5281"`.
   This is the opposite of the usual assumption that `ASPNETCORE_URLS` always overrides
   appsettings-sourced config — it doesn't here, because `"Urls"` is a plain generic config key
   read by the default WebHost building, not routed through the special `ASPNETCORE_`-prefixed
   binding path the way `ASPNETCORE_ENVIRONMENT`/`ASPNETCORE_HTTPS_PORT` etc. are.
2. `ConnectionStrings__Default` env var DOES correctly override `appsettings.json`'s
   `"ConnectionStrings":{"Default":"Data Source=C:\\stores\\jengo-knowledge\\db\\knowledge.db"}`
   (the live prod DB) — this one behaves as expected. Point it at a scratch file
   (`Data Source=C:\\jengo\\work_<taskId>\\verify_db\\test.db`) to get a genuinely fresh,
   throwaway SQLite DB; the app's own migration-less self-heal (`CREATE TABLE IF NOT EXISTS` /
   guarded `ALTER TABLE ADD COLUMN`) builds the full schema on first run.
3. The frontend (`frontend/src/pages/LoginPage.tsx`) has **no local username/password login
   form at all** — it only offers a "Sign in with Jengo" button that redirects to the real IAM
   OIDC provider. The backend's `/api/auth/register` and
   `/api/auth/login` endpoints exist and work (confirmed via direct curl), but there is no UI
   path to them. For headless verification, register a throwaway admin via
   `POST /api/auth/register` (only succeeds when the target DB has ZERO users — exactly true for
   a fresh scratch DB), grab the returned `token`, then inject it directly into the browser's
   `localStorage` under the app's own storage key **`jk_session`** (Playwright:
   `page.evaluate("localStorage.setItem('jk_session', '<token>')")` after a first `page.goto`) —
   this is exactly what `getStoredToken()`/`setStoredToken()` in `frontend/src/api.ts` read/write,
   so the app treats it as a normal authenticated session with zero further setup.
4. There is no public `POST /api/projects` endpoint — project creation is admin-only, at
   `POST /api/admin/projects` (`AdminController.cs`), gated by `RequireAdmin()`. The throwaway
   registered user from point 3 is `isAdmin: true` by construction (the register endpoint sets
   this for the very first user), so it can call this route directly:
   `curl -X POST http://<ip-address>:<port>/api/admin/projects -H "Authorization: Bearer <token>" -d '{"name":"Test Project","slug":"test-project"}'`.
   Entities can then be created via the ordinary `POST /api/projects/{slug}/entities` route.
5. The frontend dev server has a built-in escape hatch for pointing at a non-default backend:
   `vite.config.ts`'s `server.proxy['/api'].target` reads `process.env.VITE_PROXY_TARGET` (falls
   back to the default local port) — so `VITE_PROXY_TARGET="http://<ip-address>:5281" npx vite --port 5273`
   is all that's needed to serve the real frontend against a throwaway backend on a different
   port, no vite.config.ts edits required.
6. This repo's root `frontend/tsconfig.json` only declares `"references"` with `"files": []`
   (the same shape documented generically in `jengo-system-private/skills/clickup-refinement.md`'s
   TSC-NOEMIT-ROOT-PROJECT-REFERENCES-SILENT-NOOP check) — a bare `npx tsc --noEmit` here is a
   silent no-op; always run `npx tsc -p tsconfig.app.json --noEmit` explicitly.
7. A first `npm install` in a worktree that never had `node_modules` can silently regenerate/fix
   pre-existing `package-lock.json` drift unrelated to the task's own diff (a dependency already
   declared in `package.json` — here `react-markdown` — whose lockfile entry had gone stale on
   `develop` before this session ever touched the repo). `git checkout -- frontend/package-lock.json`
   before committing if the only diff there is unrelated to what the task actually changed — don't
   let an unrelated multi-hundred-line lockfile diff ride along into a small UI PR.

## Implications for Jengo
On any future JengoKnowledge task needing a real live UI check (not just a build/typecheck):
use `--urls` (never `ASPNETCORE_URLS`) for the port, `ConnectionStrings__Default` for a scratch
DB, register-then-inject-`jk_session` for auth (no login form exists), `/api/admin/projects` for
project creation, and `VITE_PROXY_TARGET` for pointing the dev server at the scratch backend.
This full recipe took real trial-and-error to assemble this session (wrong port-override
mechanism, wrong project-creation route, assuming a login form existed) — reusing it directly
saves a comparable amount of time on the next JengoKnowledge task needing the same kind of check.

## Connections to Existing Knowledge
- Generalizes the `--urls`/`ConnectionStrings__` scratch-instance pattern already used
  repeatedly elsewhere (see the many "headless-verify-*" docs in this same directory) to this
  specific repo's own quirks (URLs-key-wins, no login form, admin-gated project creation).
