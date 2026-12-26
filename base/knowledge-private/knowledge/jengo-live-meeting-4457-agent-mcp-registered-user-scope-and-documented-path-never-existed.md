---
title: How agents read Jengo Meet (MCP registered at user scope) - and the documented server path that never existed on the live host
source: JengoWork board 6, task 4457 follow-up session, 2026-09-30 (the owner: "check what still needs to be done")
type: pattern
date_integrated: 2026-09-30
tags: [jengo-live-meeting, mcp, claude-code, api-key, acceptance-criteria, verify-documented-command]
relevance_to_jengo: any agent that must read a meeting transcript needs the exact, working path; and a completion claim that ticks an acceptance item by pointing at documentation is not the same as the item being done
---

# Agent access to Jengo Meet: what is registered where, and the gap that hid behind "documented"

## How an agent reads a meeting today (verified live 2026-09-30)

- **Claude Code sessions on the orchestration host**: MCP server `jengo-meeting` is registered at
  *user scope* in `~/.claude.json` (`claude mcp get jengo-meeting` -> Connected). Tools:
  `list_meetings`, `get_transcript`, `get_summary`, `search_transcript`, `get_action_items`, ...
  Ended meetings use the `.md` id from `list_meetings` (e.g. `meeting-FFABC4-2026-09-29.md`).
- **Server process**: `node C:\deployed\jengo-meeting-mcp\mcp\server.js`, a plain clone of
  `<github-org>/jengo-live-meeting` branch `develop` plus `npm ci --omit=dev --ignore-scripts`.
  It is NOT `C:\meeting` (see below). To pick up new MCP tools: `git pull` in that folder, no restart
  needed (each Claude session spawns its own process).
- **Key**: read-only `jm_` key, vault entry, tenant default. It is copied into
  the `--env MEETING_API_KEY` of the registration. Rotating it means
  `claude mcp remove jengo-meeting -s user` and re-adding. Writes (`start_meeting` etc.) return 403 by design.
- **Plain REST fallback**: `curl -H "X-Api-Key: $KEY" https://<dev-host>/meeting/api/past-meetings[/<id>.md]`.
  `GET /api/meetings/<CODE>/transcript` only answers for meetings running *right now* (404 once ended).

## The gap: "documented" was counted as "done"

The task's acceptance list said "Claude Code MCP config updated". The first completion comment
called the item satisfied because the README already documents `claude mcp add ...`. In fact:

1. Nothing was registered: `~/.claude.json` had zero MCP servers, so no fresh session could use the tools.
2. The vault note on credential told readers to run `node C:/meeting/mcp/server.js`. **That path
   does not exist**: the live deploy dir `C:\meeting` has no `mcp/` folder (the app deploy predates it).
   The earlier proof had run the server from a checkout, and the note was written as if it had run from
   the deploy dir. Nobody ever executed the documented command as written.
3. The task then sat in `todo` after two score-gate bounces until the owner asked what was left.

Fix: create the stable runtime clone, register it, and prove it with a **fresh headless session**:

```
claude -p "use jengo-meeting tools only: list_meetings, then get_transcript for the FFABC4 .md id; report id, char count, front-matter meetingId" \
  --model claude-haiku-4-5-20251001 --allowedTools "mcp__jengo-meeting__list_meetings,mcp__jengo-meeting__get_transcript"
```

That returned the right id and 93,570 characters, matching a raw stdio-client probe and the REST length, with
no key passed to the session. A nested `claude -p` inside an orchestration session works and is the only
proof that a *registration* (not just the server binary) is picked up.

## Reuse

- For every acceptance item of the form "X configured / updated / registered", read the *state* that
  would show it (`claude mcp list`, the config file, the DB row), not the docs that describe it.
- When a doc or vault note contains a runnable command, run it from the documented location once
  before repeating it in a completion comment. A path that only ever worked from a different checkout is the usual failure.
- Open follow-ups: vault note on credential still cites the wrong path (vault CLI has no update
  command; left alone rather than risk overwriting the secret); `get_intelligence` over the API is task 4458 (PR #81, not deployed).

Related: [[jengo-live-meeting-4457-cache-plus-orphaned-key]],
[[jengo-live-meeting-api-key-auth-live-but-no-key-ever-minted-4000]],
[[jengo-live-meeting-mcp-server-4002-built-key-on-redirect-and-e2e-two-run-trick]]
