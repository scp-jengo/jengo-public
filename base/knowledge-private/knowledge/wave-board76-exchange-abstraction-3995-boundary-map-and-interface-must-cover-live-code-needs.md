---
title: Wave 3995 exchange abstraction layer - boundary map against 5 overlapping siblings, interface sized from live code
source: JengoWork board 76 task 3995 refinement (2026-09-23), <github-org>/wave develop
type: discovery
date_integrated: 2026-09-23
tags: [wave, board-76, refinement, exchange-adapter, scope-boundaries, mt5, paper-trading]
relevance_to_jengo: Foundation tickets on a numbered roadmap overlap every downstream sibling; the refinement's real work is drawing the boundaries, not listing methods.
---

# Wave 3995 - exchange abstraction layer

## Core Claims
1. The ticket named four methods (getBalance, getOrderBook, placeOrder, getPositions). Live `scp/develop` already needs two more: `getCandles` (signals.ts, market.ts klines) and `getTicker` (market.ts, and a paper exchange needs a last price). "Strategies do not depend on Binance APIs" is false unless candles are behind the interface too. Size the interface from what live routes call, not from the ticket's list.
2. Binance is hardcoded in exactly three backend places: `routes/exchange.ts` (signed /fapi/v2/account), `routes/market.ts`, `routes/signals.ts` (public klines). No order-book, positions or order code exists; `/api/v1/market/orderbook` returns 404 live, so it is a clean first consumer of `getOrderBook` and curl-testable (public depth returns 200 from this host, mainnet and testnet).
3. Credentials are browser-only (README security model), so adapters must take credentials per instance and never store or log them. Live-order key custody is NOT decided here; it belongs to 3994/3967. Public data (candles, depth) needs no key.
4. The MT5 bridge does not exist in the live stack: `mt5/` holds only MQL5 EAs, and 3969's `mt5Bridge.ts` is a wave-1.0 leftover. So the MT5 adapter cannot be an acceptance item of 3995; 3978/3979 implement the interface later.

## Boundary map (who owns what)
| Ticket | Owns | 3995 gives it |
|---|---|---|
| 3994 order engine | validation, stop orders, status polling, persistence, HTTP route | thin `placeOrder` wire mapping + shared error codes |
| 3976 position tracker | history, P&L, equity curve | `getPositions()` snapshot |
| 3992 paper mode | limit fills, per-strategy toggle, persistence | minimal market-only paper adapter |
| 3978/3979 MT5 | bridge, order + account streaming | the interface to implement |
| 3996 risk manager | gate at 3994 entry | nothing (upstream of adapters) |

## Decisions
- Paper adapter ships here market-orders-only (composes a real adapter for prices); everything richer stays in 3992. Proves the abstraction with two real implementations plus a throwaway fake in the shared conformance suite.
- Not a needs-input: key custody and MT5 timing are sequencing, expressed in Technical notes. intent_confidence 70; uncertainty listed in the comment (MT5 descoped, 6 methods not 4, Futures only).
- value 13, effort 8 (overwrote seed value 8/effort 5).

## Process notes
- First description draft was 3091 chars against the 2485 cap; two trims needed (2632, then 2482). Assert length before the PUT.
- 4-field PUT (name, description, value, effort, intent_confidence) left status `backlog` again; explicit status PUT landed `refined`.
- Test for "no Binance outside the adapter": grep for the host string `binance.com` under `backend/src` excluding `exchanges/binance/`.

## Connections
- knowledge/wave-board76-risk-manager-3996-gate-at-execution-entry-reduce-only-exemption-and-defaults.md
- knowledge/wave-board76-strategy-executor-3982-conflict-semantics-and-key-custody-gap.md
- knowledge/wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984.md
- knowledge/wave-board76-backtest-3983-prerebuild-ticket-stack-drift-and-replay-design-constraints.md

## Actionable Takeaways
For any foundation/abstraction ticket on this board: grep the live routes for the concrete calls first, add what they need to the interface, then write the boundary table before drafting Done-when. When picking up 3978/3979/3992/3994, read this doc for what 3995 already provides.
