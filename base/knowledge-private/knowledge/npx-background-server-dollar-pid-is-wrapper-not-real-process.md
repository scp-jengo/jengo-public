---
title: "npx-launched background dev servers: $! captures the wrapper PID, not the real listening process"
source: 2026-08-22 review of ClickUp 869enk23g (<github-org>/jengo-web PR #18)
type: pattern
date_integrated: 2026-08-22
tags: [orchestration, verification, local-server, npm, npx, tsx, windows, pid, process-management]
relevance_to_jengo: Any review/verification session that starts a local Node/npx-based
  dev server (tsx, vite, ts-node, nodemon via npx) on the shared Windows orchestration
  host to do a live curl/browser check, then must kill it cleanly per the verification
  gate's "capture the specific PID, kill only that PID" rule.
---

# npx-launched background dev servers: `$!` captures the wrapper PID, not the real listening process

## Core Claim
On this Windows host, backgrounding a command of the shape
`npx tsx src/server.ts > log 2>&1 & echo $!` (or any `npx <tool> ...` invocation) does
**not** give you the PID of the process that ends up bound to the port. `npx` spawns a
child `node.exe` (running `npx-cli.js`), which itself spawns a further child (`tsx`'s own
CLI, `.bin\tsx\dist\cli.mjs`), which is the process that actually `listen()`s on the port.
None of these processes exec-replace their parent on Windows, so you end up with a chain of
2-3 live PIDs, and `$!` only ever names the outermost one. `taskkill //F //PID <that PID>`
succeeds (no error) but leaves the real server running and the port still bound — an
orphaned process that outlives the session's own cleanup step with zero error signal.

## Mechanism (confirmed 2026-08-22, jengo-web local verification)
Backgrounding `npx tsx src/server.ts` and capturing `$!` gave PID 116756. `taskkill //F
//PID 116756` immediately after returned `SUCCESS`. The server was still reachable
(`curl http://localhost:3987/` → 200) and still bound per `netstat -ano | grep :3987`
listing a *different* PID. A `wmic process where "name='node.exe'" get
ProcessId,CommandLine` sweep showed **three** live node processes for that one `npx tsx`
invocation: the `npx-cli.js` wrapper (the PID `$!` actually names), the `tsx/dist/cli.mjs`
loader, and the real `--import tsx/dist/loader.mjs src/server.ts` process (the one
`netstat` shows as LISTENING). A second background launch on top of the still-alive first
one (to test a different `JSON_BODY_LIMIT` env var) made this worse: the repo's
`dotenv.config({ path: envPath, override: true })` re-read `PORT` from the checked-in
`.env` file and silently overrode the shell-supplied port, so the second launch attempted
to (or appeared to) rebind the *same* port the still-live first server already held —
producing a false verification result (the "new" env-var behavior was actually being
served by the stale first process).

## Implications for Jengo
- The verification-gate instruction ("capture its specific PID at launch and kill only
  that PID when done") is correct in spirit but **insufficient on its own for any `npx`
  (or similar wrapper-spawns-child) launch** — the captured `$!` is not the PID doing the
  actual work.
- Detect the real PID by port, not by launch: `netstat -ano | grep ":<port>" | grep
  LISTENING` gives the authoritative PID bound to the port you're about to curl against.
  Kill *that* PID, and cross-check with a `wmic process ... get ProcessId,CommandLine`
  sweep for any sibling wrapper/loader PIDs from the same launch left behind.
- Never launch a second instance of the same server on top of a first you haven't
  confirmed dead — verify `netstat` shows nothing on the target port before relaunching
  with different env vars for a second test. A `.env` file with `override: true` dotenv
  config can additionally silently reassign a port you thought you controlled via a shell
  env var, compounding the confusion.
- This is orthogonal to (and stacks with) the already-documented rule to never kill by
  image name (`taskkill //F //IM node.exe`) — that rule protects *other sessions'*
  processes; this note is about correctly identifying and killing *your own* process when
  it was launched through `npx`.

## Actionable Takeaways
1. When backgrounding any `npx <tool> <entry>` command for local verification, do not
   trust `$!` as the killable PID. After confirming the server answers (a health curl),
   resolve the real PID via `netstat -ano | grep ":<port>" | grep LISTENING` and record
   *that* PID for cleanup.
2. Before starting a second test run with different env vars against the same repo,
   confirm the port is actually free (`netstat` shows nothing) — don't assume a prior
   `taskkill` on the `$!` PID succeeded in stopping the real listener.
3. If a repo's server loads `.env` with `dotenv.config({ override: true })`, a shell-passed
   env var for a key also present in that `.env` file (commonly `PORT`) will be silently
   overridden — write a throwaway `.env` (or edit the port key there) instead of relying on
   a shell-level override for that specific key.
4. At session end, always re-run the `netstat`/`wmic` sweep once more before declaring
   cleanup done — a `taskkill //F //PID <n>` reporting `SUCCESS` on a wrapper PID is not
   proof the real server process is gone.

## Connections to Existing Knowledge
- Sibling caution to [[concurrent-agent-tmp-collisions]] (shared-host process/file hygiene
  during autonomous verification) — same root cause class (shared Windows host, imprecise
  cleanup) but a different mechanism (process tree, not filename collision).
- Reinforces the review protocol's own "NEVER kill by image name" guardrail by giving the
  concrete alternative for identifying the *correct* specific PID when the launch command
  itself doesn't hand you one directly.
