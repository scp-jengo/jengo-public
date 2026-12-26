---
title: jengo-live-meeting in-meeting agent - no signal identifies a trustworthy asker; tool layers must inherit tenant isolation
source: JengoWork task 4649 (board 6), refinement session 2026-09-30
type: discovery
date_integrated: 2026-09-30
tags: [jengo-live-meeting, security, agent-tools, authorization, tenant-isolation, refinement]
relevance_to_jengo: any task that gates, sandboxes or extends the meeting agent's tools needs a real identity for the asker; this repo has none on the voice path
---

# In-meeting agent: who is asking, and what can it reach

## Core claims

1. A meeting agent with host-level tools (shell, file read/write, file sharing) needs an
   explicit path/permission check at the tool layer; a permissive stub that is never called
   protects nothing. Keep the fix surface small: find every caller of the agent entry point
   (here only WebSocket handlers) and gate in one function pair.
2. **No available "asker" signal is trustworthy enough to hang a privilege on.**
   - a display name chosen by the client;
   - "host" = simply the first socket to join a room, not an authorization;
   - a voice wake word: the state machine appends every following chunk from ANY
     participant into one request, so one request can be co-authored by several people.
   The only authenticated identity is the verified session cookie at WebSocket upgrade
   (with its roles). Rule for the fix: privilege comes from the socket's session roles, and
   a request that originated from transcribed speech never gets elevated tools.
3. **Tenant isolation must extend to the agent's tool layer.** HTTP routes filtered by tenant,
   but agent tools that list or read past meetings, or copy server files into a shared
   directory, did not apply the same filter. Any tool that reads stored data needs the same
   tenant check as the routes, and the isolation test charter should include the agent tools.
4. An "are you sure?" question asked by the model in chat is not a confirmation
   control: a prompt injection in the transcript or a shared screenshot can talk the
   model into proceeding. Real confirmation has to be out-of-band (a UI button).

## Decision recorded (non-blocking)

Options: A) remove host tools entirely; B) default off, enabled only by an explicit setting
plus configured identity plus an admin session, typed requests only (chosen default);
C) per-meeting sandbox folder, no shell. People do use the agent to produce files, which
is why B rather than A is the default.

## Process notes from this session

- Scan line numbers matched `master`, which was ~190 lines behind `develop` in
  `server.js`; cite by symbol. Read code via `git show origin/develop:server.js` into a
  scratch file rather than the (dirty, wrong-branch) base checkout.
- In Git Bash, `git show origin/develop:path` is mangled into `origin\develop;path`;
  prefix `MSYS_NO_PATHCONV=1`.
- The JengoWork task URL slug (`.../task/ZJLiOk8fLz`) is not the API id; use the
  numeric id from the correlation header (`/api/v2/task/4649`).
- `skills/clickup-refinement.md` is ~717 KB: the Read tool refuses it whole (five
  failed attempts). `grep -n '^#{1,3} '` for headings, then read <=45 lines at a time.

## Connections

- [[jengo-live-meeting-no-persistence-plus-tool-access-3710]] - first noted
  the unrestricted tools; this adds the identity and tenant angles.
- [[jengo-live-meeting-jengo-web-delegation-local-guardrails-3078]] - guardrails
  here do not reach the `JENGO_WEB_ENABLED` path.
- [[jengo-live-meeting-tenant-isolation-qa-charter-4343-close-fixture-gap-yourself]] -
  the charter's fixture list should include the agent tools.
