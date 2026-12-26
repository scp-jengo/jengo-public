# TaskManager: `dotnet run` silently ignores ASPNETCORE_URLS/--urls, always binds 5230

**Repo:** <github-org>/taskmanager (`TaskManager.Api`)

**What happened:** setting up an isolated local dev instance for a real Playwright
verification (task 1734), `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:5901
dotnet run -c Debug --no-build` (and separately, `dotnet run --urls http://<ip-address>:5901`) both
started the server on `http://localhost:5230` instead of the requested port — the env var/flag
was silently ignored, no warning.

**Root cause:** `TaskManager.Api/Properties/launchSettings.json` hardcodes
`"applicationUrl": "http://localhost:5230"` on its only profile (`http`), and `dotnet run`
applies that launch profile by default. The launch profile's `applicationUrl` takes precedence
over `ASPNETCORE_URLS`/`--urls` in this SDK's behavior — there's no error, it just binds 5230.

**Why this matters for concurrent orchestration:** [[worktree-pending-diff-prior-session]]/
live-concurrent-worktree-detection knowledge already covers *file*-level collisions between
concurrent sessions on this shared host: this is the *port*-level equivalent. Two sessions each
trying to stand up their "own isolated port" for a Playwright check via plain `dotnet run` will
both silently collide on 5230 regardless of what port each one asked for — AGENT_PROGRESS.md
history in this repo shows "own port 5230" reused across at least two unrelated prior sessions'
verification write-ups, which reads like intentional port choice but was actually every session
independently hitting this same override.

**Fix:** don't use `dotnet run` for an isolated verification instance in this repo. Build once
(`dotnet build -c Debug`), then run the compiled DLL directly, which does NOT read
`launchSettings.json`:
```
dotnet bin/Debug/net10.0/TaskManager.Api.dll --urls http://<ip-address>:<port>
```
(`ASPNETCORE_ENVIRONMENT=Development` and `ConnectionStrings__Default=...` as env vars still
work normally with this form — only the launch-profile-driven URL binding is bypassed.)

**How to apply:** any future session standing up a throwaway local instance of TaskManager.Api
for a real-browser check should use the built-DLL invocation above, not `dotnet run`, and should
still verify the port bound successfully (`netstat -ano | grep <port>`) before trusting it.
Likely applies to any other repo in this ecosystem whose `launchSettings.json` also hardcodes a
single profile's `applicationUrl` — worth the same one `cat .../launchSettings.json` sanity
check before assuming `--urls`/`ASPNETCORE_URLS` will be honored.

**Update 2026-09-19 (task 3729):** a simpler fix than the built-DLL workaround also works and
is one flag away from the command that fails: `dotnet run --no-build -c Debug --no-launch-profile
--urls http://<ip-address>:<port>` — `--no-launch-profile` is exactly the flag that tells `dotnet
run` to skip `launchSettings.json` entirely, so `--urls` (or `ASPNETCORE_URLS`) is honored with
no need to locate/invoke the built DLL by hand. Separately confirmed: passing `--environment
Development` as a `dotnet run` CLI argument did NOT set the ASP.NET Core environment (the
startup log still printed `Hosting environment: Production`, which silently disables the
`Auth:DevUser` dev-login bypass gated on `IsDevelopment()`) — only the `ASPNETCORE_ENVIRONMENT=
Development` env var actually works. Also hit the port-collision this doc already predicts: 5230
was already held by another process on this shared host on first attempt (unrelated to this
doc's launchSettings.json cause — this was a genuine second listener), confirming an unrelated
port (not 5230/5231/5233 etc. already claimed by sibling sessions' verification runs) is safer;
5399 was free. Full working invocation used for a live Playwright check:
```
ASPNETCORE_ENVIRONMENT=Development GitHub__Token=<token> \
  dotnet run --no-build -c Debug --no-launch-profile --urls http://<ip-address>:5399
```
