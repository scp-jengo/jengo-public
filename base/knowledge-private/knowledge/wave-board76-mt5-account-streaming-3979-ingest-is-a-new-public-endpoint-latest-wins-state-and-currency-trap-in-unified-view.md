---
title: Wave 3979 MT5 account streaming - the ingest is a new public endpoint (needs its own auth), account state is latest-wins (no retry queue), and a "unified" view across Binance and MT5 must not add currencies
source: JengoWork board 76 task 3979 refinement (2026-09-24), <github-org>/wave develop
type: discovery
date_integrated: 2026-09-24
tags: [wave, board-76, refinement, mt5, account-state, ingest-auth, unified-view, exchange-adapter]
relevance_to_jengo: The MT5 cluster (3969/3978/3979/3990) was written against a wave-1.0 bridge that is not in the rebuilt stack; each ticket has to be re-derived from what the rebuild actually has.
---

# Wave 3979 - MT5 account state streaming

## Core Claims
1. **No MT5 code exists in the live stack.** `scp/develop` has only `mt5/*.mq5` (the ICT EAs, which never call WebRequest). The wave-1.0 bridge (`mt5Bridge.ts`, `routes/v1/mt5.ts`, `MT5_BRIDGE_SETUP.md`) only carried ticks, held them in memory and was reachable only on loopback. The EA it talked to (`WaveMt5Bridge_XAUUSD.mq5`) lived on the owner's PC and is not in any repo. 3969's "current mt5Bridge.ts" is that leftover.
2. **The rebuilt backend is public** (Cloudflare -> IIS ARR -> NSSM `WaveBackend`, port 3020), so the localhost-only, unauthenticated ingest pattern cannot be copied. Spec: shared ingest token (env `MT5_INGEST_TOKEN`, constant-time compare, 503 if unset = fail closed), and the read endpoint is session-gated because balance and positions are private.
3. **Account state is latest-wins.** A failed push is worth nothing once the next one arrives, so there is no retry queue. This narrows 3969's "error queue for failed ticks" to ticks only; 3969 keeps reconnect/health and reads a `lastUpdateAt` this task provides. Staleness (15 s) is judged by the server clock, never the EA's.
4. **Transport is not a predecessor.** Ingest is one function; HTTP WebRequest push now, and 3990 (ZeroMQ) can call the same function later. Do not chain 3979 behind 3990.
5. **Unified view trap:** MT5 accounts have their own currency (EUR/USD/...), Binance Futures is USDT. A combined balance that just adds them is wrong. Spec: per-venue currency labels, totals only when currencies match. Also never merge positions by symbol across venues (BTCUSDT vs EURUSD); show a venue column.
6. **Boundaries:** 3995 owns the interface (MT5 adapter descoped there: "3978/3979 implement this interface"); 3979 ships the read-only half (getBalance/getPositions from the last snapshot, order methods return the shared `unsupported` error), 3978 the order half. 3976 owns history and equity curve; 3979 keeps only the latest snapshot per account (in memory, lost on restart until the next push, at most 2 s). HARD PREDECESSORS: 3995 and 3976 (the latter for the unified table only).
7. **Verification limit stated up front:** no MT5 terminal is part of the Wave deployment (deploy-wave.py, NSSM only; none on this host either), so the EA half is manual-only on a demo account; the backend half is machine-checkable with a simulated EA payload (vitest + curl: no token 401, right token 200).

## Decisions
- Frontend polls (every existing panel uses setInterval + fetch; the live backend has no WebSocket), so "streaming" = EA pushes every 2 s and on trade events, dashboard polls.
- Not a needs-input: no the owner-only fork. The open questions (where the terminal runs, whether Cloudflare challenges the EA's POST) are listed as uncertainty, not gates. value 8, effort 8 (seed 8/5), intent_confidence 68.

## Process notes
- Description went 3069 -> 2898 -> 2775 -> 2656 -> 2541 -> 2396 chars against the 2485 cap (four trim passes). Draft to about 2300 from the first pass.
- Description+value+effort+intent PUT did not auto-advance (again); explicit status PUT landed `refined`.
- The first comment POST returned an empty body and did not land (GET showed `comments: []`); one retry landed exactly once. On an empty response, GET before retrying so a landed write is not duplicated.
- The task URL slug (OEOeGzrtfB) returns the SPA HTML from the API; use the numeric id.

## Connections
- knowledge/wave-board76-exchange-abstraction-3995-boundary-map-and-interface-must-cover-live-code-needs.md
- knowledge/wave-board76-order-execution-3994-custody-gap-lands-here-interface-lacks-getorder-and-binance-algo-endpoint.md
- knowledge/wave-board76-ai-signal-aggregator-3986-aiAnalysis-ts-only-in-wave10-no-live-route-is-session-gated-and-ict-has-no-direction.md
- knowledge/wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984.md

## Actionable Takeaways
For 3978 (MT5 order execution) and 3969 (reconnect): read this first; 3978 adds the order methods to the adapter this task creates and should reuse the token-authenticated ingest/command channel design; 3969 should drop the "error queue" for account state. For any ticket that moves a localhost-only wave-1.0 endpoint into the public rebuild, add auth to the spec before anything else.
