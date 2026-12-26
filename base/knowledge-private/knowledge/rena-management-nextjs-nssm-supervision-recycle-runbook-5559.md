# Client management dashboard - how the Next.js process is supervised and recycled (task 5559)

Date: 2026-10-24. JengoWork task 5559, the client project board. Site: the client's management dashboard. Host: the shared production IIS/Windows server. Everything below was measured live and read-only on 2026-10-24 (server clock is UTC); nothing on the server was changed and the service was NOT restarted for this document. No secrets are in this file.

Unblocks: 5557 (Next.js patch upgrade) and 5558 (NEXT_PUBLIC_SITE_URL), both of which need "rebuild, then recycle".

## 1. Answers to the four questions

| Question | Answer |
|---|---|
| Which supervisor | **NSSM 2.24** wrapping a **Windows service** (LocalSystem, start type Automatic, state Running). NOT iisnode, NOT PM2. |
| Recycle command | `nssm restart <service>` (what the build agent runs). `Restart-Service <service>` is equivalent. Run it on the prod host, elevated. **Only after the build has finished** - see section 3. |
| Build output on disk | The `.next` folder of the checkout (the `BUILD_ID` file proves a complete build). It is a git checkout of the FrontEnd repo plus `node_modules`; no `output: 'standalone'`, so `next start` runs straight from the checkout. |
| Who holds credentials | the owner / Jengo own the server. See section 5. The client has no server access. |

## 2. How the process is wired

- NSSM service: Application `node.exe`, AppParameters `next start -p <port>`, AppDirectory = the checkout. Node 22.
- Restart behaviour (NSSM defaults, not customised): AppExit Default = Restart, AppRestartDelay 0, AppThrottle 1500 ms. If node exits for any reason it is relaunched within about 2 s, in a loop.
- Logs: an out log and an err log; AppRotateFiles = 1, so every service start rotates the previous pair to a timestamped file. A burst of rotated files seconds apart = a crash loop.
- The IIS site for the dashboard hostname contains ONLY a `web.config` with one URL Rewrite rule that proxies everything to the local Node port. ARR proxy is enabled server-wide. IIS runs no Node code for this site, so **recycling the app pool, `iisreset` or touching web.config does not restart or reload Next.js**. Only the NSSM service does.
- Config: a git-ignored `.env.local` in the checkout (survives `git reset --hard`). `NEXT_PUBLIC_*` values are inlined at build time, so changing one (task 5558) needs rebuild + restart; server-only values are read at process start (restart).

State on 2026-10-24: checkout at a release tag, the live process matches the build on disk (process start time is after the `.next/BUILD_ID` write time). The local health URL and the public `/login` URL both answered 200.

## 3. The silent failure modes, and the order that avoids them

1. Copy/pull without rebuild: nothing changes. `next start` serves whatever is in `.next`.
2. Rebuild without restart: the running node keeps the OLD build in memory and keeps serving it. Nothing errors. (The err log fills with `Failed to find Server Action "..." ... older or newer deployment` while clients hold pages from the other build.)
3. Restart while `.next` is missing or half-written: NSSM crash-loops node every ~2 s until the build finishes (errors `Could not find a production build in the '.next' directory` and `ENOENT ... prerender-manifest.json`). A crash during deploy has also left the site at 502 once.

Correct order: fetch + checkout -> `npm ci` -> `npm run build` (the old process keeps serving while `.next` is rebuilt in place) -> `nssm restart` -> health check. A restart is cheap (Ready in ~1.5 s); the build takes about a minute.

## 4. How a release actually happens today (and the one trap)

Automated path: an hourly scheduled task on the dev server runs a build agent. Per run: compare `git ls-remote` of the frontend repo `main` with a `.last-commit` file; if changed: bump patch version, commit + tag `vX.Y.Z` and push it back to the repo; then over SSH to prod: `git fetch --tags`, `git reset --hard <tag>`, `npm ci --no-audit --no-fund`, `npm run build`, and in a `finally` always restart the NSSM service; health-check the public `/login` URL (up to 12 x 10 s); on failure roll back to the previous tag and keep `.last-commit` so the next hour retries. Status is written to a `build-status.json`, logs to a `build-logs` folder.

Manual path (same sequence, on the prod host): `git fetch --tags <authenticated url>` (never store the token in the remote) -> `git reset --hard <tag>` -> `npm ci --no-audit --no-fund` -> `npm run build` -> restart the service -> verify (section 6). Do it while `build-status.json` says `idle`, or disable the scheduled task for the duration; the agent's lock file does not know about manual work. Rollback = the same sequence on the previous tag.

**Trap - which repo line gets deployed.** The agent deploys the main line of one repo, while the client works in a separate repo under the client's own account whose `main` has moved on and forked. So merging a dependency bump on the client's repo alone deploys nothing: the agent never sees it. The bump must land on the line the agent deploys (or the agent must be re-pointed first); that is a decision for the owner, not made here.

## 5. Credentials (pointers only)

- Production host admin access and the GitHub accounts/PATs for the client repos are stored in the vault.
- The build agent keeps its own copy of the credentials it needs. If one is rotated, update the agent's copy too or the hourly deploy fails (and retries every hour).
- Client side: client staff hold the GitHub repos and the database service; the IIS/Windows environment is Jengo's alone.

## 6. Re-verify in two minutes (read-only)

On the prod host (PowerShell):
- Check the service state and start mode with `Get-CimInstance Win32_Service`.
- `nssm get <service> AppParameters` (output is UTF-16, strip NULs if piping).
- Compare the node process creation date with the `.next/BUILD_ID` write time: the process start must be AFTER the BUILD_ID write or the live process is stale.
- `npm ls next` in the checkout and `git describe --tags`.
- Tail the err log.

From anywhere: `curl -sSI https://<dashboard-host>/login` (200, `x-powered-by: Next.js`).

## 7. Found while verifying (not changed)

1. The err log held middleware `fetch failed` stacks from the auth backend call. Unrelated to supervision; noted so nobody mistakes them for a restart problem.
2. General lesson: bind `next start` to <ip-address> (`-H <ip-address>`) when an IIS/ARR rewrite fronts it, and verify with an external probe that the raw Node port is not reachable.
