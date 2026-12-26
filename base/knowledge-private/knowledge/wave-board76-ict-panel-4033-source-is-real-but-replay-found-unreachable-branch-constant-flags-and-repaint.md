---
title: Wave ICT panel port (task 4033) - the source is real code, but replaying it bar by bar found an unreachable branch, constant UI flags and 49% stale zones
source: JengoWork board 76 task 4033 refinement, 2026-09-24; wave-1.0 snapshot at C:\projects\wave (useICTStrategy.ts, ICTStrategyPanel.tsx)
type: discovery
date_integrated: 2026-09-24
tags: [wave, board-76, refinement, port-from-wave-1.0, ict, order-blocks, fair-value-gaps, replay-testing, dead-code]
relevance_to_jengo: The ticket said "it may rely on mock data". It does not - but "not mock" is not "safe to copy". A 6-second replay harness turned a vague doubt into measured defects that shaped the spec.
---

# Wave ICT panel port (4033)

## Core Claims
1. `useICTStrategy.ts` (733 lines) and `ICTStrategyPanel.tsx` (420 lines) compute from real Binance candles (`useBinanceCandles`). `data/mockData.ts` has no ICT content (its one "liquidity" hit is a prose sentence). Unlike 4035 (KeyLevels rendered `mockKeyLevels`) there is no mock data here.
2. Real data does not mean correct logic. Replaying `analyzeICTStrategy` on every prefix of 20 real series (BTC/ETH/SOL/DOGE x 1m/15m/1h/4h/1d, 340 bars each like the live `/signals/history`) plus 20 synthetic random walks (11,240 windows) found:
   - **Unreachable branch:** structure-break entries (signal type 4) fired 0 times in 3,675 signals. Swing indices stop at `length - lookback - 1 = length - 6` (a swing needs 5 bars after it), while the entry gate asks `b.index >= length - 5`. Confirmation lag and recency window use the same index, so the gate can never be true.
   - **Constant UI flags:** `mitigated` and `filled` are true in 0 of 27,283 order blocks and 62,784 FVGs. `findOrderBlocks`/`findFairValueGaps` end in `.filter(x => !x.mitigated).slice(-10)`, so the panel's "Active / Mitigated" and "Filled / Unfilled" labels are constants.
   - **Stale zones:** mitigation only tests a wick landing inside the zone. 48.7% (6,377 of 13,105) of "active" order blocks had a later candle trade through the far side.
   - **Bad risk/reward:** 35.4% (1,302 of 3,675) entry signals had reward smaller than risk (stop = zone edge -/+ 0.5 ATR, target a fixed 2.5 ATR).
   - **Repaint:** with the last candle half-formed instead of final, the signal set changed in 48.4% (865 of 1,789) windows that had any signal. The source analyses the still-forming candle.
   - **Both sides at once:** 18% of windows with a signal (461 of 2,499) showed a long and a short together.
   - **FVG noise:** 29% of FVGs are under 0.25 ATR and 16% under 0.1 ATR; the "last 10" cap was full on 18 of 20 lists.
   - **BOS/CHoCH are swing labels renamed:** every higher high after an up swing is a "bullish BOS" (about 7 per window, cap 10), not a close beyond a prior swing.
3. Design risk, not measured: sweeps use the last 5 swings of the whole series and a swing is only knowable 5 bars later, so a replay over the full series can look ahead. My truncation test found 0 mismatches in 84 sweeps, but only the last 5 sweeps per series were reachable, so that sample cannot prove causality. The spec tells 3983 to call the analysis per bar on truncated data.

## Method (reusable, about 10 minutes)
- `sed -e '/^import /d' -e '/^\/\/ ==== REACT HOOK/,$d'` on the hook, prepend a `CandleData` interface: pure function, no React.
- Node 24 runs `.ts` natively (`node run.ts`, import with the `.ts` extension) - no tsx install.
- Public `api.binance.com/api/v3/klines` is reachable from this host. Slice off 60 bars to mirror the live endpoint's warm-up trim.
- Replay every prefix and count: which reason strings ever appear, whether boolean fields are ever true, how zones relate to later candles, how output changes when the last candle is scaled to half-formed.

## Bug classes worth recognising
- **Confirmation lag vs recency window:** a detector that needs N bars after a pivot, gated by "pivot within the last M bars" with M <= N, is dead code. Check `max possible index` against the gate.
- **Filter-then-label:** filtering a list on a flag and then rendering that flag gives a constant.
- **Touch vs through:** "wick inside the zone" misses a candle that jumps across it.

## Decisions taken in the spec (all disclosed in the ticket comment)
Rebuilt, not ported: pure server service `backend/src/services/ict.ts` + `GET /api/v1/signals/ict`, closed candles only (drop the newest), zones with fresh/tested/partial state and close-through removal, 0.25 ATR FVG floor and 6 zones per type (judgment), liquidity = untouched swing highs/lows + sweeps (the source only had sweeps and the panel never displayed them), close-based BOS/CHoCH. The Entries tab is not ported (belongs with 3998/3986). Value 5, effort 8 (seed 5/5), intent 62 (seed 85).

## Connections
- Same cluster as 4035 (mock-only panel, real algorithm), 4034 (the "ML" is rules), 4036, 4037: read the source per named feature before trusting a "port" ticket. See [[wave-board76-support-resistance-4035-keylevels-panel-was-mock-data-only-the-algorithm-is-portable]] and [[wave-board76-ml-prediction-4034-the-ml-is-five-hand-written-rule-sets-fold-two-into-signal-score]].
- Overlap: 4035 also edits `routes/signals.ts`; 3986 (aggregator) and 3998 (trade suggestion) are the consumers; 3983 (backtest) needs a causal call; 4027 covers chart markers. Develop has no backend test runner (PR #1 / 4003 holds it) and no shadcn Tabs.

## Mechanics seen again
- A 5-field PUT (name, description, value, effort, intent_confidence) did NOT auto-advance out of backlog; the explicit status PUT worked. Read `.status.status` off the PUT response.
- Description was 2,770 chars on the first draft against the 2,485 cap; three trim passes. Assert length before the PUT.
- The URL slug (4RsIeGA77D) is not the API id; use the numeric id 4033.
