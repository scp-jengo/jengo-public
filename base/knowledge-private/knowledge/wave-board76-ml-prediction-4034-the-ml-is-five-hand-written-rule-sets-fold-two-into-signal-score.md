# Wave (board 76) task 4034: the wave-1.0 "ML price prediction" is hand-written rules, not a model - fold two rule sets into the signal score

**Date:** 2026-09-24. **Task:** JengoWork 4034, backlog -> refined. Value 5, effort 5, intent 70 (seed 85).

## What the ticket said
"Port lib/mlPrediction.ts + MLPredictionPanel. Evaluate whether the ML is a real model or heuristics; if heuristic, either merge it into our signal score components or present it honestly as such." The ticket delegates the either/or to the evaluator, so this is a decision to make and justify, not a needs-input case.

## What the source actually is (read in full, 473 + 212 lines)
- `mlPrediction.ts`: no model, no training, no data fit, no dependency. `predictPrice` runs five rule sets (trend, momentum, volatility, strength, pattern) over ten indicators and averages them with fixed weights 0.25/0.25/0.20/0.15/0.15. Every confidence is a literal (50/55/60/65/70/75, +5 per confirming oscillator). "Probability" is vote share of the rule sets, not a calibrated probability.
- The panel badge says "AI Powered". It renders three horizons (1h/4h/24h) from the SAME candles: the horizon only multiplies the price move by 1/2/4.
- Verified defects (from the code, not run): the trend rule computes `(ema20 - price) * 0.5` for a strong uptrend, where price is above EMA20, so it labels "up" and targets a lower price. `predictFromPattern` is a placeholder (first vs last close of 10 bars, predicted price = current price). `calculateEMA` seeds from the first close and never returns empty, so "EMA200" on the 100 candles the panel fetches is not a real 200 EMA. `optimizeEntryExit` picks the lowest low of the last 20 candles (a past time) and adds hours in ms while live candle time is unix seconds.
- Two rule sets carry information the live score lacks: volatility/mean-reversion (Bollinger, Donchian) and strength (ADX + SuperTrend). Trend (EMA stack) and momentum (RSI, MACD) already exist in `scoreTimeframe` (trend 35, macd 25, momentum 20, rsi 20).

## Live stack facts that shaped the spec
- `backend/src/services/indicators.ts` has only ema/rsi/macd/roc and is CLOSE-ONLY. `/signals` fetches closes; ADX/ATR need high/low, so `scoreTimeframe` has to take candles (`/signals/history` already fetches candles, `rollingScores` and the aggregate axis reuse the same function, so all three endpoints move together).
- SignalBoard hard-codes four component chips and its TypeScript shape; new components need the type and two chips.
- `indicators.test.ts` exists only on the unmerged branch feature/4003 (PR #1), not on develop.
- Neighbours: 4032 (candlestick patterns) owns the pattern idea, 3986 (AI signal aggregator) and 3988 (prediction accuracy dashboard) own any future "prediction" claim, 3983 (backtest) is the only honest way to justify weights.

## Decision and why
Merge, do not relabel. Relabelling ("heuristic outlook") would still show invented price targets and horizon-scaled numbers. Spec: add `bands` (Bollinger %B, mean-reversion) and `strength` (ADX-weighted +DI/-DI direction, SuperTrend not ported) as score components, weights 28/20/16/16/10/10, drop prices/probabilities/timing, no user-facing text says ML/AI/prediction. Assumptions listed in the comment: no visible outlook panel wanted, weights are judgment (no backtest), a mean-reversion component pulls against three trend-following ones.

## Process notes
- The 5-field PUT (name, description, value, effort, intent_confidence) did NOT auto-advance out of backlog again; the explicit `{"status":"refined"}` PUT worked. Read status off the PUT response.
- First draft was 2511 chars counting CRLF inflation (cap 2485); one trim pass. Count `len + newlines` in the payload script from the first draft.
- Vault key: `vault-api.py get taskmanager` through Bash needs forward slashes (`C:/projects/...`); backslashes are eaten and the path silently breaks.

## Reuse
Any "port X from wave-1.0" ticket whose name contains ML/AI/smart: grep the file for imports of a model/library and for literal confidences before deciding scope. If it is all literals, the honest port is the rules that add information, expressed as signal components, not a forecast panel. Sibling pattern: see wave-board76-support-resistance-4035-keylevels-panel-was-mock-data-only-the-algorithm-is-portable.md and wave-board76-settings-port-4037-wave10-page-only-had-2-of-4-named-fields-and-paper-trading-3992-already-shipped.md.
