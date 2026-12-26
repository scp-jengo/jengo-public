# Wave (board 76) backtest ticket 3983: P-tickets pre-date the rebuild, and a years-of-1m replay has five design traps worth naming in the spec

**Task:** 3983 "[P5] Backtesting engine: replay historical data through strategies" (backlog refinement, 2026-09-23). Outcome: refined, value 13 (seed was 8), effort 13 (seed was 8), intent_confidence 68. Follows the same-day 3984 write-up, `wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984.md` (fetch via SSH alias, never trust the local tree).

## Core claims

1. **Every board-76 P-numbered backlog ticket was written before the clean rebuild (4015), so its stack words can be stale.** 3971 (historical downloader) still says "store in Supabase/PostgreSQL"; the rebuilt repo has no DB and no Supabase (README: "SQLite planned"). Reconcile it in the spec and push the storage decision to the ticket that owns it (3971), with the dependent ticket reading through a `CandleSource` interface. It is sequencing, not a `needs input`.
2. **The existing `backend/src/services/indicators.ts` is batch-shaped.** `scoreTimeframe(closes)` recomputes EMA/RSI/MACD over the whole array per call. Called once per bar over 3 years of 1m data (~1.58M candles) that is O(n^2). The spec says: precompute each indicator series once, then walk the bars.
3. **Look-ahead is the classic silent backtest bug and the live signals are multi-timeframe** (1m/1h/1d/1w/1M). A 1h or 1d bar must only become visible after it closes. Machine-checkable form: cutting the dataset at time T must not change any trade before T.
4. **1m OHLC cannot say which happened first inside a candle, and klines carry no bid/ask.** So: stop-loss wins a stop/target tie, a gap through a stop fills at the open, spread is a configured allowance (not measured). Spec starting costs (taker 5 bps, maker 2 bps, slippage 2 bps, spread 1 bp) are my assumptions and are flagged as such.
5. **A CPU-bound run on Fastify's single thread starves `/api/v1/health`** (the watchdog ticket 3966 depends on it). So the spec demands `worker_threads` and a Done-when check that health answers in under 1 s during a 3-year run.

## Ticket-chain structure

- 3983 needs 3971 (candles), 3981 (DSL), 3982 (executor, which must accept replayed candles: no wall clock) and the calculator half of 3984. 3984's own Done-when lists 3983 as a data source, which looks circular; it is not, because 3984's comment says its pure calculator has no dependency and lands first.
- Cross-sharing named in the spec: fill model reusable by paper trading (3992); P&L math shared with the position tracker (3976). Otherwise three copies of the same accounting appear.
- Refinement scored as `refined`, not `needs input`: a predecessor chain is sequencing (see `refinement-greenfield-stacked-predecessors.md`).

## Data-source facts checked from the dev server (2026-09-23)

- Binance futures klines GET works; the bulk archive `data.binance.vision/data/futures/um/monthly/klines/...zip` answers 200. For years of 1m data, monthly zips beat paginated REST (1000 rows per request, ~1,580 requests). Pointer for 3971, not decided here.
- One live `GET /api/v1/market/klines` returned 500 "fetch failed" once and was healthy on the next two tries: transient, not a finding.

## Process notes

- Description hit the 2485 cap three times (2893 -> 2682 -> 2536 -> 2479). The `&&`-chained length assert stopped every over-cap attempt before any PUT, so the live task was never touched. For a dense greenfield spec with 4 predecessors, budget the trimming in Technical notes and How-to-review, not in Done-when.
- The description-only PUT left status at `backlog` (no auto-advance). One combined PUT `{"status","value","effort","intent_confidence"}` returned `refined` with all three scores echoed and no 422: intent_confidence sent WITH the transition satisfies the gate.
- Dispatch friction already documented, so not re-derived: the task URL slug is not the API id (`jengowork-comment-crossrefs-task-by-frontend-url-slug-resolve-via-list-dump-1628.md`; use the numeric id) and the prompt's backslash `vault-api.py` path yields an empty key under Git Bash (`bash-tool-windows-backslash-path-mangled-as-python-argv-task2216.md`; with an empty key every following curl silently returns the SPA HTML with HTTP 200).

## Actionable takeaways

- On any remaining board-76 backlog ticket (P1-P6 still open), diff the ticket's stack words against `git show scp/develop:README.md` before drafting.
- For replay/backtest style specs: name determinism, no-look-ahead, tie-break rule, cost model and an off-thread run as Done-when items; each is checkable with a fixture test.
