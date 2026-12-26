---
title: Windows tmux-equivalent — detached ConPTY-host child process for session persistence across a Node backend restart
source: JengoWork task 1478 (Jengo Cloud Workspace, board 31), 2026-09-05
type: pattern
date_integrated: 2026-09-05
tags: [windows, conpty, node-pty, session-persistence, detached-process, named-pipe, jengo-cloud-workspace]
relevance_to_jengo: reusable architecture for any Node/Electron app on Windows that owns
  long-running interactive processes (terminals, REPLs, dev servers) and needs them to survive
  the owning process restarting — directly reusable for jengo-desktop and any future
  workspace/portal-style product.
---

# Windows tmux-equivalent: detached ConPTY-host process + named-pipe reconnect

## Core Claims

1. On Linux, `tmux`/`screen` solve "my terminal session must survive my controlling process
   dying" by running the session in a persistent server process the client reattaches to.
   Windows has no equivalent primitive, but the same architecture is trivially buildable in
   plain Node: spawn ONE detached child process PER SESSION that owns the pty
   (`@homebridge/node-pty-prebuilt-multiarch` / ConPTY), and have the main process reconnect to
   it over a named pipe after a restart.
2. The three ingredients that make a Node child process survive its parent exiting on Windows:
   `detached: true`, `stdio: "ignore"` (no stdio pipe tying its lifetime to the parent), and
   `child.unref()`. `windowsHide: true` additionally suppresses a console-window flash for the
   plain `node.exe` host (ConPTY itself never shows a window regardless — that part is
   unchanged whether the pty lives in the main process or a child).
3. A named pipe (`\\.\pipe\<name>` on Windows, a unix socket path on posix — `net.createServer`
   handles both transparently) is a raw bytestream with NO message framing, unlike a
   browser WebSocket. Anything beyond "relay raw bytes in both directions" (resize commands,
   kill signals, exit notification) needs an explicit framing protocol on top, or a resize
   command sent right as a TCP chunk boundary falls can be corrupted/misread as pty input.
   A minimal frame = `[1-byte type][4-byte big-endian length][payload]` is enough; a streaming
   reader buffers partial frames across `data` events using `Buffer.subarray` views (no
   quadratic copy cost — don't use `Buffer.concat` + `slice` per byte received).
4. Discovery/reattach: the parent keeps a per-session registry file (JSON: id, pipe path, pid,
   owner, created — updated in place by the CHILD when its state changes, e.g. on exit) in a
   well-known directory. On startup, the parent globs that directory and tries connecting to
   each pipe with a short retry budget; a successful connect means the session is still alive
   and the child immediately replays its retained in-memory scrollback as the first frame(s) —
   this single mechanism serves BOTH "browser tab reconnects mid-session" and "backend process
   itself restarted" with no special-casing needed. A failed connect means the child is truly
   gone (most commonly after a full machine reboot, which even detached child processes do not
   survive) — clean up the stale registry entry rather than showing a dead session in the UI.
5. Scrollback-to-disk (append-only, periodically trimmed to a cap rather than rewritten on
   every write) is a distinct, complementary durability layer from the in-memory replay buffer
   — it survives the CHILD process itself dying unexpectedly (crash without a graceful exit),
   which the in-memory buffer cannot. Both are worth having; neither alone is sufficient.

## Architecture / Mechanism

```
Browser (xterm.js) --ws--> Main process (server.js)
                                |  createTerm(): spawn detached child, connect via net.connect(pipe)
                                |  reattachSessions(): on startup, glob registry dir, reconnect
                                v
                        Named pipe (framed: D=data, R=resize, K=kill, X=exit)
                                |
                                v
                     Detached child (session-host.js)
                       owns the real pty (ConPTY)
                       in-memory scrollback buffer (capped, replayed to new connections)
                       append-only scrollback log on disk (capped, trimmed periodically)
                       registry JSON file (id, pipe, pid, owner; updated on state change)
```

## Implications for Jengo

- Any future "make session X survive a redeploy" ask on a Node-based product (jengo-desktop,
  jengo-web, a future workspace/portal variant) should reach for this exact shape rather than
  re-deriving it: one detached child per unit-of-persistent-state, a small framed IPC protocol,
  a registry directory for discovery, disk-backed durability as a secondary layer under the
  primary in-memory-replay-on-reconnect mechanism.
- The explicit limitation is worth stating up front in any task/PR that uses this pattern: it
  solves "the owning process restarts" (deploy, crash), NOT "the machine reboots" — that would
  need a real OS-level service/scheduled-task per session, a materially bigger and more
  operationally risky lift, and should not be silently assumed as in-scope.
- Verification for this class of change doesn't need a browser: a scripted HTTP+WebSocket
  client driving the real server process (create session → assert output → SIGKILL the server
  → confirm the child process independently survives via `process.kill(pid, 0)` → start a
  second server instance → confirm reattach + scrollback + a NEW command still working in the
  SAME shell, proving continuity rather than a fresh respawn) is strictly more informative than
  a browser click-through, since it can directly assert on process survival, which a browser
  test cannot see at all.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — same repo; this task's PR
  stacks on the same `feature/foundation` branch convention documented there.
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — same family of
  "verification doesn't require what it looks like it requires" pattern, applied here to
  process-survival assertions instead of transient Playwright installs.

## Actionable Takeaways

- When a task asks for "X survives a restart" on Windows/Node, default to detach+reconnect over
  a heavier solution (a real Windows service, a job-object-based supervisor) unless the task
  explicitly needs reboot-survival too — the lighter mechanism is a few hundred lines and fully
  testable without any real deploy.
- Always test the actual restart, not just the code review: hard-kill the parent process
  mid-session (`SIGKILL`, not a graceful shutdown) in verification, since a graceful-shutdown
  path can mask a bug that only a real crash/deploy-kill would expose.
