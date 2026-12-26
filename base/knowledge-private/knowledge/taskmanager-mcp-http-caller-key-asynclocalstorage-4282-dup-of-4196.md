# TaskManager 4282: /mcp acts as the caller's key (AsyncLocalStorage), duplicate of refined 4196

Date: 2026-09-25. Repo: <github-org>/taskmanager, PR #177 (in review). Predecessors: 4083/4084/4127 PRs, 4196 (same fix, refined, no PR).

## What was wrong
`McpProxyController` validated "any valid tm_ key" then the Node MCP service called the API with its own
NSSM env key. A read-scoped key through the HTTP connector therefore had the service key's (admin) reach; every
action was logged under the service user. Stdio mode always used the caller's own key.

## Fix pattern (reusable for any stateless MCP HTTP server that fronts an authenticated API)
- Proxy sets `Authorization: Bearer <validated token>` explicitly on the upstream request (do not add Authorization
  to the copy-through header allowlist; a client-supplied second identity header must not survive).
- Node HTTP handler: `AsyncLocalStorage.run({apiKey}, async () => { await server.connect(t); await t.handleRequest(...) })`.
  The MCP SDK invokes tool callbacks inside that async chain, so the module-level `api()` helper reads the key from
  the store: zero edits at 27 call sites and no key plumbing through module-level helpers (fetchStatuses/putBoard
  also call api()). A per-POST closure would have needed all of those threaded.
- Fail closed: HTTP mode has no fallback key; no caller key = 401 before any McpServer is built; the env key is
  ignored (log a NOTE so an old NSSM env var is not a mystery). Stdio keeps the env key.
- Proof that ALS isolates: 30 interleaved calls from 3 callers against a fake API with random latency, each call
  encodes its caller in the task id; assert auth header == that caller's key. Plus red run on the old index.js.

## Verification recipe that worked
1. xUnit: WebApplicationFactory + `Mcp:BackendUrl` config knob pointing at the repo's `TestHttpEndpoint` (real local
   HTTP listener); capture Authorization + header names via `CaptureHeader`.
2. Node `node --test`: spawn the real `node index.js` in HTTP + stdio mode against a fake API.
3. Real stack, throwaway SQLite: seed one unscoped agent key with python sqlite3 (Users + ApiKeys, token hash =
   uppercase SHA-256 hex), start API dll with `Mcp__BackendUrl`, start Node with a BOGUS env key, mint the read-scoped
   key through the real `POST /api/apikeys`. Then repeat against the OLD index.js with the admin key as env key:
   the read key sees every board = the vulnerability reproduced on the real stack.

## Gotchas hit
- `WebApplicationFactory` fixtures can be disposed twice (sync + async); a non-idempotent member
  (`TestHttpEndpoint.Dispose` -> `_listener.Stop()` after Close) shows up as "Test Class Cleanup Failure
  ObjectDisposedException" while every test is green. Guard with `Interlocked.Exchange`.
- Node 24: `node --test test/` fails with MODULE_NOT_FOUND (treats `test/` as a module path); use plain `node --test`.
- A python `str.replace` with a NON-raw literal containing `\b` (meant for a JS regex) writes a backspace char
  (0x08) into the file; the assertion then fails for no visible reason. `cat -A` showed `^H`. Use raw strings or the
  Edit tool for regex-bearing patches (same family as bash-tool-quoted-heredoc-halves-backslashes).
- A scoped key writing to a board OUTSIDE its scope gets 404 (board invisible), not 403; assert either.
- A scoped key on its own board: create/comment need `create_comment`, update/status/archive need `full`; 403 text
  names the missing level.
- The connector's OAuth key is an admin PERSON's own unscoped key (MintConnectorKeyAsync), not an agent key. After
  this fix the connector acts and is logged as that person; server-side `IsAgent` gates (human-only lanes) no longer
  apply to it, only Node's own client-side pre-check remains.

## Process notes
- 4282 (found in adversarial review of 4083/4084/4127) duplicated 4196 (refined, full spec, no PR, not in a worktree).
  Board-list scan by title words ("mcp", "proxy", "connector") surfaced it. Implemented under the dispatched ticket
  using 4196's spec, cross-commented on 4196 to stop a second implementation. Agents cannot set `obsolete`.
- Deploy scripts must never carry credentials in plaintext; keep them in the vault and read them at run time.
- Deploy is manual and ordered: API first (build agent), then the Node service. Old API + new Node = 401 on
  /mcp; new API + old Node = still the old service-key behavior.

Related: taskmanager-mcp-board-tools-4084-put-upsert-http-identity-gap-local-seed.md,
taskmanager-mcp-server-3916-auth-header-audit-plus-apikey-agent-gating.md,
bash-tool-quoted-heredoc-halves-backslashes-use-write-tool.md (memory), duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated.md.
