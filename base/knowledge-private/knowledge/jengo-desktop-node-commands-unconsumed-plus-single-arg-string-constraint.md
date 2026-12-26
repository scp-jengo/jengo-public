---
title: Jengo Desktop's generic AGI node-command mechanism is fully built server-side but never consumed client-side, and its wire format can't yet carry more than one parameter
source: JengoWork task 686 (board 11, Jengo Desktop), refinement session, 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [jengo-desktop, jengo-agi, jengo-components, opt-in-wiring-gap, node-registry, heartbeat]
relevance_to_jengo: any future "Desktop should do X when AGI tells it to" ticket in this cluster will hit the exact same two-part gap unless it's fixed once, generically
---

# Jengo Desktop's node-command mechanism is server-complete, client-absent, and single-arg-limited

## Core Claim

`jengo-agi`'s `NodeRegistryService`/`Program.cs` already implements a full generic
remote-command queue for enrolled Desktop nodes: `POST /api/nodes/{id}/command` (dashboard
side, allow-list currently `diagnose|reconcile|repair|update`) queues a `NodeCommand { Id,
Type, Arg }` onto the node; `/api/node-agent/heartbeat`'s response already includes a
`commands` array carrying any queued-but-undelivered commands, clearing them from the queue
on delivery. This is a real, working, already-shipped mechanism — not a stub.

But `jengo-desktop`'s own heartbeat client (`NodeAgentService.SendHeartbeatAsync`) only reads
`pendingAccessRequests` out of that same response body. The `commands` field is not read at
all. Every command ever queued for a node — including the four "already supported" types —
is silently dropped the moment Desktop parses the heartbeat response, with no error anywhere.
Nothing in the codebase currently dispatches on `NodeCommand.Type`.

Separately, the wire format itself can't express more than one parameter: `NodeCommand.Arg`
is a single nullable string. A command like `scaffold` needs at least two independent values
(starter template type, project name) — there's no field for a second parameter, so any such
command has to pack multiple values into that one string (e.g. JSON-encode them) rather than
having a natural multi-field shape.

## Why this matters

This was found while refining task 686 ("add heartbeat scaffold command handler"), whose
premise ("when AGI sends `{ command: 'scaffold', type, name }`, Desktop should invoke...") is a
description of intent, not of anything that exists — no such message shape is ever sent, and
if it were, nothing downstream would read it. This is the [[stale-comment-claiming-shared-content-locates-missing-wiring|opt-in-wiring-gap]]
bug family (a mechanism exists and looks correct end-to-end from a task description, but a
concrete link in the chain was simply never built), applied to a producer/consumer message
contract instead of a single call site.

## Implications for Jengo

- Any future JengoWork task shaped like "Desktop should react to AGI sending command X" is
  really TWO changes minimum, not one: (1) build Desktop-side dispatch on the already-existing
  `commands` array (a one-time fix that then covers every command type, not just the new one),
  and (2) if the new command needs more than one parameter, extend `NodeCommand`/`Arg`'s wire
  format (or agree on a JSON-in-`Arg` convention) plus the server's hardcoded `allowed` array —
  neither of which happens automatically just by teaching Desktop to run a new script.
- Before refining any sibling task in this cluster, check whether Desktop's command dispatch
  loop already exists by the time this ticket is picked up — once task 686 (or whichever ships
  first) builds it, later "Desktop: handle command Y" tickets should scope down to just the
  Y-specific handler, not redescribe the whole dispatch loop.
- There is also no channel yet for Desktop to report a command's *result* back to AGI (success
  path / new project path / error) — `NodeHeartbeatRequest` only carries `HandledAccessRequests`
  today. Any command whose whole point is producing an output (scaffold's new project path)
  needs this added too, or the result is invisible even after the command runs successfully.

## Connections to Existing Knowledge

- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same opt-in-wiring-gap root
  shape, this time in a client/server message contract rather than a single function call site.
- [[jengo-desktop-self-configuring-node-d1-d2-shipped]] — the D1-D7 node/consent/policy-engine
  build-out this heartbeat mechanism is part of.
- [[jengo-components-extraction-guardrail-vs-client-split-682]] and the wider jengo-components
  extraction cluster memory — `jengo-components/scaffold.ps1` (the script this task needs to
  invoke) already exists and is documented as "used by: Claude Code CLI directly, Jengo AGI via
  a not-yet-built `/api/projects/scaffold`, Jengo Desktop via heartbeat scaffold command" — i.e.
  scaffold.ps1's own docstring already describes this exact gap as aspirational.

## Actionable Takeaways

- When refining or implementing any "Desktop does X when AGI says so" ticket, always read
  `NodeAgentService.SendHeartbeatAsync` (Desktop) and `NodeRegistryService.Heartbeat`/`Program.cs`'s
  `/api/nodes/{id}/command` (AGI) together before trusting the task description's claimed
  message shape — verify what's actually sent and actually read, not what the ticket assumes.
- If adding a new command type that needs more than one value, standardize on JSON-encoding it
  into `NodeCommand.Arg` (there's no other field available) rather than inventing a one-off
  delimiter convention per command type.
