---
title: Git-Bash mangles Unix-absolute-path-looking env var values; shared-host file locks need routing around, not killing
source: 2026-08-16 task 423 (Coaching Platform, coach-i18n)
type: pattern
date_integrated: 2026-08-16
tags: [orchestration, verification, msys, git-bash, windows, shared-host, dotnet-build, vite]
relevance_to_jengo: Live verification (local dotnet run + vite build) on this orchestration host hits two distinct, easy-to-misdiagnose environment quirks that both look like application bugs at first.
---

# Git-Bash mangles Unix-absolute-path-looking env var values; shared-host file locks need routing around, not killing

## Core Claims
1. Passing `YYS_BASE=/ npm run build` (or any `KEY=/some/value` inline env-var prefix whose value is a bare `/` or Unix-style absolute path) through this host's Bash tool silently mangles the value before it reaches Node — Vite's `base` config ended up as `/Program Files/Git/`, not `/`. This produced a built `index.html` referencing `/Program Files/Git/assets/...`, which 404s everywhere, with zero error at build time — the failure only surfaces later as a blank React root (`<div id="root"></div>` with no content) and 404s in the browser console.
2. This is the same MSYS/Git-Bash automatic path-conversion behavior already known to mangle inline `curl -d` JSON bodies containing em-dashes (see `taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md`) and to make `GH_TOKEN` silently override `gh auth switch` — but this is a *different trigger*: it fires on an **env-var value**, not a command-line arg or a stored credential, whenever that value looks like a bare Unix absolute path (`/`, `/foo/bar`) being handed to a **non-MSYS binary** (node/npm/vite here).
3. Separately: `dotnet build` on this shared host can fail with `MSB3027`/`MSB3021` ("cannot copy … the file is locked by: Coach.Api (16268)") when an **unrelated, already-running process from a different session or prior worktree** holds `bin/Debug/.../*.dll`/`*.exe` open. This is the same class of problem as `shared-host-dev-server-port-squatting.md` (foreign process squatting a resource this session needs) but for **file locks**, not TCP ports.

## Mechanism
- Git-Bash (MSYS2) rewrites any argument or env-var value that looks like a POSIX absolute path into its Windows equivalent before exec'ing a non-MSYS child process, so it can "help" tools expecting Windows paths. A literal `/` or `/foo` value meant to stay literal (a URL base path, a JSON body fragment) gets silently rewritten instead.
- The fix is the standard MSYS escape hatch: prefix the command with `MSYS_NO_PATHCONV=1`. Confirmed fix: `MSYS_NO_PATHCONV=1 YYS_BASE=/ npm run build` produced the correct `base: "/"` and correct asset URLs.
- The dotnet file-lock is not a bug in the code being verified — it's simply that this Windows box runs many concurrent Jengo sessions/worktrees, and a prior session's `dotnet run` (or a leftover from an earlier abandoned WIP) can still be listening/holding a lock long after that session ended.

## Implications for Jengo
- Before assuming a blank-page / 404-asset symptom during local Vite/npm verification is a real app bug, check whether any inline env-var value passed to the Bash tool looks like a bare absolute path — re-run with `MSYS_NO_PATHCONV=1` prefixed before debugging further.
- When `dotnet build`'s error is specifically an `MSB3027`/`MSB3021` file-copy failure naming a `.exe`/`.dll` "locked by" a named process: do **not** `taskkill` that process (same rule as port-squatting — it may be another session's live worktree). Route around it instead: `dotnet build -o <scratch-dir>` (e.g. `C:/temp/<name>_build_<taskId>`) builds into a fresh, unlocked directory and still proves the source compiles cleanly — sufficient for the VERIFICATION GATE even though it can't produce a runnable local exe in the original `bin/`.
- To actually *run* the app locally for a Playwright check when `bin/` is locked, `dotnet run` (not `build`) from the project directory works fine even with a stale locked `bin/Debug/*.exe` sitting there, because `dotnet run` builds to its own transient location — only `dotnet build`'s explicit copy-to-`bin/` step collides with the foreign lock. Confirmed: `dotnet build -o <scratch>` failed to copy in-place but `dotnet run` (no `-o`) launched fine on a fresh port moments later.

## Connections to Existing Knowledge
- Sibling to [[shared-host-dev-server-port-squatting]] — same "don't kill a foreign process on this shared host, route around it" principle, applied to file locks instead of TCP ports.
- Sibling to [[taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43]] and `gh-token-env-var-overrides-gh-auth-switch-per-bash-call` — same MSYS/Git-Bash root cause family, different trigger surface (env-var value vs. curl arg vs. stored token).

## Actionable Takeaways
1. Any inline `KEY=/value` env-var prefix passed to a non-MSYS binary via the Bash tool on this host: prefix with `MSYS_NO_PATHCONV=1` up front rather than debugging the symptom after the fact.
2. A `dotnet build` "file locked by: <ProcessName> (<pid>)" error on this shared host is infrastructure noise, not a code defect — verify with `-o <scratch-dir>` instead of killing the named process.
3. If a locked `bin/` blocks producing a runnable local build, `dotnet run` (skipping the explicit `build`/copy step) still works — use it directly for live verification.

## Update 2026-08-22 (task 416, PR #18 review): the mangled build reached a committed PR, not just a local dev-verification run
This same repo, this same mangling mechanism — but this time an *implementer session* actually
`git commit`-ed the mangled `wwwroot/index.html`/asset bundle straight into a PR, not just hit it
as a transient local-verification false positive. Every asset URL in the shipped build read
`/Program Files/Git/coaching/assets/...` instead of `/coaching/assets/...` — this would have
produced a blank production page (all JS/CSS 404) had the PR merged as-is. The implementer's own
`AGENT_PROGRESS.md` entry claimed "frontend `tsc --noEmit` + `vite build` clean" — true as far as
it went (the build *did* succeed, exit 0, zero errors) — but a clean exit code says nothing about
which `base` path baked into the output; the corruption is silent at build time and only shows up
by actually reading the committed `index.html`.
- **Why a code review caught it and the implementer's own verification didn't**: the implementer's
  live end-to-end check ran the app locally (probably via `dotnet run` serving the dev-configured
  base, or a browser hitting `localhost` directly where the leading-slash asset paths coincidentally
  still resolve against the dev server's own root) — the broken *production* base path only bites
  once IIS serves the app under its real `/coaching/` sub-path mount. A local smoke test can pass
  clean while the exact artifact being committed is broken for its real deployment target.
- **How it surfaced this time**: not a fresh build attempt at all — resolving a `git merge`
  rename/rename conflict on the `wwwroot/assets/*.js` files (a same-day sibling PR had also
  rebuilt the frontend) forced a full frontend rebuild to regenerate the wwwroot output, and diffing
  the regenerated `index.html` against the PR's own committed one surfaced the corrupted path
  immediately.
- **Fix applied**: rebuilt via the **PowerShell tool**, not Bash/Git-Bash at all, with `YYS_BASE`
  explicitly unset (`Remove-Item Env:\YYS_BASE`) — `vite.config.ts`'s `deployBase()` then reads
  `basePath: "/coaching/"` straight out of `tools/deploy.config.json` via Node's `fs.readFileSync`,
  which is immune to MSYS argv/env mangling since it's a JSON file read, not a shell-passed value.
  `MSYS_NO_PATHCONV=1 YYS_BASE=/coaching/ npm run build` (the escape hatch from the mechanism
  section above) would also work, but skipping Git-Bash for the build step entirely is simpler and
  removes the whole failure class for any future rebuild in this repo.

### Generalized takeaway
When a merge-conflict resolution (or any other reason) forces a rebuild of a **committed** generated
artifact (wwwroot bundle, compiled dist, etc.) in *any* repo whose deploy convention involves a
non-root `base`/sub-path mount: don't just trust the build's exit code — read the regenerated
`index.html` (or equivalent entry file) and confirm the base path is the real deploy-time one, not a
dev default or a Git-Bash-mangled Windows path. This is a one-line, near-zero-cost check
(`grep`/`cat` the file) worth doing on every such rebuild in this repo family, not just when
something already looks broken.

## Update 2026-09-16 (task 3532, TaskManager): the "don't kill, route around" rule assumed the locked process is FOREIGN — verify that assumption before applying it

Resuming an abandoned-but-pushed WIP worktree (`taskmanager-3532`, i18n task — see
[[worktree-pending-diff-prior-session]] and
[[live-concurrent-worktree-detection-via-repeated-diff-growth]] for how it was confirmed
genuinely idle rather than a live concurrent session), `dotnet build`
failed with the exact `MSB3027`/"file is locked by: TaskManager.Api (11620)" signature this
doc already documents. The existing guidance above ("don't taskkill it, it may be another
session's live worktree, route around with `-o <scratch-dir>`") is correct as a DEFAULT, but
it silently assumes the locked binary belongs to a *different* worktree than the one you're
building in — that assumption is checkable, not something to take on faith:

```
tasklist //FI "PID eq <pid>"
wmic process where "ProcessId=<pid>" get CommandLine
```

If the `CommandLine`'s executable path is `bin\Debug\...` **inside the exact worktree you are
currently building** (not a sibling worktree, not the base repo), the process is not foreign —
it's a leftover local dev server from an EARLIER session that worked this same task and never
tore it down cleanly (confirmed: same worktree, same `TaskManager.Api.exe`, left running after
a live-browser verification step). Killing it by its specific PID is then safe and correct —
routing around it with `-o <scratch-dir>` forever isn't a real fix here, since a real runnable
local instance (needed for the VERIFICATION GATE's live check, or just a normal `dotnet build`
producing `bin/`) still needs that lock released eventually.

**Refined rule:** before choosing between "route around" (foreign process, per the original
guidance above) and "kill by PID" (own worktree's own leftover process), always resolve the
locked PID's executable path first. Same-worktree path → safe to `taskkill //F //PID <pid>`
(never by image name — a broad kill still risks a genuinely different concurrent session's
same-named process elsewhere). Different-worktree/unclear path → fall back to the original
"route around, don't kill" guidance. This also tends to catch a second, related loose end worth
checking at the same time: a leftover locked process from an earlier session in the SAME
worktree is a strong hint that session also left an uncommitted stray edit behind (here: a
`ClaimTypes.Role, "taskmanager:admin"` dev-bypass claim added to `Program.cs` for that same
live-browser check, never reverted) — `git status --short` the worktree once the lock is
cleared and scrutinize any unrelated-looking uncommitted diff before building on top of it.
