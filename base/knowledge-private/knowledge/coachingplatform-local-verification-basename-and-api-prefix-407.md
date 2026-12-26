---
title: coachingplatform local dev verification needs BOTH /coaching/ basename navigation AND an /coaching/-prefix route rewrite for API calls (not just assets)
source: JengoWork task 407 (Coaching Platform board 8, <github-org>/coachingplatform PR #9)
type: gotcha
date_integrated: 2026-08-16
tags: [coachingplatform, playwright, react-router, vite-base, local-verification]
relevance_to_jengo: sharpens an existing partial gotcha note into a complete, reusable recipe for any future live-UI review of this repo
---

# coachingplatform local dev verification — full basename + API prefix recipe

## Core Claims
1. An existing memory note (`coachingplatform-i18n-406-changes-requested.md`) said local `dotnet run`
   for this repo "needs either a Playwright route-rewrite for `/coaching/assets/*` or a frontend
   rebuild with `YYS_BASE=/`" — this is **incomplete**. Rewriting only `/coaching/assets/*` gets the
   JS/CSS bundle to load, but the page still renders **completely blank** (`#root` empty, zero
   console errors from the assets themselves) because React Router's `<Router basename="/coaching">`
   silently refuses to match the URL `/` and renders nothing, only logging a `console.warn` (not an
   `error`) that a naive error-listener misses.
2. Fix requires two things together, not one:
   - Navigate to `http://localhost:<port>/coaching/` (or any `/coaching/...` path) — never `/` — so
     the router's basename actually matches.
   - Extend the Playwright route rewrite to strip the **whole** `/coaching/` prefix, not just
     `/coaching/assets/`, because `frontend/src/lib/api.ts` prefixes every API call with
     `import.meta.env.BASE_URL` (`"/coaching/"` per `vite.config.ts`'s `deployBase()`), so login and
     every other API call also go out as `/coaching/api/...` — 405/404 against a bare local backend
     that only knows `/api/...` (no IIS proxy stripping the prefix locally).
3. Minimal working Playwright pattern:
   ```python
   async def rewrite(route, request):
       url = request.url.replace("/coaching/", "/", 1)
       if url != request.url:
           await route.continue_(url=url)
       else:
           await route.continue_()
   await page.route("**/coaching/**", rewrite)
   await page.goto("http://localhost:<port>/coaching/login", wait_until="networkidle")
   ```
4. Separately (unrelated to i18n, noted for completeness): a leftover worktree's SQLite tenant DB
   can carry `Gebruiker` rows with `WaardeVersleuteld` fields encrypted under a DataProtection key
   ring that doesn't match the current run, producing a real 500 on `GET /api/deelnemers`
   (`CryptographicException: The payload was invalid`) that has nothing to do with whatever feature
   is under review — confirm via server log stack trace before treating it as a regression.

## Implications for Jengo
Any future review of this repo that needs a live browser check (not just curl) should navigate to
`/coaching/...` from the first `goto()` call and rewrite the full `/coaching/` prefix, not just
`/coaching/assets/`. Skipping either half produces either a blank page or 405s on login, both of
which look like real bugs until traced to this env-only mismatch — costing a review cycle re-deriving
the same fix `coachingplatform-i18n-406-changes-requested.md` already half-documented in 2026-08.

## Connections to Existing Knowledge
Supersedes/extends the local-verification note inside [[coachingplatform-i18n-406-changes-requested]].
Same shared-PR#9 review pattern as [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]].

**Fourth gotcha (task 423, 2026-08-16):** getting past the basename/prefix trap is necessary but
not sufficient to actually exercise the language switch itself — see
[[coachingplatform-taalswitcher-hidden-until-tenant-configures-2-plus-languages]] for the tenant-
config gate that hides `TaalSwitcher` until the tenant has 2+ languages configured.

**Alternative to the Playwright route-rewrite (task 453, 2026-08-16):** for a one-off local
verification (not a repeated review loop), it's simpler to rebuild the frontend once with
`YYS_BASE=/` (PowerShell only — Bash/MSYS mangles a bare `/`; `vite.config.ts`'s own comment warns
about this) and serve the result through a single `dotnet run` static file server. No Playwright
route interception code needed, at the cost of a rebuild-verify-rebuild cycle (rebuild with
`YYS_BASE=/`, verify, rebuild again with the real `/coaching/` base before committing, to avoid
shipping the wrong base path). Also surfaced a stray `esbuild.exe`/`node.exe` process blocking
worktree cleanup afterward — see
[[vite-dev-server-esbuild-service-survives-pid-kill-blocks-worktree-removal]].

**Third option — live `vite dev` server, no rebuild cycle at all (task 386, 2026-08-16):** for
iterative UI work (add a feature, poke it, tweak, poke again), run the real Vite dev server
instead of static-serving a build: `YYS_BASE=/ npx vite --port <port>` (again PowerShell-only for
the env var, same MSYS-mangling reason). Two things must both be true or it silently fails the
same way as the base-path trap above:
- `vite.config.ts`'s `server.proxy['/api']` target is **hardcoded** to `http://localhost:5188` —
  not overridable via env var or CLI flag. The backend must actually listen on exactly that port
  (`ASPNETCORE_URLS=http://localhost:5188 dotnet <dll>`), not an arbitrary free port picked to avoid
  collisions — a mismatch produces the *same* misleading "Inloggen lukte even niet" failure with no
  useful console error, because the request 404s against Vite's own dev server instead of reaching
  the backend at all.
- Launching `dotnet run` (not the built `.dll` directly) under Git Bash background (`nohup ... &`)
  is unreliable on this host: the Bash tool's own tracked task reports "completed" as soon as the
  launching shell returns (immediately, since `&` backgrounds), while the actual `dotnet` process
  may or may not still be alive as an orphan — confirm with `netstat -ano` + `tasklist`/WMI
  `CreationDate` before trusting it's running. Prefer PowerShell's `Start-Process -FilePath cmd.exe
  -ArgumentList "/c", "<cmd> > log 2>&1"` (note: `-FilePath` pointed straight at `npx`/`dotnet`
  without the `cmd.exe /c` wrapper fails with "not a valid Win32 application" — both are `.cmd`
  shims on Windows, not real executables) for anything meant to keep running past the current tool
  call, or run the pre-built `.exe`/`.dll` directly which avoids the shim problem entirely.
- Upside over both other options: real hot-reload dev server serving actual `.tsx` source (closest
  to what a human dev sees), zero rebuild-before-commit step since the committed `wwwroot` build is
  never touched by this path at all.

**Correction to the "PowerShell only" claim above (task 458, 2026-08-17):** `MSYS_NO_PATHCONV=1`
prefixed on the same line neutralizes Git Bash's path-mangling and makes the Bash-tool one-liner
work fine, no PowerShell switch needed: `MSYS_NO_PATHCONV=1 YYS_BASE="/" npm run build`. Without
it, Bash/MSYS rewrites the bare `/` into the Git install path (`/Program Files/Git/`) exactly as
`vite.config.ts`'s own comment warns, producing `<script src="/Program Files/Git/assets/...">` in
the built `index.html` and a blank page with two silent 404s — confirmed on task 458's review.
Still remember to rebuild once more with the real `/coaching/` base (plain `npm run build`, no env
var) before the worktree's `wwwroot` is committed, same as the PowerShell path.

**Fifth gotcha — `/beheer` is a single tab-based page, not nested routes (task 435, 2026-09-11):**
after getting past the basename/prefix trap and logging in successfully, `page.goto()`-ing straight
to a guessed deep link like `/beheer/toetsen` does **not** land on the Tests sub-view. `Beheer.tsx`
implements every management section as a `tab === '<naam>'` conditional inside one route
(`/beheer`), not as separate router paths — there is no `/beheer/toetsen` route at all. Because
this repo's Vite base is `/` for local verification (see gotchas above), a request for an unknown
path falls through to the marketing homepage instead of erroring, which looks exactly like "login
silently failed" (no console error, no 401, just the wrong page rendered) until you diff it against
a real login flow. Fix: always navigate to `/beheer` only, then `page.click("text=<tab label>")`
(e.g. `t('menu_tests')` = "Tests") to switch tabs — never deep-link into a beheer sub-section by
guessed URL.
