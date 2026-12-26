---
title: Wave (board 76) paper trading 3992 - the shipped practice panel is tab-bound and fee-free, so the spec is a server engine per strategy plus a paper-record gate enforced at the order engine
source: JengoWork task 3992 refinement (Wave, board 76), 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [wave, board-76, refinement, paper-trading, gate-before-live, order-engine, task-api-429]
relevance_to_jengo: 3992 is the piece of the P2-P5 chain that decides whether a strategy may touch real money. The gate needs an owner at the point of enforcement; three sibling specs (3982, 3985, 3996) already assume shapes 3992 must supply.
---

# Wave 3992 paper trading: the existing panel is not the engine the ticket describes

**Task:** 3992 "[P2] Paper trading mode: test without real capital" (backlog -> refined, 2026-09-24). Four sentences: intercept order execution, simulate fills at real prices, separate paper balance, mandatory before live, per-strategy toggle. Outcome: retitled, value 8 -> 13, effort 5 -> 8, intent_confidence 64.

## Core claims

1. **Paper trading already exists on develop (156c031) and is a different thing.** Read from `TradePanel.tsx` and `tradingStore.ts`: one shared virtual balance (`PRACTICE_START = 10_000`), persisted in localStorage (`wave-trading`), entry at the last ticker price, `paperPnl` is pure price move (no fees, no slippage), and SL/TP are checked by a `setInterval` (`MONITOR_MS = 10_000`) that only runs while the component is mounted. It also closes at the stop price, not the price seen, and a wick between two polls is never seen. None of that suits a strategy running unattended, so the ticket's "intercepts order execution" is new server work, not a hardening of the panel.
2. **The gate needs an owner where it is enforced.** "Mandatory before going live" is easy to write as a UI rule. The spec puts the check in the order engine (3994) as well as the mode switch (3982), so a direct API call cannot skip it. The record is keyed by the rule definition (3985's version number once it lands), so editing a strategy cannot inherit an old track record.
3. **Threshold source:** 30 closed paper trades over 7 days. Neither number is stated on 3992; they come from 3985/3999 (30 closed trades before a comparison is meaningful) and 3965 (7-day paper forward test). Recorded as an assumption in the comment, server config, manual review stays with 3965.
4. **3992 supplies the paper *account* concept the siblings already assume.** 3996 keys risk state per mode and 3985 needs separate balance, positions and breaker per A/B variant. One account id per strategy serves both. Fills: walk the real order book, fees 0.05% taker / 0.02% maker (standard USDT-M rates, unchecked against the account tier), limit/stop triggers use candle high/low since the last check, stop wins when stop and target sit in one candle (the true order is unknowable, so take the conservative one).
5. **Predecessors chosen on purpose:** 3995 (interface + market-only paper adapter, 3992 extends it), 3994 (order entry, append-only log, approval seam), 3982 (strategies, per-strategy paper/live label). NOT 3976 (reads paper positions through the adapter interface) and NOT 3996 (its gate is a seam at 3994's entry, paper passes through it the same as live). Pulling either in would chain a backlog ticket in front of this one for no reason.
6. **Small trap:** the existing depth route reads Spot (`api.binance.com`) while 3994 trades Futures, so paper priced off that route would fill on the wrong venue's book.

## Tooling notes from the session

- The task API answered `429` with an empty body and no `Retry-After` header after roughly ten calls in a few minutes. A script that `json.load`s the response then dies on the empty body. A PUT that returned 200 earlier had landed; re-GET before repeating anything.
- Foreground `sleep`/`Start-Sleep` is blocked in both shells. `Monitor` with an `until [ "$(curl ... -w '%{http_code}')" = 200 ]; do sleep 10; done` loop waits it out and notifies.
- Description needed three trim passes for the 2485 cap (2799 -> 2685 -> 2526 -> 2482). Aim for the cap on the first draft: move nothing to Technical notes that a Done-when line already says.
- The 5-field PUT (name, description, value, effort, intent_confidence) again did not auto-advance out of backlog; the explicit status PUT worked and its response body confirmed `refined`.

## Open uncertainties (posted on the task)

30 trades / 7 days is my proposal; "mandatory" read as a hard block; "per-strategy toggle" read as the paper/live switch 3982 owns; moving the practice panel to the server drops its localStorage trades; fee defaults unchecked.

## Connections

[[wave-board76-settings-port-4037-wave10-page-only-had-2-of-4-named-fields-and-paper-trading-3992-already-shipped]] (flagged that 3992 predates the panel), 3995/3994/3996/3985 specs (exchange abstraction, order engine, risk manager, versioned A/B), memory `wave-board76-local-checkout-is-pre-rebuild-snapshot-fetch-via-ssh-alias`.
