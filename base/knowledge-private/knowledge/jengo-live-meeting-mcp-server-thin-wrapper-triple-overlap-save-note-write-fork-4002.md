---
title: Task 4002 (MCP server for the meeting tool) is a thin wrapper over an already-live read API; the real forks are save_note (write scope) and ChatGPT (remote transport), and it is the third ticket for the same server
source: JengoWork board 6, task 4002 refinement session, 2026-09-23
type: pattern
date_integrated: 2026-09-23
tags: [refinement, jengo-live-meeting, mcp, api-keys, read-only-scope, overlapping-tickets, decision-proposal, meeting-extraction]
relevance_to_jengo: an "expose X over MCP" ticket on an app that already has key-gated REST is mostly a wrapper; spend the investigation on which tools cross the existing auth boundary and which client can actually reach a local process
---

# "Build an MCP server for the meeting tool": what the codebase already answered

## What the ticket asked vs. what develop already had

Task 4002 (auto-extracted from the 2026-09-23 15:45 meeting) asked for an MCP server with
get_transcript(meetingId), search_transcript(query), list_meetings(), get_action_items(),
save_note(), usable from Claude Code and ChatGPT.

1. Four of the five tools already have a REST endpoint AND are on the read-only key allow-list
   (`READABLE` in `lib/api-keys.js`, PR #41 / task 3441, live): `/api/past-meetings` (+`/:filename`
   is the transcript, so meetingId = filename), `/api/search?q=` (`results.segments` = transcript
   hits), `/api/action-items`, `/api/meetings` (live rooms). The MCP server is a ~stdio wrapper
   with zero new server routes.
2. `save_note` is the only tool that crosses the boundary: `POST /api/notes` exists but
   `allows()` only passes GET/HEAD for a `read` scope, and `POST /api/api-keys` hard-codes
   `scopes: 'read'` ("nothing grants write yet, by design"). Adding it is a security-policy
   change on the store holding every company transcript, not an implementation detail.
3. ChatGPT cannot start a local stdio process; it needs a remote HTTPS MCP endpoint (and its
   connector may insist on OAuth rather than a static key - unverified). "Works in Claude Code
   AND ChatGPT" is therefore two deliverables with different exposure, not one.
4. No `mcp/` folder and no `@modelcontextprotocol/sdk` on develop (checked by cloning develop
   over the `user@example.com<github-org>:` SSH alias; the local base clone is stale).

## Triple overlap from one extraction pipeline

Three open tickets describe the same MCP server: 3441 (planned; API keys + MCP half, only the
key half shipped), 3929 (refined; start/stop/list/transcript/summary, hard-blocked on 3710's
write-capable key) and 4002 (backlog; read tools + save_note). Same product, different tool
lists, different auth prerequisites. Resolution used: refine 4002 as the read-only core (4 tools,
the only one whose prerequisite is already shipped), state in Technical notes that all three must
build ONE server and check develop for an existing `mcp/` folder first, and post the two forks
as a Decision proposal comment (1: save_note A narrow notes scope / B stay read-only; 2: ChatGPT
A remote endpoint now / B Claude Code first) with a recommendation (1A, 2B) and a one-line reply
format. Status `refined` rather than `needs input`, because neither fork gates starting the core.

## Reusable moves

- For any "wrap our API as MCP" ticket: map each requested tool to (endpoint, allow-list entry,
  HTTP method). Tools whose method the existing key scope rejects are the decision; the rest is
  mechanical.
- Split a ticket's scope at the decision boundary instead of bouncing the whole ticket to
  `needs input` - refine the unblocked part, put the blocked part in a Decision proposal.
- Meeting-extraction tickets from one meeting routinely overlap earlier tickets on the same
  repo (4000/4002 vs 3441/3710/3929); diff the tool lists and Done-when, then name the shared
  artifact rather than refining each as if it were alone.

## Connections

- [[jengo-live-meeting-mcp-tools-3929-sibling-of-3710-scoped-dependent]] - the sibling; 4002 is
  the read-only slice that can ship before 3710.
- [[jengo-live-meeting-api-key-auth-live-but-no-key-ever-minted-4000]] - live testing of the MCP
  server still needs a key a signed-in human must mint.
- [[jengo-live-meeting-no-persistence-plus-tool-access-3710]] - why keys stay
  read-only (the write path reaches shell tools; notes are a much narrower write).
