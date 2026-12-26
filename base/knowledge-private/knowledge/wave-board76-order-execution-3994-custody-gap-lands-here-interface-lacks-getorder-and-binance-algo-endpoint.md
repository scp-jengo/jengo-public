---
title: Wave 3994 order execution engine - the key-custody gap all siblings pushed here needs its own decision ticket, 3995's interface lacks getOrder/cancelOrder, and Binance stop orders may live on a separate algo endpoint
source: JengoWork board 76 task 3994 refinement (2026-09-23), <github-org>/wave develop
type: discovery
date_integrated: 2026-09-23
tags: [wave, board-76, refinement, order-execution, binance-futures, key-custody, idempotency]
relevance_to_jengo: The execution ticket is the last owner in a chain of tickets (3982, 3995, 3996) that each deferred "who holds the live key" to it; the refinement had to resolve the chain instead of deferring again.
---

# Wave 3994 - order execution engine

## Core claims
1. **Custody had nowhere left to go.** 3982 (executor), 3995 (exchange layer) and 3996 (risk manager) each wrote "live key custody is decided in 3994/3967". 3967 is only "vault for all secrets" (it never asks the custody question). So 3994 is the true owner. But the README security model (keys browser-only, backend never stores) fits only hand-placed orders. Resolution: 3994 specs the hand-placed path with per-request keys; the autonomous path is split into decision ticket 4028 (`needs input`, options A browser-only / B vault-held trade-only key on capped sub-account / C user-delegated in-memory key, recommend B). Same split pattern as 3980 -> 4027. Not bounced: the engine is buildable without the answer.
2. **3995's 6-method interface has no `getOrder` or `cancelOrder`.** Its boundary table hands status polling to 3994, so 3994 extends `ExchangeAdapter` with both. Paper adapter stays market-only (limit fills belong to 3992).
3. **The seam for 3996 must exist in 3994.** 3996 depends on 3994 (not the reverse) and requires "execution accepts only risk-approved orders". So 3994 ships the approval-gate seam plus an interim rule (mainnet refused unless a server flag enables it, testnet default). Do not make 3994 wait on 3996.
4. **What makes an execution engine hard is not the happy path.** Done-when covers: write-ahead log entry before the exchange call, same `clientOrderId` never places twice (also after a network timeout, where the order state is unknown), and append-only log surviving restart. Binance `newClientOrderId` must match `^[\.A-Z\:/a-z0-9_-]{1,36}$` and be unique among open orders.
5. **Ticket stack drift again.** Ticket said `/api/orders/execute` and "records all orders to DB"; live backend prefixes `/api/v1` and has no DB, so: `/api/v1/orders/execute` and a JSON-lines log behind an `OrderStore` interface until 3971 picks storage (same convention as 3982/3996).
6. **Binance docs are ambiguous on conditional orders.** The `POST /fapi/v1/order` page still lists STOP, STOP_MARKET, TAKE_PROFIT, TAKE_PROFIT_MARKET, but also links `POST /fapi/v1/algoOrder` (`algoType=CONDITIONAL`, `triggerPrice`; status/cancel by `algoId` or `clientAlgoId`). Could not confirm which one the live endpoint accepts without a key, so the spec makes it a testnet check inside the adapter instead of asserting either. Only public docs were read; no vault Binance testnet key was found (vault search returns the project list, not hits).

## Decisions
- value 13 (seed 8), effort 8 (seed 8), intent_confidence 66. Uncertainties named in the ticket comment: stop = stop-market (+ optional limit price), route prefix, log-vs-DB, cancel and idempotency added beyond the ticket, algo endpoint.
- Hard predecessor: 3995 only. Downstream: 3976, 3992, 3996.

## Process notes
- Task server 503'd on every read for a few minutes mid-session (as in 3981); waiting and re-GET worked, nothing had been written.
- Description drafted at 2720 -> 2668 -> 2499 -> 2471 (CRLF-inflated, cap 2485). One script with `--dry` (length assert + live-status guard) then the same script for real; no payload file consumed by curl.
- The 4-field PUT (description, value, effort, name) left status `backlog`; the explicit `{intent_confidence, status: refined}` PUT landed with no 422. Fourth board-76 session in a row with this behavior.
- A new ticket created through `POST /api/v2/list/76/task` with `status: "needs input"` worked directly; response id/name verified (4028).

## Connections
- knowledge/wave-board76-exchange-abstraction-3995-boundary-map-and-interface-must-cover-live-code-needs.md
- knowledge/wave-board76-risk-manager-3996-gate-at-execution-entry-reduce-only-exemption-and-defaults.md
- knowledge/wave-board76-strategy-executor-3982-conflict-semantics-and-key-custody-gap.md
- knowledge/wave-board76-tradingview-chart-3980-iframe-hash-config-markers-need-own-chart.md

## Actionable takeaways
- When several refined tickets each defer the same decision to one later ticket, the later ticket's refinement must either answer it or file the decision as its own `needs input` ticket, never defer a fourth time.
- For 3978/3992/3999/3970 refinements: read 4028's outcome first; until the owner answers, assume browser-only keys and no autonomous live orders.
- Interface tickets sized from a boundary table can still leave gaps that only the consumer sees (here getOrder/cancelOrder); check the interface's method list against what the downstream ticket says it polls or cancels.
