---
title: Task 4002 (MCP server for the meeting tool) built as PR #48 - fetch forwards X-Api-Key across redirects, and a two-run trick for real end-to-end verification of key-gated APIs
source: JengoWork board 6, task 4002 todo session, 2026-09-23/24, <github-org>/jengo-live-meeting PR #48
type: pattern
date_integrated: 2026-09-24
tags: [jengo-live-meeting, mcp, api-key, fetch, redirect, npm, better-sqlite3, e2e-verification, devDependencies]
relevance_to_jengo: any "wrap our REST API as an MCP server" ticket, and any client that sends a long-lived key with fetch()
---

# Building the read-only meeting MCP server: what turned out to matter

Follow-up to [[jengo-live-meeting-mcp-server-thin-wrapper-triple-overlap-save-note-write-fork-4002]]
(the refinement). The refined scope held: four tools over endpoints already on the read-key
allow-list, zero server changes. Shape that worked: `mcp/client.js` (GET-only HTTP, all error
mapping), `mcp/tools.js` (handlers return plain data, no transport), `mcp/server.js` (registers
them on stdio). A remote HTTPS transport later only touches server.js.

## Findings worth reusing

1. **fetch() forwards custom auth headers across a cross-origin redirect.** Measured on Node 24
   with two local servers: `Authorization` was stripped at the redirect target, `X-Api-Key` arrived
   intact. Any client that sends a key in a custom header must use `redirect: 'manual'` (or
   `'error'`) and treat 3xx as an error; a wrong base URL is precisely how a redirect happens. The
   "redirect not followed" test needs a REAL second server that must receive nothing - asserting on
   the first server's own log proves nothing (the first version of my test did exactly that).
2. **Verify a key-gated API for real with two runs of the same app.** Minting needs a session, the
   gate needs IAM on. Run 1: IAM off, `POST /api/api-keys` mints (and `DELETE` revokes) keys. Run 2:
   same DB, `IAM_ISSUER` set to a dead URL so the gate is enforced without any IAM round trip; the
   minted key now really passes the gate, the revoked one really gets 401. Kill each server by its
   own child handle, never by image name.
3. **npm runs `node-gyp rebuild` implicitly when a package has `binding.gyp` and no install script.**
   better-sqlite3 13.x ships win32-x64 prebuilds but still has binding.gyp, so `npm install` on a
   Windows worktree without build tools dies in gyp. `npm install --ignore-scripts` works and the
   prebuild loads at runtime. Sibling worktrees (4014) were installed this way.
4. **`npm install` rewrites package.json's `—` escape into a literal em dash**, and so does an
   Edit-tool call whose new_string contains `—` (the tool decodes the escape). Always `git diff
   package.json` after an install; restore with a byte-level replace, not another Edit.
5. **A devDependency can flip to non-dev in the lockfile.** Adding `zod` as a dev dependency made
   the lock list it as prod, because `openai` (prod) has an optional peer on it and the peer is now
   present. Harmless (one small package) but check `packages[...].dev` in package-lock.json before
   claiming "prod install is unchanged". The SDK itself stayed dev-only (`deploy_update.py`
   uploads an explicit file list and runs `npm install --omit=dev`).
6. **Config problems belong in the tool result, not only at startup.** A stdio server started by
   Claude Code has its stderr buried; a missing/foreign/revoked key returned as `isError` text shows
   in the conversation. Start anyway, warn on stderr (never the key), and scrub the key out of every
   error string as a second line of defence.
7. **Id consistency across tools:** the past-meetings endpoints key on the transcript filename, but
   search segments carry both a DB `meetingId` and `meetingFile`. Emit `meetingFile` as the id in
   search results so a hit can go straight into get_transcript (there is a test for this hand-off).

## Environment noise, not ours

`test/iam-only.test.js` passes all 5 assertions then crashes at teardown on Windows/Node 24
(`Assertion failed: !(handle->flags & UV_HANDLE_CLOSING)`), reproducibly on an unrelated
worktree; Linux CI is green. Do not chase it when running `npm run test:unit` on this host.

## Connections

- [[jengo-live-meeting-api-key-auth-live-but-no-key-ever-minted-4000]] - live verification on the
  shared server still needs a key a signed-in human mints.
- [[jengo-live-meeting-mcp-tools-3929-sibling-of-3710-scoped-dependent]] - 3929 (start/stop/summary)
  and 3441 (MCP half) must extend this server, not add a second one.
- [[chatgpt-app-mcp-facade-pattern-2991]] - the remote-transport half, deliberately left out here.

## Update 2026-09-24 - reviewer-side variant: ONE app run is enough (PR #48 review, task 4002)

The review session re-verified PR #48 against the real app without the two-run trick, in one script
(kept outside the repo). What it needed, so the next reviewer does not rediscover it:

- **Forge the session instead of running IAM off.** With `IAM_ISSUER` set to a dead URL (gate on)
  and `SESSION_SECRET` set explicitly, sign a cookie yourself: payload
  `{sub, name, provider:'iam', tenantId:null, exp}` -> base64url, then HMAC-SHA256 with the secret,
  cookie `jm_session=<data>.<sig>` (same recipe as `signSession` in server.js). That cookie mints the
  key (`POST /api/api-keys`), creates a live room (`POST /api/meetings`), and later revokes the key
  (`DELETE /api/api-keys/:id`) - the whole lifecycle in a single app process.
- **The app will not boot without `OPENAI_API_KEY`** (the OpenAI client is constructed at import).
  A dummy value is fine when nothing calls the model. Deleting it from the child env, as I first did,
  gives a silent ECONNREFUSED loop unless you print the child's log on failure.
- **Seed a transcript** (front matter + `**[hh:mm:ss] Name:**` lines + a `.drafts.json` with an
  `items[]` action) into `JENGO_TRANSCRIPTS_DIR`; the boot backfill and `ensureFresh` index it, so
  past-meetings, search and action-items all have real rows.
- **The SDK client import from outside the repo:** `@modelcontextprotocol/sdk` uses an `exports` map,
  so `require('<repo>/node_modules/@modelcontextprotocol/sdk/client/index.js')` fails. Use
  `createRequire('<repo>/package.json')('@modelcontextprotocol/sdk/client/index.js')`.
- Result on PR #48: 17/17 checks (all four tools, live room, unknown id, revoked key, missing key,
  POST with the key -> 403, key absent from app log and MCP stderr). Two non-blocking gaps only
  visible when reading the server side next to the tool text: `listMeetings(db, 200)` caps
  ended meetings at 200, and `/api/search` quotes the query as an FTS phrase, so a multi-word query
  is an exact-phrase match; neither is mentioned in the tool descriptions.
