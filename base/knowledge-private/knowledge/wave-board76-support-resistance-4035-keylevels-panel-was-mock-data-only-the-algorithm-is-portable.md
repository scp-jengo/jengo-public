# Wave (board 76) task 4035: S/R key levels port - the wave-1.0 KeyLevels panel was mock data, only the algorithm is a real port

**Date:** 2026-09-24. **Task:** JengoWork 4035, backlog -> refined. Value 8, effort 5 (seed 3), intent 75 (seed 85).

## What the ticket said
"Port lib/supportResistance.ts + chart/KeyLevels.tsx: compute S/R levels server-side from candles and draw price lines on the PriceChart. Useful input for the trade suggestion card (3998)."

## What the source actually was
- `src/lib/supportResistance.ts` (146 lines): a real pure function, `calculateAdaptiveSupportResistance(candles)`. Pivot highs/lows (6 bars each side, strict compare), Wilder ATR(14), pivots merged when within 0.6 ATR, zone half-height 0.3 ATR, strength 1-10 from impulse/rejection/body, +0.5 per extra touch, a level flips side when the last close leaves its zone, top 6 per side. Fully portable.
- `chart/KeyLevels.tsx` (54 lines): a panel that renders `mockKeyLevels[selectedPair]` (`data/mockData.ts`), i.e. hard-coded support/resistance/VWAP/EMA20/EMA50 numbers. Nothing computed. Porting it as-is would show fabricated numbers.
- The chart itself (`BinanceStyleChart.tsx`) drew S/R as three `LineSeries` per level (centre + upper/lower zone), so up to 36 series. Line series data also feeds the price-axis autoscale, so a far-away level can squash the candles.

## Decisions in the refined spec
- Only the algorithm is ported; the panel is rebuilt on computed levels (3 nearest above/below + distance %). VWAP/EMA rows dropped (they were mock).
- New pure service `backend/src/services/supportResistance.ts` so 3998 can import it without HTTP; `levels` added to `/signals/history` (same candles as the chart, one cache), computed on all 400 fetched candles, not the warm-up-trimmed `visible` set. Candle `time` there is unix seconds (the older `/market/klines` returns ms - do not mix).
- Chart uses `candleSeries.createPriceLine`, not per-level line series; zone bands returned but not drawn.
- No hard predecessors. Develop has no backend test runner; branch feature/4003 (PR#1, unmerged) adds `tsx --test` and edits PriceChart.tsx, so merge develop before the PR.
- Expected behaviours to document, not bugs: newest 6 candles never form a level; equal highs are not pivots.

## Process notes
- The description hit 2951 chars on the first draft against the 2485 cap; it took three trims. Assert length in the payload builder before the PUT (same as tasks 3995).
- Status did not auto-advance on the description PUT (still backlog in the PUT response); the explicit `{"status":"refined"}` PUT worked first time. Never rely on the auto-advance.
- Sibling tickets 4030-4036 are the same "port from wave-1.0" cluster: grep the snapshot per named feature and check whether the UI half is mock-driven before scoring. See [[wave-board76-settings-port-4037-wave10-page-only-had-2-of-4-named-fields-and-paper-trading-3992-already-shipped]] and [[wave-board76-journal-port-4036-source-had-no-setup-field-two-pnl-definitions-and-equity-chart-same-second-trap]].
