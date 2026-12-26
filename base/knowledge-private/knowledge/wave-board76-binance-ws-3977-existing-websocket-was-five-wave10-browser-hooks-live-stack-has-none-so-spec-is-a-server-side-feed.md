---
title: Wave 3977 Binance WebSocket reconnect + heartbeat - the "existing WS" was five wave-1.0 browser hooks, the live stack has none
source: JengoWork board 76 task 3977 refinement (2026-09-24), <github-org>/wave develop
type: discovery
date_integrated: 2026-09-24
tags: [wave, board-76, refinement, websocket, reconnect, heartbeat, stale-data, pre-rebuild-drift]
relevance_to_jengo: A "harden the existing X" ticket can point at code that only exists in the pre-rebuild snapshot; the refinement is then a new-build spec, and the placement decision (browser vs server) is the real work.
---

# Wave 3977 - Binance WebSocket: reconnect + heartbeat

## Core Claims
1. The ticket ("Add to existing Binance WS") has no live target. `git grep "new WebSocket\|wss://" scp/develop` returns nothing; the live backend only proxies Binance REST (`market.ts`, `signals.ts`) and the dashboard polls every 5-30 s (`REFRESH_MS`). The only WebSockets are five hooks in the wave-1.0 snapshot (local `C:\projects\wave` main 3b6b88b, also `scp/feature/connect-page`): trade, order book, candle stream, mark price, ticker. Each has `onclose` that only sets `isConnected=false` - no reconnect, no ping, no stale check.
2. Placement decision: server-side, not hardening the browser hooks. Reasons: 3982's spec already lists 3977 as its "live candle feed" blocker (an executor evaluating on candle close runs on the backend); `market.ts` says data is proxied so the frontend never talks to Binance; one shared upstream connection instead of one per open tab.
3. Stream host is split in the repo: live REST market routes use Spot (`api.binance.com`), the old hooks and the order engine 3994 / adapter 3995 use Futures (`fstream.binance.com`). Spec picks Futures (env `BINANCE_WS_URL`) and states that chart and feed prices can differ; flagged as an assumption.
4. A WebSocket cannot replay what was missed while down, so every reconnect must emit a gap-window event and consumers (3982) backfill closed candles over REST. Without it the executor silently skips a candle close after a drop.
5. Stale detection needs two levels: whole-connection silence recycles the connection (catches a half-open TCP), a single silent stream is only flagged (an illiquid pair can legitimately be quiet). One 30 s rule for both would either miss dead sockets or flap on quiet symbols.
6. Node's global `WebSocket` (Node 22) exposes no ping/pong frames, so the client needs the `ws` package. `setDefaultResultOrder("ipv4first")` in `index.ts` is process-wide DNS, so it should also cover `ws` even though its comment names undici; unverified on the server.

## Decisions
- Not a needs-input: server vs browser is a sequencing/consumer question with evidence, not a the owner-only either/or. Flagged the inference in the comment.
- Scope: shared connection, backoff+jitter, ping/pong, 24 h rotation, ref-counted subscriptions capped at 200, `GET /api/v1/feed/status`, small dashboard chip. Alert delivery to a watchdog stays with 3966, browser WebSocket fan-out with 3976 (IIS must allow WebSockets), keyed account streams with 3994/3967.
- Collision to remember: 3995 has an automated check "no Binance host URL outside the Binance adapter folder", so the feed's host constant moves into that folder if 3995 lands first.
- value 13 (seed 8, it unblocks 3982), effort 5 (seed 3), intent_confidence 62.

## Process notes
- Description was 3562 chars against the 2485 cap; four trim passes. Build the file, assert length AND ASCII in the same command that writes the PUT payload.
- Description PUT (name+description only) stayed `backlog`; scores PUT stayed `backlog`; the explicit status PUT landed `refined`. Never assume auto-advance.
- Write tool works for `C:\tmp\t<ID>\...` (not directly under `C:\`); JengoWork task id is numeric (3977), the URL hash is not the API id.

## Connections
- knowledge/wave-board76-backtest-3983-prerebuild-ticket-stack-drift-and-replay-design-constraints.md (same pre-rebuild drift class)
- knowledge/wave-board76-strategy-executor-3982-conflict-semantics-and-key-custody-gap.md (the consumer)
- knowledge/wave-board76-exchange-abstraction-3995-boundary-map-and-interface-must-cover-live-code-needs.md (host-folder rule)
- knowledge/wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984.md
