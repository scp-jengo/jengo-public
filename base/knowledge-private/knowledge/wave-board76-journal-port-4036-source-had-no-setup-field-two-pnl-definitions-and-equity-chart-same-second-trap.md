---
title: Wave (board 76) Journal port 4036 - the source had no "setup" field and two competing P&L definitions; the equity chart breaks on same-second closes
source: JengoWork task 4036 refinement (Wave, board 76), 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [wave, board-76, refinement, port-from-wave-1.0, journal, equity-curve, lightweight-charts, paper-trading]
relevance_to_jengo: Second ticket of the "port from wave-1.0" cluster (4030-4037) checked against its source. Same pattern as 4037: the ticket describes the wanted page, not the page that exists. Adds two chart/data traps for whoever implements it.
---

# Wave 4036 Journal port: three named features, one of them never existed in the source

**Task:** 4036 "Journal page with analytics - port from wave-1.0" (backlog refinement, 2026-09-24). Ticket text: trade log with notes, per-setup win rate, equity curve; data source = paper trading history (TradePanel); add notes/tags + charts. Outcome: retitled, refined, value 5, effort 5 (seed 3), intent_confidence 65 (seed 85).

## Core claims

1. **wave-1.0 never had a "setup" concept.** `JournalAnalytics.tsx` `strategyStats` groups by `trade.timeframe` with the comment "by timeframe as proxy". The `trades` row has `notes` but no tags and no setup/strategy column. So "per-setup win rate" and "tags" are new work. Decision (stated as an assumption in the ticket comment, not a needs-input): a tag IS the setup; a trade with 2 tags counts under both; no tag = "Untagged". Alternative not chosen: a fixed dropdown of strategies. Cheap to add later, and intent was scored 65 because of it.
2. **The source has two competing P&L definitions.** `Journal.tsx` estimates P&L as `position_size * risk% * R-multiple` ("simplified - assumes 1:2 RR"), while `JournalAnalytics.tsx` sums the stored `actual_pnl`. The rebuild's `PaperTrade.realizedPnl` is the real number, so the port must not carry either estimator. Win = `realizedPnl > 0`, the same rule TradePanel's history header already uses, so the two views agree.
3. **Nothing ports as code.** The old pages use Supabase (`useTradeLog` reads a `trades` table), recharts, date-fns, shadcn and sonner. The live frontend has React 18, Tailwind v4 tokens, zustand and lightweight-charts only. The equity curve therefore uses lightweight-charts (already in PriceChart, v5 `chart.addSeries(AreaSeries|LineSeries)`), no new chart dependency.
4. **Equity-curve trap: same-second closes.** lightweight-charts needs strictly ascending, unique `time` values (seconds). `TradePanel.refreshPrices` loops over ALL open trades on one tick and calls `closePaperTrade` for each stop or take-profit that was hit, so several trades share one `closedAt` (Date.now() ms, often the same second). Feeding them raw throws "data must be asc ordered by time". Spec requires collapsing same-second points (keep the last cumulative value) and a unit test for it.
5. **Data lives only in localStorage.** `paperTrades` (key `wave-trading`) is unbounded and survives `disconnect()`/"Exit practice" (only api/balance/practiceMode reset). New fields `notes`/`tags` must be optional so already-saved trades still load; no migration needed. The start balance constant (10,000) is not exported yet; the curve needs it.
6. **Scope kept to the three named things.** Dropped wave-1.0 extras: hour-of-day and weekday stats, streaks, calendar heatmap, CSV/JSON export, date-range filter. They needed the old "at least 5 closed trades" gate anyway.

## Sibling map (no hard predecessors, so `refined`, not needs-input)

- 3984 (refined): owns Sharpe/Sortino/drawdown, server-side calculator. The Journal shows only simple aggregates and does not wait for it.
- 3976 (backlog): server-side position tracker with an equity curve. Different data source (REST/WebSocket); the Journal reads localStorage. Reconcile when 3976 lands.
- 3992 (backlog): paper trading is already shipped on develop (see the 4037 note); still stale.
- 4027 (backlog): chart markers for Wave's own trades, separate.
- 4037 (refined): Settings page adds a route and a header link in the same `App.tsx`/`Dashboard.tsx` lines. Merge develop first.
- Frontend has no test runner on develop. Pure `journalStats.ts` + `tsx --test`, the same shape as 4037's `riskGuards.ts`. Whichever ticket lands second only merges the `test` script.

## Process notes

- The description went 2836 -> 2473 chars over six trim passes to fit the 2485 cap (CRLF adds ~17). Count raw AND CRLF length in the same script as the payload builder; do it from the first draft, not after.
- A `python -c "..."` one-liner containing a backslash character literal breaks under the Bash tool's quoting (SyntaxError). Put the check in a task-namespaced script file (`C:/tmp/t4036/check.py`) and use `chr(92)`.
- Auto-advance did not fire on name+description, then value+effort+intent (three PUTs); the explicit `status` PUT landed and the response body showed `refined`.

## Connections

- `wave-board76-settings-port-4037-wave10-page-only-had-2-of-4-named-fields-and-paper-trading-3992-already-shipped.md` (same cluster, same method)
- `wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984.md` (read the rebuild via `git show scp/develop:`)
- `wave-board76-tradingview-chart-3980-iframe-hash-config-markers-need-own-chart.md` (lightweight-charts is the in-app chart; markers split to 4027)
