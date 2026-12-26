---
title: jengo-live-meeting MCP meeting-control (3929) - opt-in write scope for API keys, a fake OpenAI via OPENAI_BASE_URL, and the 8.3 temp-path crash that kills a spawned server
source: task 3929 (PR <github-org>/jengo-live-meeting#54), 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [jengo-live-meeting, mcp, api-keys, scopes, node-test, windows, libuv, fs-watch, openai, testing]
relevance_to_jengo: the next task on the meeting tool's key layer (save_note, a notes scope, ChatGPT connector) repeats the scope design; any Node test that spawns server.js on this Windows host can hit the temp-path crash and looks like a broken server
---

# What shipped and the design call worth remembering

Task 3929 asked for an MCP server with start/stop/list/transcript/summary. The read-only
server already existed on develop (task 4002, PR #48; 3441, 4002 and 3929 are ONE server), so
the work was extending `mcp/`, not adding one. Check `git ls-remote --heads` and
`gh pr list --state all` for a sibling before building.

**Keys were read-only by design** (`lib/api-keys.js`: "a scope for it exists in the schema, but
nothing grants it yet"), and start/stop are writes. Instead of loosening every key, add an
**opt-in scope**:

- `parseScopes(requested)` -> `'read'` (default) or `'read,meetings'`; `read` is implied; an
  unknown scope returns `null` and the route answers 400, so a typo can never mint a different key.
- `allows(scopes, method, path)`: reads need `read`; writes are refused for everyone EXCEPT an
  explicit `CONTROL` list (`POST /api/meetings`, `POST /api/meetings/:id/end`) and only with
  `meetings`. Any other write (notes, settings, minting keys) stays refused for any key.
- Existing rows keep `scopes='read'`, so the change is additive and needs no migration.
- The 403 says which scope is missing (`isControl(method, path)` decides), because "read-only"
  is the wrong hint for a key that only lacks one opt-in.
- The MCP `client.js` keeps its "GET only" guarantee except one `postJson()` that refuses any
  path outside the two control paths, so a tool bug cannot become an arbitrary write.

This is the shape task 4002's open question (a narrow `notes` scope for `save_note`, option 1A)
would take too. It was still unanswered; 3929's own Done-when named start/stop through a key, so
I read that as the approval and flagged it plainly in the PR and comment.

`stop_meeting` had to share logic with the WS `end` handler, so the handler body became
`endMeeting(meetingId, { title })` in server.js, called from both. Keep one finalize path.

# Testing pattern: real server + fake OpenAI with no product seam

`node server.js` with `OPENAI_BASE_URL=http://<ip-address>:<port>/v1` points the official `openai`
SDK (v4) at a local `http.createServer` that answers `/embeddings` and `/chat/completions`.
Distinguish calls by the first system message (`system.startsWith('You summarise ...')` counts
summary calls; everything else, such as the draft extraction that fires when a meeting ends,
gets a valid empty answer). That gave a real-server, IAM-on test of start -> live transcript ->
summary (and that a second identical ask makes no second model call) -> stop -> saved
transcript, plus the real `mcp/server.js` over stdio. Complements the `NODE_OPTIONS=--require`
fetch-preload pattern in [[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]]:
use this one when the upstream is the OpenAI SDK, the preload when it is raw `fetch`.

Other pieces reused from the 4000 test: sign a `jm_session` cookie with the same
`SESSION_SECRET` the child got (`{sub,name,tenantId?}` + HMAC) to act as a signed-in person, and
join the room over `ws` with `headers: { cookie }` to produce transcript lines (`typed` messages
need no consent flag beyond `join`). A key has no socket, so a person has to speak.

# The trap: `os.tmpdir()` is an 8.3 short path here, and it crashes the spawned SERVER

Symptom: the first real-server test fails with `fetch failed ... ECONNRESET`, every later test
with `ECONNREFUSED <ip-address>:<port>`, and nothing else. Cause, visible only with the child's
stdio inherited (`stdio: 'inherit'`, not `'ignore'`):

    Assertion failed: !_wcsnicmp(filename, dir, dirlen), file src\win\fs-event.c, line 72

server.js calls `fs.watch(TRANSCRIPTS_DIR)`. On this host `os.tmpdir()` is
`C:\Users\<USER~1>\AppData\Local\Temp` (8.3 short name); when a file is written libuv gets
the LONG name back and asserts, killing the server on the first transcript save. Fix in the
test: `fs.realpathSync.native(fs.mkdtempSync(path.join(os.tmpdir(), 'x-')))`. Verified before
and after. This is a different assertion from the `iam-only` teardown flake in the 3554 note
(`src\win\async.c line 94`): I checked, that one still fires with a long TEMP, so it is not path
related and stays "do not chase".

Also learned while at it: pointing `TEMP` at a private directory does NOT get around the
`playwright.config.js` `fs.rmSync` EPERM (task 4038); a config copy with the `rmSync` wrapped
in `try/catch` did (23/23 pass), consistent with the workaround in the 3554 note. CI on Linux
was green either way.

# Small repo facts

- A new `lib/*.js` must be added to `FILES` in `deploy_update.py`; `test/deploy-manifest.test.js`
  fails otherwise, and without it the deployed app would crash on `require`. The MCP server is a
  dev tool and is not deployed (its SDK/zod are devDependencies).
- `gh pr edit` breaks on the classic PAT (no `read:org`); `gh api -X PATCH repos/.../pulls/N
  -F body=@file` works, and `gh pr ready` works.
- PR #49 (task 4000) also touches `lib/api-keys.js` exports and the README; expect a small
  textual conflict for whichever lands second.

# Connections

[[jengo-live-meeting-mcp-server-4002-built-key-on-redirect-and-e2e-two-run-trick]],
[[jengo-live-meeting-api-key-auth-live-but-no-key-ever-minted-4000]],
[[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]]
