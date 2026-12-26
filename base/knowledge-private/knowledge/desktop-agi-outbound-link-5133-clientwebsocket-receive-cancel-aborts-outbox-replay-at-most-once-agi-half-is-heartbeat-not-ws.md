---
title: Desktop outbound AGI link (5133) - ClientWebSocket receive-cancel aborts the socket, result outbox + at-most-once, and AGI's half is the heartbeat, not a WebSocket
source: task 5133 (jengo-desktop PR #52), siblings 5134 (jengo-agi PR #254), 5135 (jengo-desktop PR #53); 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [jengo-desktop, websocket, clientwebsocket, reconnect, outbox, idempotency, jengo-agi, dotnet, orchestration]
relevance_to_jengo: any persistent client connection in .NET (Desktop, Meet hub, future agents); any task in a multi-session batch where one task's text says "the sibling implements the other half"
---

# What was non-obvious in 5133

1. **`ClientWebSocket.ReceiveAsync(ct)` aborts the whole socket when `ct` fires.** A "stop" that cancels the receive loop's
   token therefore kills the connection before a goodbye can be sent, and AGI only notices at heartbeat timeout. Fix used in
   `AgiLinkService`: run the receive/heartbeat/send loops on their OWN session token (not linked to host shutdown), turn host
   shutdown into a graceful "end reason" instead (`stop.Register(() => tcs.TrySetResult(graceful))`), then: enqueue `bye`,
   complete the send channel so the single send pump drains, `CloseOutputAsync(NormalClosure)`, and only THEN cancel the
   session token. One writer to the socket (a `Channel<string>` + pump) is what makes this order safe.
2. **A result must outlive the connection it was computed on.** Commands run on `Task.Run` and may finish while offline, so the
   result goes into a service-level outbox (`OrderedDictionary<commandId, frame>`, bounded) first and is pushed to the current
   session second; the outbox is replayed after every hello_ack and cleared only by an AGI `ack`. Order that avoids both loss
   and a lock: publish the session reference BEFORE replaying the outbox, so a concurrent result is either already in the
   outbox or sees the session - worst case it is sent twice, never zero times.
3. **At-least-once delivery needs at-most-once execution.** `CommandRunCache` (`Lazy<Task<CommandResultDto>>` per command id,
   bounded) is shared by the HTTP heartbeat path and the link, so a re-offered id gets the first run's result instead of a
   second scaffold/repair. An empty id is never cached.
4. **Dead-peer detection must not depend on the TCP stack.** Any inbound frame refreshes `LastInbound`; the heartbeat tick
   declares the link dead after `max(timeout, 2.5 x interval)` and tears it down. This is the only thing that recovers a
   half-open connection (Wi-Fi switch, NAT drop). Backoff resets only after a session that stayed up `StableAfter`, otherwise a
   flapping link hammers the server once per second.
5. **An exception escaping a `BackgroundService` stops the whole Host.** Wrap each connect cycle in a catch-all
   (log + short delay); a credential-source read failing must not take the Desktop down. Tested with a throw-once source.
6. **Test recipe that worked** (58 tests, stable over 5 runs): in-process Kestrel `WebApplication.CreateSlimBuilder()` with
   `UseWebSockets()` as a fake AGI that records frames and can `Abort()` a socket, go silent, answer `401/404/503/200` to the
   upgrade, or return a bad `hello_ack`; every interval shrunk to milliseconds via options; plus a mutation check (remove the
   heartbeat-timeout check and the outbox replay -> the 3 matching tests fail). Do NOT assert a transient state at an instant
   (`Backoff` vs `Connecting` flips every ~50 ms while a refused loopback connect takes ~2 s on Windows) - wait for it.
   Raw interpolated string literals (`$$"""`) choke on `}}}` in JSON; build fake-server JSON with a serializer.
7. **Live check recipe:** run the real built `Host.exe` with `JengoDesktop__DataDir`, `Host__Url`, short `AgiLink__*` env
   overrides and a pre-written `settings.json` (plain token passes through `SecretStore.Resolve`), against an independent
   Python `websockets` fake written only from the spec; `netstat -ano` filtered on the Host PID proves the only listener is
   `<ip-address>:<port>`; kill by PID.

# The cross-task trap

Task 5133's description and my own first draft assumed "5134 = the AGI side of the link". Reading the sibling's PR (jengo-agi #254)
showed 5134 built the dispatcher on the existing 2-minute HTTP heartbeat and has NO WebSocket endpoint. I had already written
"5134 implements /api/node-agent/link" into the protocol doc, PR body and two ClickUp comments; comments are immutable (405), so
the fix cost a correction comment plus a filed follow-up (5143). **Before writing "sibling X implements Y" anywhere, open the
sibling's PR files and grep for Y** - the sibling's task title is not evidence of its design. Same batch: 5135 (PR #53) wrote
"the link (#5133) will call Authorize()"; the honest seam is `NodeAgentService.ExecuteCommandAsync`, added with 5136's capabilities.

Related: [jengowork-rejected-status-put-still-persists-implementation-confidence-board44-4738](jengowork-rejected-status-put-still-persists-implementation-confidence-board44-4738.md)
(lane hop, 6th rediscovery), [jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045](jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045.md)
(the heartbeat command channel that 5134 builds on - read it BEFORE assuming a new transport is needed).
