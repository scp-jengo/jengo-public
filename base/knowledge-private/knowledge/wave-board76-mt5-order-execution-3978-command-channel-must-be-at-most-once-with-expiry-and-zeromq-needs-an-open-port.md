---
title: Wave 3978 MT5 order execution - a queued command channel needs an id, an expiry and at-most-once execution, and a literal ZeroMQ reading would open an unauthenticated trading port
source: JengoWork board 76 task 3978 refinement (2026-09-24), <github-org>/wave develop
type: discovery
date_integrated: 2026-09-24
tags: [wave, board-76, refinement, mt5, order-execution, command-channel, idempotency, zeromq, transport]
relevance_to_jengo: Any ticket that sends commands to a remote executor through a queue or bridge (MT5 EA, agents, workers) has the same lost-ack and stale-command failure modes; the transport word in a ticket is a means, not the requirement.
---

# Wave 3978 - MT5 order execution from the backend

## Core Claims
1. **Nothing to extend.** `scp/develop` has no MT5 code (only the ICT EAs in `mt5/`, which use `CTrade` with magic 123456 / 202401 and no WebRequest). The wave-1.0 bridge was loopback ticks only, and no repo anywhere mentions ZeroMQ/zmq. The ticket's "via ZeroMQ bridge" points at sibling 3990, which is itself an unrefined backlog line.
2. **The literal ZeroMQ reading is the wrong default.** The EA runs in a terminal on a trader PC (wave-1.0 doc: the owner's own AppData), behind NAT; the backend is public behind Cloudflare, which does not proxy raw TCP. ZeroMQ would need a port opened on the server that accepts trade commands with no authentication (plain ZMQ has none; CURVE needs a libsodium build in the terminal DLL) plus "Allow DLL imports" in the terminal. Candle-close strategies (3982) tolerate about 1 s, so latency is not the reason to pay that cost. Spec: EA-initiated HTTPS polling (`POST /api/v1/mt5/commands/poll`, 1 s) behind a small transport interface; 3990 can plug ZeroMQ in for a same-host setup later. This is the one line the owner might overrule; recorded in the intent score (60) and the comment.
3. **Queued commands have two failure modes that no happy-path test shows.** (a) Stale execution: terminal disconnects, commands queue, terminal reconnects and fires an old order at a new price. Fix: every command carries an id and a 10 s expiry, the EA refuses expired ones, and the backend refuses at once (never queues) when no poll was seen for 10 s. (b) Lost ack: order executed, result lost, caller retries, second order. Fix: at-most-once - the EA stores the result per command id (survives a terminal restart) and answers a repeated id with the stored result; the backend never auto-retries, a 15 s silence becomes status `unknown` and is resolved by a positions lookup.
4. **Trust direction.** With an EA-initiated channel an attacker holding the token cannot place orders (orders only come from commands a signed-in session enqueued); they can read pending commands and forge acks. Hence a separate `MT5_COMMAND_TOKEN` from 3979's ingest token, 503 if unset.
5. **Boundaries.** 3995 owns the interface (MT5 order half descoped to 3978/3979), 3979 the read half and the EA file/ingest token, 3994 the order log, client-order-id idempotency and approval-gate seam (so "one order path"), 3996 the risk gate (real-money automation waits for it). Close-by-ticket and modify are not in 3995's six methods; added as optional capabilities. HARD PREDECESSORS 3995, 3979, 3994.
6. **MT5 traps written into Done-when, not left to the implementer:** return codes must map to the shared error type (no money, invalid volume, invalid stops, market closed, requote, bad symbol); volume/price rounding and the symbol's allowed fill mode (FOK/IOC/return) are the usual reasons a first live order returns an unexplained rejection. Real accounts off by default on both sides (server `MT5_ALLOW_REAL`, EA input `AllowReal`).
7. **Verification limit:** no terminal in the deployment (none on this host: no terminal64, nothing on 3001/555x), so the EA half is manual on a demo account; the backend half is machine-checkable with a scripted fake EA driving the real routes.

## Decisions
- Not a needs-input: the transport fork is reversible behind an interface, so it was resolved with a recommendation instead of bounced. value 8, effort 8 (seed 8/5), intent_confidence 60.
- Title dropped the `[P3]` prefix like 3994/3995.

## Process notes
- Description 3200 -> 2812 -> 2627 -> 2562 -> 2496 -> 2484 chars against the 2485 cap (five trim passes; draft to about 2300 first). Python `replace` with a `\p`-style path in a heredoc only warns (SyntaxWarning), the match still works.
- Title+description+value+effort PUT did not auto-advance; explicit `{"status":"refined","intent_confidence":60}` landed it. Live status re-GET before each PUT.
- Comment POST returned `{id,date}` and GET showed exactly one comment.
- Board list GET with `include_closed=true` returned all 70+ tasks in one page: cheap way to map the cluster (3969/3978/3979/3990/3995).

## Connections
- wave-board76-mt5-account-streaming-3979-... (read half, ingest token, "3990 is not a predecessor")
- wave-board76-exchange-abstraction-3995-... (interface owner)
- wave-board76-order-execution-3994-... (order log, idempotency, approval seam)
- wave-board76-risk-manager-3996-... (gate for real-money automation)
