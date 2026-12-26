# coachingplatform: Vite `base: /coaching/` config makes local Playwright verification silently fail

**Source:** task 920 (JengoWork board 8, Coach OS), PR #24 review

## The problem

Doing a real-browser (Playwright) check of the coachingplatform frontend against a plain
`dotnet run` backend at its default port (5041) produces a blank page with four 404s in the
console and no visible error dialog — easy to misread as "the app is broken" when it's actually
a local dev-topology mismatch that also exists independently of any PR under review.

## Root cause

Two independent, stacking issues:

1. **Built `index.html` hardcodes a `/coaching/` asset prefix.** `frontend/vite.config.ts` sets
   `base` from `tools/deploy.config.json`'s `basePath` (production serves this SPA behind a
   reverse proxy under `/coaching`). The committed `backend/Coach.Api/wwwroot/index.html`
   therefore references `<script src="/coaching/assets/index-*.js">`, but `Program.cs` never
   calls `UseStaticFiles` with a matching `PathBase` — so hitting the backend directly at
   `http://localhost:5041/` serves an `index.html` whose own asset tags 404 against that same
   host. This is a pre-existing dev/prod topology gap, not something any one PR broke.
2. **`vite.config.ts`'s dev proxy only rewrites `/api`, not `/coaching/api`.** Running
   `npm run dev` (which serves the SPA at `base` == `/coaching/`) makes every API call inside the
   app go to `/coaching/api/...`; the proxy rule `'/api': 'http://localhost:5188'` doesn't match
   that path, so requests fall through to Vite's own SPA fallback and the app receives
   `index.html` back where it expected JSON (`SyntaxError: Unexpected token '<'`).

## Fix that actually works

Run the **Vite dev server**, not the built `wwwroot` bundle, with `base` forced to `/` so the
dev proxy's `/api` rule actually matches, **and** point the backend at port 5188 (the proxy's
hardcoded target) instead of the default 5041:

```powershell
# PowerShell only — see vite.config.ts's own comment: Git Bash/MSYS silently rewrites a leading
# '/' path env var to 'C:/Program Files/Git/...' (same class of bug as
# playwright-python-posix-style-path-silently-resolves-drive-relative-on-windows.md)
$env:YYS_BASE = "/"
cd C:\path\to\worktree\frontend
npm run dev -- --port 5173   # picks the next free port if 5173 is taken; watch the printed URL
```

```bash
# separately, backend on the proxy's target port
cd C:\path\to\worktree\backend\Coach.Api
dotnet run --urls http://localhost:5188
```

Then drive Playwright against the Vite dev URL (e.g. `http://localhost:5174/`, base `/`), not
against the backend's own port serving the built `wwwroot` bundle.

## Why this matters

The review protocol's VERIFICATION GATE requires a real browser check for UI work. Without
knowing this, the natural first attempt (`dotnet run` + Playwright straight at :5041) fails in a
way that looks like a real bug in the PR under review, when it's actually inert local-dev
plumbing unrelated to any single task. Confirmed working end-to-end this way for task 920: legs
of a driehoeksgesprek (both legacy `HH:mm`-format and new full-timestamp messages) rendered
correctly, with the new grey timestamp line positioned above the bubble as intended.

## Connections

- [[coachingplatform-dp-keys-fresh-worktree-decrypt]] — the other
  environment gotcha on this same repo that must also be cleared (delete
  `data/dp-keys/*.xml` + `data/tenants/*/coach.db*` before a fresh `dotnet run`) before any live
  verification session on a fresh worktree; combine both fixes for a full local check.
- [[playwright-python-posix-style-path-silently-resolves-drive-relative-on-windows]] — same
  underlying MSYS/Git-Bash path-mangling class of bug, different symptom (there: a Python
  script's own output path; here: a Vite env var).

## How to apply

Before declaring a UI check "impossible" on this repo, or trusting a blank-page/404 result as a
real PR defect, run the Vite-dev-server + port-5188-backend combination above rather than
`dotnet run` + the built bundle. Revert `data/` (`git checkout -- data/` plus `rm` any newly
created untracked tenant DB/dp-key files) after testing — the worktree must be pristine before
merging.
