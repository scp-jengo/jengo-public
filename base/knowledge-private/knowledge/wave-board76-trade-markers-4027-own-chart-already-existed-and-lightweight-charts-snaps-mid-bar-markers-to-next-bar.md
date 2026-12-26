# Wave 4027 (trade markers on the price chart): the decision premise went stale in hours, and lightweight-charts snaps a mid-bar marker to the NEXT bar

Task: JengoWork board 76, 4027 "[P4] Mark Wave's own entry and exit points on the price chart", backlog -> refined, 2026-09-24. Repo: <github-org>/wave (base develop).

## Core Claims

1. **A Decision proposal that rests on "X does not exist" can dissolve between the day it is written and the day it is dispatched.** 4027 was split off 3980 on 2026-09-23 with an A/B/C question (keep the TradingView iframe + table / swap to Lightweight Charts / licensed Charting Library) because "Wave has no trade records and the widget is a sealed iframe". Hours later develop got `PriceChart.tsx` (30a0079, lightweight-charts 5.2.1 + marker plugin, signal dots) and paper trading (156c031, `paperTrades` in tradingStore). Option B was already built; the swap question was moot; effort dropped from ~8 to 5 and the ticket became `refined` instead of `needs input`. Also stale by the same event: 3980's Problem line ("dashboard shows no price chart") - a builder would have added a second chart. Fixed 4027, left an additive comment on 3980 (refined, not mine to rewrite).
2. **lightweight-charts 5.2.1 marker time snapping (source-verified, `_recalculateMarkers` + `timeToIndex(time, true)` + `lowerBound`):** a marker time BETWEEN two bars goes to the NEXT bar (lowerBound = first point with time >= marker time), a time after the last bar pins to the last bar, a time before the first bar pins to the first bar. So a trade opened 10:37 on a 1h chart is drawn on the 11:00 candle, and a trade older than the loaded window is drawn on the first candle with no error. Never hand raw trade times to `setMarkers`: snap to the containing candle yourself (last candle with time <= trade time, drop outside the window). 1w candles open Monday 00:00 UTC, so floor-by-interval arithmetic is wrong for 1w; search the loaded candle array.
3. Smaller traps in the same spec: candle `time` from `/signals/history` is unix SECONDS while `paperTrades.openedAt` is ms; `setMarkers` replaces all markers (signal dots and trade markers must be merged in one place, ascending time); `atPriceTop/Middle/Bottom` positions with `price` exist in 5.2.1 if bar positions are not enough; frontend has no test runner (backend PR #1 adds tsx + node:test).

## How I found it

Read `git show scp/develop:...` for PriceChart, tradingStore, TradePanel, market and signals routes after the memory note said the local `C:\projects\wave` is a pre-rebuild snapshot. `git log scp/develop --format="%h %ad"` showed the two commits landed after the 3980 refinement. Marker behavior: `npm pack user@example.com` into a scratch dir and read `dist/lightweight-charts.development.mjs` (not the docs).

## Implications for Jengo

- Before dispatching/refining a DECISION ticket, run the premise check: `git log <base> --since=<ticket created>` and re-grep for the thing the proposal says is missing. A refined-yesterday sibling on a fast-moving repo (Wave got ~6 develop commits in one evening) is not evidence about today.
- When the premise dies, resolve rather than bounce: rewrite the spec against the live code, withdraw the decision in one comment, and route the remaining question (does 3980's widget still ship?) to the ticket it belongs to.
- For any chart-marker work: a pure `trades + candles -> markers` mapper with a unit test is the machine check; on-screen is manual (IAM-gated).

## Connections

- [[wave-board76-tradingview-chart-3980-iframe-hash-config-markers-need-own-chart]] (the split this supersedes)
- [[wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984]] (read develop via the SSH alias and `git show scp/develop`)
- [[wave-board76-settings-port-4037-wave10-page-only-had-2-of-4-named-fields-and-paper-trading-3992-already-shipped]] (paper trading already on develop while 3992 is still backlog)

## Actionable Takeaways

- Decision tickets: verify the "does not exist" premise against the base branch's commits since creation.
- lightweight-charts markers: snap trade time to the containing bar yourself; never rely on the library's nearest-bar matching.
